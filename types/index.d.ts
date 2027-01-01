export type UsageWindow = {
  window: string
  used_percent: number
  scope: string
  resets_at: string | null
  hint: string | null
}

export type Pool = {
  pool: string
  plan: string | null
  state: string
  windows: UsageWindow[]
  reason?: string
}

export type Step = {
  step: string
  tier: string
  model: string
  effort: string
  pool: string
  env: string
  reason: string
  flags: string[]
  launched: boolean | null
  result: string | null
  evidence: string | null
}

export type Plan = {
  id: string
  at: string
  project: string
  task: string
  steps: Step[]
}

/** `scripts/routing.py view`가 내는 값 */
export type View = {
  configured: boolean
  profile: string | null
  usage: { checked_at: string; pools: Pool[] } | null
  log: boolean
  plans: Plan[]
}

export type Panel = { view: View | null; error: string | null; isBusy: boolean; isFlaggedOnly: boolean }

declare module 'claude-code' {
  interface PluginState {
    'model-routing': { panel: Shaped<Panel> }
  }
}
