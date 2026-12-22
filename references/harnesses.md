# 하네스 감지와 하네스별 배치 방법

2026-10-29 기준(Claude Code·Codex·Antigravity는 2026-12-22 확인). 나머지 하네스의 모델 목록은 그 뒤 바뀌었을 수 있으니 실제 목록을 확인한다. 출처 표시: [문서]는 공식 문서, [관찰]은 실제 실행에서 확인한 값, [3자]는 다른 감지 라이브러리가 쓰는 신호다. 하네스 버전이 바뀌면 신호도 바뀔 수 있다.

## 1. 감지 순서

1. **프로필 블록:** 사용자 지침 파일(`CLAUDE.md`, `AGENTS.md`, `GEMINI.md` 등)에 `model-routing 프로필` 블록이 있으면 그것을 출발점으로 삼는다.
2. **도구 이름:** 지금 쓸 수 있는 하위 에이전트·셸 도구의 이름을 아래 2절 표와 대조한다. 가장 믿을 만한 신호다.
3. **셸 변수:** 셸에서 하네스 변수를 확인한다(3절). 하네스를 중첩 실행하면 안쪽 셸에 바깥 하네스 변수가 그대로 남는다 [관찰]. 2와 어긋나면 2를 따른다.
4. **질문:** 그래도 모호하면 사용자에게 한 번 묻는다.

처음 확인한 값은 프로필 블록으로 저장하자고 제안할 수 있다. 사용자가 승인한 뒤에만 지침 파일에 쓴다. 저장된 값이 실제 도구·모델과 다르면 실제 쪽을 따르고 차이를 알린다.

```markdown
## model-routing 프로필
- 하네스: Claude Code
- 과금: Claude Max 5x 구독, ChatGPT Plus(Codex) 구독
- 승인: 기본 모드(사람 승인)
- 예산 확인: 세션 시작 시 /usage
```

판정에 쓰지 않는 신호:

- `AGENTS.md`, `.agents/skills`, `.claude/skills`, `.claude/agents`는 여러 하네스가 함께 읽는다. 이 스킬 파일이 어느 경로에서 로드됐는지도 근거가 되지 않는다.
- `AI_AGENT`는 중첩 실행에서 바깥 하네스 값이 남는다 [관찰].
- 모든 변수와 파일은 사용자가 바꿀 수 있다. 하네스 판정은 배치 힌트로만 쓰고, 승인 여부처럼 안전에 걸린 판단은 보수적으로 정한다.

## 2. 도구 이름 지문

| 하네스 | 하위 에이전트·셸 도구 | 출처 |
| --- | --- | --- |
| Claude Code | `Agent`(`subagent_type`, `model`, `effort` 인자) | [문서] `model`, [관찰] `effort` |
| Codex CLI | 하위 에이전트 생성·대기·종료 도구. 정확한 이름 확인 못 함 | [문서] |
| OpenCode | `task` + 내장 `general`·`explore` | [문서] |
| Kilo Code | `task` + 내장 `general`·`explore` (OpenCode 기반이라 도구만으로는 구분이 약함) | [문서] |
| Antigravity | `invoke_subagent`, `define_subagent`, 셸 `run_command` | [문서] |
| Cursor | Task + 내장 `Explore`·`Bash`·`Browser` | [문서] |
| GitHub Copilot CLI | 런타임 도구 이름 확인 못 함. 프로필 별칭 `agent`·`execute` | [문서] |
| Gemini CLI | 셸 `run_shell_command`, `activate_skill` | [문서] |
| Cline | `spawn_agent`, `run_commands` | [문서] |
| Amp | `Task` + `Read Thread` (플러그인 `oracle`·`librarian`·`finder`) | [문서] |
| Factory Droid | `Task` + `TaskOutput`·`TaskStop`·`GenerateDroid`, 셸 `Execute` | [문서] |
| Devin Desktop·Devin CLI (구 Windsurf) | `run_subagent`, `read_subagent` | [문서] |
| Aider | 도구 호출 없음. `/architect`, `/ask` 같은 슬래시 명령 | [문서] |

## 3. 셸 변수

