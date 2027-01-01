import { atom, read, update } from 'claude-code'
import type { EngineInterface, Register } from 'claude-code'

import type { Panel, Pool, Step, View } from '../types'

const PANE = 'model-routing'
const TITLE = '모델 라우팅'
const REFRESH_MS = 30 * 60 * 1000
const STATE_COLOR: Record<string, 'success' | 'warning' | 'error'> = {
  여유: 'success',
  보통: 'warning',
  부족: 'error',
  소진: 'error',
}
const EMPTY: Panel = { view: null, error: null, isBusy: false, isFlaggedOnly: false }
const panel = atom({ plugin: 'model-routing', key: 'panel' } as const, EMPTY, { shape: 'panel-1' })

// 스킬이 플러그인 루트에 있을 때와 여러 스킬 묶음 안에 있을 때
async function script($: EngineInterface): Promise<string> {
  for (const dir of ['', '/skills/model-routing']) {
    const path = `${$.plugin.root}${dir}/scripts/routing.py`
    const found = await $.fs.stat(path).catch(() => null)
    if (found) return path
  }
  throw new Error('scripts/routing.py를 찾지 못함')
}

async function routing($: EngineInterface, args: string[], timeoutMs = 10_000): Promise<string> {
  const ran = await $.process.run(['python3', await script($), ...args], { timeoutMs })
  if (ran.exitCode !== 0) throw new Error(ran.stderr.trim().slice(0, 200) || `종료 코드 ${ran.exitCode}`)
  return ran.stdout
}

function statusText(view: View): string | undefined {
  if (!view.configured) return '라우팅 설정 필요 · /routing'
  const pools = (view.usage?.pools ?? []).filter(p => p.windows.some(w => w.used_percent > 0) || p.state !== '여유')
  if (pools.length === 0) return undefined
  return pools.map(p => `${p.pool} ${p.state}${worst(p)}`).join(' · ')
}

function worst(pool: Pool): string {
  const used = pool.windows.filter(w => w.scope === 'all').map(w => w.used_percent)
  return used.length ? ` ${Math.round(Math.max(...used))}%` : ''
}

async function load($: EngineInterface, usage: 'cached' | 'auto' | 'fresh' = 'cached'): Promise<void> {
  await update($, panel, p => ({ ...p, isBusy: true }))
  try {
    let view = JSON.parse(await routing($, ['view'])) as View
    if (usage !== 'cached' && view.configured) {
      await routing($, usage === 'fresh' ? ['status', '--fresh'] : ['status'], 90_000)
      view = JSON.parse(await routing($, ['view'])) as View
    }
    $.ui.status(statusText(view))
    await update($, panel, p => ({ ...p, view, error: null, isBusy: false }))
  } catch (error) {
    const text = error instanceof Error ? error.message : String(error)
    await update($, panel, p => ({ ...p, error: text, isBusy: false }))
  }
}

