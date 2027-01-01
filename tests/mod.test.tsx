import { expect, test } from 'claude-code/testing'

const PANE = {
  plugin: 'model-routing',
  component: 'Pane',
  requestId: 'model-routing',
  props: {
    title: '모델 라우팅',
    isFocused: false,
    bodyColumns: 60,
    placement: 'dock',
    scroll: { offset: 0, bodyRows: 40 },
    view: {},
  },
} as const
const SURFACES = ['terminal', 'desktop', 'vscode', 'mobile'] as const

const step = {
  step: '원인 분석', tier: 'T2 코딩', model: 'gpt-6.3-astra', effort: 'medium', pool: 'Codex',
  env: 'worktree', reason: '1순위이고 Codex 여유', flags: [], launched: true, result: '통과', evidence: '테스트',
}
const VIEW = {
  configured: true,
  profile: '구독: Codex',
  log: true,
  usage: {
    checked_at: '2027-01-01T10:00:00+00:00',
    pools: [{
      pool: 'Codex', plan: 'plus', state: '여유',
      windows: [{ window: '주간', used_percent: 12, scope: 'all', resets_at: '2027-01-08T01:31:00+00:00', hint: null }],
    }],
  },
  plans: [{
    id: 'ab12cd34', at: '2027-01-01T10:00:00+00:00', project: 'api', task: '중복 결제 수정',
    steps: [step, { ...step, step: '배포', flags: ['규칙 위반: 권한 작업을 현재 세션 밖에서 실행'] }],
  }],
}

function engine(on: any, view: unknown, extra: { child?: string; isTaken?: boolean } = {}) {
  const calls: string[][] = []
  const statuses: (string | undefined)[] = []
  on('command.register', () => {
    if (extra.isTaken) throw new Error('taken')
    return { value: { command: 'routing' } }
  })
  on('ui.open', () => ({ value: { isPlaced: true } }))
  on('ui.status', (_: unknown, e: any) => { statuses.push(e.text); return { value: undefined } })
  on('session.start', (_: unknown, e: any) => ({ cwd: e.cwd }))
  on('session.id', () => ({ value: 's1' }))
  on('env.get', () => ({ value: extra.child }))
  on('clock.every', () => ({ value: undefined }))
  on('fs.stat', () => ({ value: { size: 1, isFile: true, isDirectory: false, mtimeMs: 0, version: 1 } }))
  on('process.run', (_: unknown, e: any) => {
    calls.push(e.argv.slice(2))
    return { value: { exitCode: 0, stdout: e.argv[2] === 'view' ? JSON.stringify(view) : '', stderr: '' } }
  })
  on('tool.call', () => ({ result: {} }))
  return { calls, statuses }
}

const START = { cwd: '/', surface: 'terminal', isInteractive: true } as const

test('패널이 사용량, 배치 이유, 점검 결과를 보여 준다', async ($, on) => {
  engine(on, VIEW)
  await $.session.start(START)
  for (const surface of SURFACES) {
    const ui = await $.ui.mount({ ...PANE, surface })
    expect(await ui.find({ type: 'Text', text: /이유: 1순위이고 Codex 여유/ })).toBeDefined()
    expect(await ui.find({ type: 'Text', text: /주간 12%/ })).toBeDefined()
    expect(await ui.find({ type: 'Text', text: /규칙 위반: 권한 작업/ })).toBeDefined()
    await ui.unmount()
  }
})

test('다시 볼 것만 누르면 문제 없는 단계를 숨긴다', async ($, on) => {
  engine(on, VIEW)
  await $.session.start(START)
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: 'filter' })
  expect(await ui.find({ type: 'Text', text: /원인 분석/ })).toBeUndefined()
  expect(await ui.find({ type: 'Text', text: /배포/ })).toBeDefined()
  await ui.unmount()
})

test('설정 전에는 설정 버튼만 보이고 사용량을 읽지 않는다', async ($, on) => {
  const { calls } = engine(on, { configured: false, profile: null, usage: null, log: false, plans: [] })
  await $.session.start(START)
  const ui = await $.ui.mount({ ...PANE, surface: 'desktop' })
  expect(await ui.find({ type: 'Button', key: 'setup' })).toBeDefined()
  expect(calls.some(c => c[0] === 'status')).toBe(false)
  await ui.unmount()
})

test('실행은 모델과 effort만 기록하고 명령 내용은 넘기지 않는다', async ($, on) => {
  const { calls } = engine(on, VIEW)
  await $.session.start(START)
  await $.tool.call({ tool: 'Bash', command: 'timeout 60 codex exec -m gpt-6.3-astra --effort medium "비밀 작업" -' })
  await $.tool.call({ tool: 'Bash', command: 'cat notes.md | claude -p --model claude-opus-5-6 --effort high' })
  await $.tool.call({ tool: 'Agent', description: 'd', prompt: '비밀 작업', model: 'haiku', effort: 'low' })
  await $.tool.call({ tool: 'Bash', command: 'grep "codex exec" README.md' })
  await $.tool.call({ tool: 'Bash', command: 'claude -p "/usage"' })
  const launches = calls.filter(c => c[0] === 'launch')
  expect(launches).toEqual([
    ['launch', '--session', 's1', '--via', 'codex', '--model', 'gpt-6.3-astra', '--effort', 'medium'],
    ['launch', '--session', 's1', '--via', 'claude', '--model', 'claude-opus-5-6', '--effort', 'high'],
    ['launch', '--session', 's1', '--via', 'Agent', '--model', 'haiku', '--effort', 'low'],
  ])
})

test('/routing을 다른 플러그인이 이미 등록했으면 기록하지 않는다', async ($, on) => {
  const { calls } = engine(on, VIEW, { isTaken: true })
  await $.session.start(START)
  await $.tool.call({ tool: 'Bash', command: 'codex exec -m gpt-6-luna x' })
  expect(calls).toEqual([])
})

test('사용량 조회용 세션과 헤드리스 세션에서는 아무것도 실행하지 않는다', async ($, on) => {
  const { calls } = engine(on, VIEW, { child: '1' })
  await $.session.start(START)
  await $.tool.call({ tool: 'Bash', command: 'codex exec -m gpt-6-luna x' })
  await $.session.start({ ...START, surface: null, isInteractive: false })
  await $.tool.call({ tool: 'Bash', command: 'codex exec -m gpt-6-luna x' })
  expect(calls).toEqual([])
})