| 하네스 | 변수 | 출처 |
| --- | --- | --- |
| Claude Code | `CLAUDECODE=1`, `CLAUDE_CODE_SESSION_ID`, `CLAUDE_EFFORT` | [관찰] |
| Codex CLI | `CODEX_THREAD_ID`, `CODEX_TOOL_CALL_ID`, `CODEX_SANDBOX` | [관찰] |
| Antigravity CLI | `ANTIGRAVITY_AGENT=1`, `ANTIGRAVITY_CONVERSATION_ID`, `ANTIGRAVITY_SOURCE_METADATA` | [관찰] CLI만. IDE·앱은 확인 못 함 |
| OpenCode | `OPENCODE`, `OPENCODE_PID`, `AGENT=1` | [3자] |
| Cursor | `CURSOR_AGENT` | [문서] |
| Gemini CLI | `GEMINI_CLI=1` | [문서] |
| Amp | `AMP_CURRENT_THREAD_ID`. 호환을 위해 `CLAUDECODE`도 설정한다는 보고가 있다 | [3자] |
| Cline | `CLINE_ACTIVE` | [3자] |

- 중첩 실행에서는 안쪽 하네스의 변수를 우선한다. `CODEX_TOOL_CALL_ID`, `ANTIGRAVITY_SOURCE_METADATA`처럼 도구 호출마다 바뀌는 값은 지금 호출을 실행한 하네스를 가리킨다.
- `CLAUDECODE`만으로 Claude Code라고 단정하지 않는다(Amp 가능성).

## 4. 하네스별 능력

| 하네스 | 쓸 수 있는 배치 대상 모델 | 단계별 배치 수준 | 사용량 확인 |
| --- | --- | --- | --- |
| Claude Code | Claude 계열(Opus 5.6, Sonnet 5.6, Haiku 5.5, Fable 5.2) | 모델·effort: 에이전트 정의의 `model:`, `Agent` 호출의 `model`. `effort` 인자는 사용자나 스킬이 effort를 명시했을 때 쓴다 | `/usage`, 상태 표시줄 |
| Codex CLI | OpenAI 계열. Astra 6.3, Sol 6.2, Terra 6.1, Luna 6 (CLI 0.179.0에서 확인 [관찰]). `model_providers`로 다른 공급자 추가 가능 | 모델·effort: 에이전트 TOML의 `model`, `model_reasoning_effort` | `/status` |
| OpenCode | 공급자 설정에 따라 OpenAI·Claude·오픈 모델. Zen에 Sol 6.2·Astra 6.2가 있다 | 모델·effort: 에이전트의 `model`(`provider/model`), `reasoningEffort` | 확인 못 함 |
| Kilo Code | 게이트웨이·BYOK로 여러 계열 | 모델·effort: `model`, 공급자 옵션 `reasoningEffort` | `kilo stats` (비용 통계) |
| Cursor | Claude 계열, Kimi·GLM·DeepSeek. GPT는 5.6 세대만 확인 | 모델·effort: `model: <id>[effort=high]` | 에디터 설정 화면 |
| Factory Droid | OpenAI 계열(Sol 6.2·Astra 6.2, Sol 6.1, Terra 6.1, Luna 포함). Claude 계열은 확인 못 함 (BYOK는 `custom:`) | 모델·effort: `model`, `reasoningEffort` | `/limits` |
| GitHub Copilot | OpenAI 계열(GPT-6·6.1·6.2, Sol 6.2·Astra 6.2 포함)과 Claude 계열 모두, Kimi K3 | 모델만: 에이전트 프로필 `model`. effort는 세션 전역 `effortLevel` | `/usage`, 푸터 |
| Devin Desktop·Devin CLI | GPT-6 Astra, Sol 6.1, 오픈 모델. Sol 6.2·Astra 6.2와 Claude 5.5는 확인 못 함 | 모델만: 프로필 `model` | 사용량 미터 화면 |
| Antigravity | Neon, Carbon, Helium, Hydrogen, Opus 5.5, Sonnet 5.5 (`agy models`로 확인 [관찰]). Claude 5.6은 목록에 없다 | 세션 단위로 모델·effort 지정: `agy --model gemini-4-neon-high`처럼 ID 끝에 effort가 붙는다. 단계마다 다르게 하려면 세션을 따로 띄운다 | 설정 화면 |
| Amp | GPT-6 Astra, Sol 6.1 (모드별). Sol 6.2·Astra 6.2는 모델 목록에 없음. 외부 에이전트로 Claude Code | 지정 불가: 하위 에이전트는 스레드 모델 상속 | `amp usage` |
| Cline | 공급자 설정에 따라 OpenAI·Claude·DeepSeek·Qwen·GLM | 지정 불가: 하위 에이전트 모델 키 없음 | 확인 못 함 |
| Aider | litellm 공급자 | 하위 에이전트 없음: 메인·`--editor-model`·`--weak-model` 세 자리 | 확인 못 함 |
| Gemini CLI | Gemini 계열. 쓸 수 있는 버전은 확인 못 함 | 확인 못 함 | 확인 못 함 |