/** 다른 에이전트 CLI를 부르는 명령이면 CLI, 모델, effort만 뽑는다. 명령 내용은 남기지 않는다. */
export function launchOf(command: string): { via: string; model?: string; effort?: string } | null {
  if (command.includes('/usage')) return null
  const found = command.match(
    /(?:^|[;&|(\n]\s*|\b(?:timeout\s+\S+|command|then|do)\s+)(codex\s+exec|claude|agy)\b([^;&|\n]*)/,
  )
  if (!found) return null
  const via = (found[1] ?? '').split(/\s/)[0] ?? ''
  const rest = found[2] ?? ''
  if (via !== 'codex' && !/\s(-p|--print)\b/.test(rest)) return null
  return {
    via,
    model: rest.match(/\s(?:-m|--model)[\s=]+["']?([\w.-]+)/)?.[1],
    effort: rest.match(/\s--effort[\s=]+["']?(\w+)/)?.[1],
  }
}

async function record(
  $: EngineInterface,
  launch: { via: string; model?: string; effort?: string },
  isError: boolean,
): Promise<void> {
  const args = ['launch', '--session', await $.session.id(), '--via', launch.via]
  if (launch.model) args.push('--model', launch.model)
  if (launch.effort) args.push('--effort', launch.effort)
  if (isError) args.push('--error')
  await routing($, args).catch(() => undefined)
}

const needsLook = (s: Step) =>
  s.flags.length > 0 || s.result === '실패' || s.result === '승격' || s.launched === false

const when = (iso: string) => {
  const d = new Date(iso)
  const two = (n: number) => String(n).padStart(2, '0')
  return `${two(d.getMonth() + 1)}-${two(d.getDate())} ${two(d.getHours())}:${two(d.getMinutes())}`
}

export const register: Register = on => {
  // 사용량을 읽으려고 띄운 claude나 헤드리스 작업자 안에서는 아무것도 하지 않는다
  let isActive = false

  on('session.start', async ($, e, next) => {
    isActive = e.isInteractive && (await $.env.get('MODEL_ROUTING_CHILD')) === undefined
    if (isActive) {
      // 같은 mod가 다른 플러그인에도 들어 있으면 먼저 등록한 쪽만 일한다
      isActive = await $.command
        .register({
          name: 'routing',
          description: '구독 사용량과 모델 배치 기록, 배치 이유 보기',
          immediate: true,
        })
        .then(() => true, () => false)
    }
    if (isActive) {
      void load($, 'auto')
      $.clock.every(REFRESH_MS, () => void load($, 'auto'))
    }
    return next(e)
  })

  on('command.run', { command: 'routing' }, async $ => {
    void load($, 'auto')
    await $.ui.open({ id: PANE, title: TITLE })
    return { text: '모델 라우팅 패널을 열었습니다.', isTextDisplayOnly: true }
  })

  on('tool.call', { tool: 'Agent' }, async ($, e, next) => {
    const ran = await next(e)
    if (isActive && ran.deny === undefined) {
      void record($, { via: 'Agent', model: e.model, effort: e.effort }, ran.isError === true)
    }
    return ran
  })

  on('tool.call', { tool: 'Bash' }, async ($, e, next) => {
    const ran = await next(e)
    if (isActive && ran.deny === undefined) {
      const launch = launchOf(e.command)
      if (launch) void record($, launch, ran.isError === true)
      // 스킬이 설정이나 기록을 바꿨으면 화면에 반영한다
      if (e.command.includes('routing.py')) void load($)
    }
    return ran
  })

  on('ui.render', { component: 'Pane', requestId: PANE }, async ($, e) => {
    const { Box, Button, Text } = $.ui.resolve(e)
    const { view, error, isBusy, isFlaggedOnly } = await read($, panel)
    const isTerminal = e.surface === 'terminal'

    if (!view) {
      return (
        <Box flexDirection="column" gap={1}>
          <Text color={error ? 'error' : undefined}>{error ? `읽지 못함: ${error}` : '읽는 중…'}</Text>
          {error && <Button key="reload" label="다시 읽기" onPress={() => load($, 'auto')} />}
        </Box>
      )
    }
    if (!view.configured) {
      return (
        <Box flexDirection="column" gap={1}>
          <Text bold>처음 설정이 필요합니다</Text>
          <Text>쓰는 구독과 허용 범위(코드 전송, 헤드리스 실행, worktree, 로그)를 정합니다.</Text>
          <Button
            key="setup"
            label="설정 시작"
            variant="primary"
            onPress={() => {
              void $.prompt.submit({ text: 'model-routing 스킬로 처음 설정을 진행해 줘.' })
            }}
          />
        </Box>
      )
    }

    const plans = view.plans
      .map(p => ({ ...p, steps: p.steps.map((s, i) => ({ ...s, n: i + 1 })) }))
      .map(p => (isFlaggedOnly ? { ...p, steps: p.steps.filter(needsLook) } : p))
      .filter(p => p.steps.length > 0)
    const flagged = view.plans.flatMap(p => p.steps).filter(needsLook).length

    return (
      <Box flexDirection="column" gap={1}>
        <Box flexDirection="column">
          <Box justifyContent="space-between">
            <Text bold>구독 사용량</Text>
            <Button
              key="refresh"
              label={isBusy ? '읽는 중…' : '새로고침'}
              dimColor
              onPress={() => load($, 'fresh')}
            />
          </Box>
          {view.usage === null && <Text dimColor>아직 읽은 값이 없습니다. 새로고침을 누르세요.</Text>}
          {view.usage?.pools.map(p => (
            <Box flexDirection="column">
              <Text>
                {p.pool} <Text color={STATE_COLOR[p.state]}>{p.state}</Text>
                <Text dimColor>{p.reason ? ` ${p.reason}` : ''}</Text>
              </Text>
              {p.windows.map(w => (
                <Box flexDirection="column">
                  <Text dimColor>
                    {w.scope === 'all' ? w.window : `${w.window} ${w.scope}`} {Math.round(w.used_percent)}%
                    {w.resets_at ? ` · ${when(w.resets_at)} 갱신` : ''}
                    {w.hint ? ` · ${w.hint}` : ''}
                  </Text>
                  <Box
                    width="100%"
                    height={isTerminal ? 1 : 0.3}
                    backgroundColor={isTerminal ? 'userMessageBackground' : 'promptBorder'}
                  >
                    <Box
                      width={`${Math.min(100, Math.round(w.used_percent))}%`}
                      height={isTerminal ? 1 : 0.3}
                      backgroundColor={STATE_COLOR[p.state] ?? 'promptBorder'}
                    />
                  </Box>
                </Box>
              ))}
            </Box>
          ))}
          {view.usage && <Text dimColor>{when(view.usage.checked_at)} 확인</Text>}
        </Box>

        <Box flexDirection="column">
          <Box justifyContent="space-between">
            <Text bold>배치 기록</Text>
            {flagged > 0 && (
              <Button
                key="filter"
                label={isFlaggedOnly ? '전체 보기' : `다시 볼 것 ${flagged}`}
                dimColor
                onPress={() => update($, panel, p => ({ ...p, isFlaggedOnly: !p.isFlaggedOnly }))}
              />
            )}
          </Box>
          {!view.log && <Text dimColor>로그를 남기지 않도록 설정돼 있습니다.</Text>}
          {view.log && plans.length === 0 && <Text dimColor>최근 30일 동안 기록이 없습니다.</Text>}
        </Box>
        {plans.map(p => (
          <Box flexDirection="column">
            <Text bold>{p.task}</Text>
            <Text dimColor>
              {when(p.at)} · {p.project} · {p.id}
            </Text>
            {p.steps.map(s => (
              <Box flexDirection="column">
                <Text>
                  {s.n}. {s.step}: {s.model} / {s.effort}
                </Text>
                <Text dimColor>
                  {s.tier} · {s.pool} · {s.env} · {s.result ?? '결과 없음'}
                </Text>
                <Text dimColor>이유: {s.reason}</Text>
                {(s.flags.length > 0 || s.launched === false) && (
                  <Text color={s.flags.some(f => f.startsWith('규칙 위반')) ? 'error' : 'warning'}>
                    {[...s.flags, ...(s.launched === false ? ['실행 기록을 찾지 못함'] : [])].join(', ')}
                  </Text>
                )}
              </Box>
            ))}
          </Box>
        ))}
        {error && <Text color="error">마지막 읽기 실패: {error}</Text>}
      </Box>
    )
  })
}