## 5. 단계별 배치 수준에 따른 적용

- **모델·effort 지정:** 배치표대로 단계마다 하위 에이전트를 띄운다.
- **모델만 지정:** 단계마다 모델은 배치표대로 정하고, effort는 세션 설정 하나로 맞춘다. 배치표 effort와 다른 단계는 배치 공유에 표시한다.
- **지정 불가:** 세션 모델 하나로 진행한다. 단계별 배치표는 제안으로 공유하고, 등급이 크게 다른 단계(T0와 T2 이상)가 섞이면 세션 모델 전환을 제안한다. Amp는 모드(`low`·`medium`·`high`) 전환으로 근사한다.
- **하위 에이전트 없음(Aider):** `--weak-model`에 T0, `--editor-model`에 T1, 메인(architect) 모델에 T2를 둔다.
- **새 세대가 없는 하네스:** 배치표의 자리에 같은 계열의 이전 세대(Opus 5.5, Sonnet 5.5, Astra 6.2)를 쓰고 배치 공유에 세대를 적는다. 목록은 세션마다 확인한다.
- Cursor는 지정한 모델을 쓸 수 없으면 호환 모델로 조용히 바꾼다 [문서]. 하위 에이전트에게 실제 사용한 모델을 결과에 적게 한다.
- Claude Code의 `haiku` 별칭은 Bedrock·Google Cloud·Foundry에서 Haiku 4.5를 가리킨다. `claude-haiku-5-5`로 고정한다.

## 6. 승인 상태 확인 (Terra 규칙)

Astra 6.3은 '승인 불가' 환경에서도 작업 폴더가 격리돼 있고 권한 경계가 없는 단계라면 쓸 수 있다. 권한 경계가 있는 조작에는 쓰지 않는다(SKILL.md §3).

GPT-6.1 Terra를 쓸 수 있는 하네스는 Codex, OpenCode, GitHub Copilot, Factory Droid다(Cursor·Amp는 GPT-5.6 Terra만 확인). 다음 중 하나라도 해당하면 "승인 불가"로 보고 Terra를 배치하지 않는다. 확인할 수 없어도 "승인 불가"로 본다.

| 하네스 | 승인 불가 신호 |
| --- | --- |
| Codex CLI | `approval_policy = "never"`, `sandbox_mode = "danger-full-access"`, `--dangerously-bypass-approvals-and-sandbox`, 헤드리스 `codex exec`. 하위 에이전트는 부모의 승인 설정을 상속한다. 승인 정책은 셸 변수로 보이지 않으므로 `~/.codex/config.toml`·`.codex/config.toml`과 실행 플래그를 확인하거나 사용자에게 묻는다 |
| OpenCode | `"permission": "allow"` 또는 `bash`·`edit`가 `allow`, 헤드리스 `opencode run` |
| GitHub Copilot | `-p` 실행에 `--allow-all`·`--yolo`, `COPILOT_ALLOW_ALL`, autopilot 모드, cloud agent |
| Factory Droid | 헤드리스 `droid exec`. 그 밖의 설정은 확인 못 함 |
| Cline (BYOK로 Terra를 쓸 때) | CLI는 `--auto-approve` 기본값이 true. `spawn_agent`를 승인하면 하위 에이전트의 모든 동작이 승인된다 |
| Amp | 기본적으로 승인 없이 도구를 실행한다는 보고가 있다 [2차] |

공통: 사람이 승인할 수 없는 헤드리스 실행(`claude -p`, `codex exec`, `opencode run`, `agy -p`, `copilot -p`, `kilo run`, `droid exec`, `cursor -p`)에는 Terra를 넘기지 않는다.

## 7. 현재 모델·effort 확인

- Claude Code: 시스템 프롬프트의 모델 문구, 셸 `CLAUDE_EFFORT` [관찰].
- Codex: `~/.codex/config.toml`의 `model`·`model_reasoning_effort` (세션 중 `/model` 전환은 반영되지 않을 수 있음). effort를 지정하지 않으면 Sol 6.2·Terra 6.1은 low, Astra 6.3·Luna 6은 medium으로 실행된다 [관찰]. 쓸 수 있는 모델 ID는 `~/.codex/models_cache.json`의 `slug`로 확인한다.
- OpenCode·Kilo: `opencode.json`·`kilo.jsonc`의 `model`.
- Copilot: `COPILOT_MODEL`, `~/.copilot/settings.json`의 `model`·`effortLevel`. 커스텀 에이전트의 `model`이 우선한다.
- 그 밖에는 사용자에게 묻거나 "미상"으로 둔다. 모델의 자기 보고만으로 단정하지 않는다.
