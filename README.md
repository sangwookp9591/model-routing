<div align="center">

<img src=".claude-plugin/icon.png" alt="model-routing" width="128" height="128">

# model-routing

**구독·크레딧 한도 안에서, 작업 단계마다 맞는 모델을.**

Claude · OpenAI · Gemini를 실제 사용자 평가, 작업당 비용, 독립 벤치마크 순으로 비교해<br>
구독의 남은 사용량과 갱신일에 맞춰 단계마다 모델, effort, 세션 환경을 고르는 에이전트 스킬

[![version](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fsangwookp9591%2Fmodel-routing%2Fmain%2F.claude-plugin%2Fplugin.json&query=%24.version&label=version&color=4f46e5)](.claude-plugin/plugin.json)
[![license](https://img.shields.io/github/license/sangwookp9591/model-routing?color=22c55e)](LICENSE)
[![harnesses](https://img.shields.io/badge/harnesses-13-f59e0b)](#지원-하네스)
[![budget aware](https://img.shields.io/badge/budget-subscription_·_credits_·_API-10b981)](#3-예산에-따라-배치가-바뀐다)
[![evidence](https://img.shields.io/badge/evidence-user_ratings_·_cost_·_benchmarks-0ea5e9)](#근거)

[빠른 시작](#빠른-시작) · [무엇이 다른가](#무엇이-다른가) · [동작 방식](#동작-방식) · [지원 하네스](#지원-하네스) · [설치](#설치) · [사용법](#사용법) · [규칙 원문 `SKILL.md`](SKILL.md)

</div>

---

## 빠른 시작

```bash
npx skills add sangwookp9591/model-routing -g -a claude-code codex -y
```

`-a` 뒤에는 쓰는 하네스를 적는다(→ [하네스별 id](#지원-하네스)). 세션을 새로 열고 요청한다.

```text
/model-routing
결제 모듈 리팩토링을 단계로 나눠서, 지금 남은 사용량에 맞는 모델·effort 배치표를 먼저 보여줘.
```

```text
Claude Max 5x 보통 (주간 37%, 01-06 16:00 갱신) · Codex 여유 (주간 11%, 01-08 갱신) · 승인 가능

| 작업 단계               | 등급    | 모델 / effort       | 구독 · 환경            | 근거 (강도)                | 결과 확인 방법        |
| ----------------------- | ------- | ------------------- | ---------------------- | -------------------------- | --------------------- |
| 호출부 탐색·의존성 정리 | T0 기계 | Haiku 5.5 / low     | Claude · 하위 에이전트 | 지금 하네스의 T0 (중간)    | 호출부 목록           |
| DTO·Mapper 분리         | T1 코딩 | Sonnet 5.6 / low    | Claude · 하위 에이전트 | 지금 하네스의 T1 (중간)    | 타입 검사·단위 테스트 |
| 재시도·멱등성 재설계    | T2 코딩 | Astra 6.3 / medium  | Codex · worktree       | 1순위이고 Codex 여유 (중간) | 동시성 테스트         |
| 독립 리뷰               | T1 판단 | Sonnet 5.6 / medium | Claude · 읽기 전용     | 구현과 다른 계열 (낮음)    | 지적 사항 처리        |
```

> [!TIP]
> Claude Code 플러그인으로도 설치할 수 있다: `/plugin install model-routing --marketplace sangwookp9591/model-routing`

## 무엇이 다른가

모델 선택 가이드는 대부분 "어떤 모델이 가장 좋은가"에 답한다. 이 스킬은 **"내 플랜에 남은 사용량으로, 이 단계에 무엇을 쓰는 게 맞는가"**에 답한다.

| | |
| --- | --- |
| 🧭 **환경부터 확인** | 하네스(Claude Code, Codex, OpenCode, Copilot, Cursor 등), 쓸 수 있는 모델, 승인 설정, 과금 방식을 먼저 정한다. 같은 요청도 환경이 다르면 배치가 다르다 |
| 💳 **과금 단위로 비용 계산** | 구독은 한도 소진량, 크레딧은 차감 크레딧, API는 작업당 달러로 비교한다. 토큰 단가만 보지 않는다 |
| 📉 **남은 사용량에 따라 조정** | 예산이 여유·보통·부족·소진 중 어디인지에 따라 effort와 모델을 단계적으로 낮춘다. 낮추면 안 되는 단계는 지킨다 |
| 🧩 **단계별 배치** | 작업을 단계로 나누고 등급(T0~T3)을 매긴 뒤 등급마다 모델 × effort를 고른다. 작업 전체를 한 모델에 맡기지 않는다 |
| 📊 **근거와 강도 표시** | 실제 사용자 평가를 가장 먼저 보고, 작업당 비용, 독립 측정, 제조사 발표 순으로 본다. 배치마다 근거 강도(높음·중간·낮음)를 붙인다. '낮음'은 실제 과제로 채점해 확정한다 |
| 🛡️ **안전 규칙** | 승인 없는 실행에는 Terra를, 권한 경계 작업에는 Terra와 Astra 6.3을 쓰지 않는다. 권한 경계 작업, 사람에게 나가는 최종본, 보안 리뷰는 예산이 모자라도 낮추지 않고 멈춰서 묻는다 |

### 왜 필요한가

- **한도는 모델마다 다르게 줄어든다.** Codex(ChatGPT Plus)에서 5시간 동안 보낼 수 있는 메시지는 Luna 350~3,000건, Terra 35~285건, Sol 6.2 17~180건, Astra 6.3 18~150건이다. 크레딧 단가로는 Astra 6.3이 Terra의 8배다 [공식].
- **effort를 올리는 것이 손해일 때가 많다.** Artificial Analysis Intelligence Index v5.1에서 Sonnet 5.6 `high`(54점·작업당 $1.42)는 Opus 5.6 `low`(59점·$1.44)와 비용이 같은데 5점 낮다. Luna `max`(24점·$0.27)는 Terra `low`(25점·$0.08)보다 비싸고 낮다. Sol 6.2 `max`(54점·11.4분)는 Astra 6.3 `medium`(54점·3.0분)과 점수가 같은데 시간이 약 4배다 [독립].
- **하네스마다 할 수 있는 일이 다르다.** Claude Code·Codex는 단계마다 모델과 effort를 따로 줄 수 있다. Copilot은 모델만, Antigravity는 세션 단위로 정할 수 있고, Amp·Cline은 하위 에이전트 모델을 따로 정할 수 없다. 같은 배치표라도 적용 방식이 달라야 한다.

## 동작 방식

```mermaid
flowchart TD
    A([요청]) --> P["0. 환경 프로필<br/>하네스 · 모델 · 승인 · 과금 · 예산"]
    P --> S[처리 단계로 분해]
    S --> T["등급표<br/>T0 기계 · T1 일반 · T2 어려움 · T3 최상위"]
    T --> M["배치표<br/>OpenAI / Claude / Gemini 열"]
    M --> B{예산 상태}
    B -->|여유| R1[1순위 그대로]
    B -->|보통| R2["속도 옵션 끄기<br/>T0·T1 effort 한 단계↓"]
    B -->|부족| R3["여유 있는 구독으로 넘기기<br/>없으면 effort 한 단계↓"]
    B -->|소진| R4([멈추고 선택지 보고])
    R1 & R2 & R3 --> W["세션 환경<br/>현재 세션 · 하위 에이전트 · 다른 CLI · worktree"]
    W --> V([테스트 · 대조로 검증])
    V -->|품질 부족| U["effort 대신<br/>다음 모델의 낮은 effort"]
    U --> V
```

> [!IMPORTANT]
> **낮추지 않는 단계:** 로그인·결제·삭제처럼 권한 경계가 있는 조작, 사람에게 나가는 최종본, 보안 리뷰는 예산 상태와 관계없이 등급과 모델을 유지한다. 예산이 모자라면 멈추고 묻는다.

### 1. 환경 프로필

세션마다 한 번 다섯 가지를 정한다.

| 항목 | 정하는 방법 |
| --- | --- |
| 하네스 | 지금 쓸 수 있는 도구 이름 → 셸 변수 → 질문. 하네스를 중첩 실행하면 바깥 변수가 남으므로 도구 이름을 우선한다 |
| 모델·배치 수준 | 쓸 수 있는 모델 계열과 실제 모델 ID, 단계마다 모델·effort를 줄 수 있는지 |
| 승인 상태 | 사람이 승인할 수 있는가. 헤드리스·무승인 설정·확인 불가면 '승인 불가' |
| 과금·플랜 | 구독(Claude Max, ChatGPT Plus 등), 크레딧(Copilot, Cursor, OpenCode Go 등), API 종량제 |
| 예산 상태 | `scripts/usage.py`가 Claude Code·Codex·Antigravity의 사용률과 갱신 시각을 읽어 판정한다(Python 3.9 이상, 모델 호출 없음). 읽을 수 없는 구독은 한 번 묻는다 |

### 처음 설정

처음 쓸 때 한 번, 감지한 구독을 보여 주고 아래를 승인받아 `~/.model-routing/config.json`에 저장한다. 모든 하네스와 프로젝트가 함께 쓴다.

- 쓸 구독과 플랜. Claude Code, Codex, Antigravity는 자동으로 읽고 나머지는 직접 적는다
- 구독별로 코드를 보내도 되는지
- 다른 CLI의 헤드리스 실행, worktree 만들기, 배치 로그 남기기

배포·삭제 같은 권한 작업, 추가 요금, Fable은 설정과 관계없이 매번 승인받는다. 절차는 [`references/setup.md`](references/setup.md)에 있다.

### 2. 등급과 배치

등급표가 작업 유형을 등급·능력으로, 배치표가 등급·능력을 모델 × effort로 바꾼다. 아래는 예산이 **여유**일 때의 1순위다.

| 등급·능력 | 이런 단계 | OpenAI | Claude | Gemini | 근거 강도 |
| --- | --- | --- | --- | --- | --- |
| **T0** 기계 | 검색, 로그 분류, 빌드·테스트 실행 | **Luna `low`** | Haiku 5.5 `low` | Helium `low` | 중간 |
| **T1** 코딩 | CRUD, 단일 이슈 버그, 테스트 작성 | **Sol 6.2 `medium`** | Sonnet 5.6 `low` | Helium `medium` | 중간 |
| **T1** 판단 | 계획, 남은 작업 정리, 일반 리뷰 | **Sol 6.2 `medium`** | Sonnet 5.6 `medium` | Neon `medium` | 낮음 |
| **T1** 시각 | 스크린샷·차트·문서 이미지, 읽기 위주 화면 조작 | **Astra 6.3 `medium`** | Sonnet 5.6 `medium` | Helium `medium` | 중간 |
| **T1** 사실 | 원문 기반 요약·추출 | **Sol 6.2 `medium`** | Sonnet 5.6 `low` | Helium `medium` | 낮음 |
| **T2** 코딩 | 원인 불명 디버깅, 다중 파일, 동시성 | **Astra 6.3 `medium`** | Opus 5.6 `medium` | Neon `high` | 중간 |
| **T2** 디자인 | 새 화면, 3D·영상 / 시안 재현 | **Astra 6.3 `high`** (새 화면) | **Opus 5.6 `medium`** (시안 재현) | Neon `high` | 중간 |
| **T2** 판단 | 중요한 설계·리뷰 (보안 리뷰는 Astra `high`) | Astra 6.3 `high` | **Opus 5.6 `high`** | Neon `high` | 중간 |
| **T2** 권한 🔒 | 로그인, 결제, 삭제, 배포 | Sol 6.2 `medium` | **Opus 5.6 `medium`** | Neon `high` | 낮음 |
| **T2** 사실 | 오류 비용이 큰 질의 | Astra 6.3 `high` | **Opus 5.6 `high`** | Carbon `medium` | 중간 |
| **T2** 글 | 사람에게 나가는 문서 | Astra 6.3 `high` | **Opus 5.6 `medium`**, 최종본 `high` | Neon `high` | 중간 |
| **T3** 코딩 | 저장소 단위 수정·마이그레이션 | Astra 6.3 `high` | **Opus 5.6 `high`** | Neon `xhigh` | 중간 |
| **T3** 연구 | 장시간 조사, 여러 시스템 종합 | **Astra 6.3 `high`** | Opus 5.6 `high` | Carbon `high` | 중간 |

굵은 글씨가 세 계열을 모두 쓸 수 있을 때의 1순위다. Fable 5.2는 사용자 평가 1위지만 비용이 커서 사용자가 승인할 때만 쓴다. 생물·암호·사이버보안처럼 Claude 5.6의 안전장치가 걸리는 작업은 다른 계열에 둔다. 근거 수치는 [`references/placement.md`](references/placement.md)에 있다.

### 3. 예산에 따라 배치가 바뀐다

같은 작업이 남은 사용량에 따라 이렇게 달라진다(Codex, OpenAI 계열).

| 단계 | 등급 | 🟢 여유 | 🟡 보통 | 🔴 부족 |
| --- | --- | --- | --- | --- |
| 호출부 탐색 | T0 | Luna `low` | Luna `low` | Luna `low` |
| DTO·Mapper 분리 | T1 코딩 | Sol `medium` | Sol `low` | Sol `low` |
| 재시도·멱등성 재설계 | T2 코딩 | Astra `medium` | Astra `medium` | Sol `high` |
| 스테이징 결제 시나리오 🔒 | T2 권한 | Sol `medium` | Sol `medium` | Sol `medium` (유지) |
| 저장소 전체 마이그레이션 | T3 코딩 | Astra `high` | Astra `high` | Astra `medium` |
| 남은 작업 정리 | T1 판단 | Sol `medium` | Sol `medium` | 급하지 않으면 미루자고 제안 |

| 예산 상태 | 판정 기준 | 조정 |
| --- | --- | --- |
| 🟢 여유 | 이 속도면 갱신 전에 한도가 남는다 | 배치표 1순위 |
| 🟡 보통 | 사용률 80% 이상, 또는 20% 이상이면서 소진 속도 1.0 초과 | Fast 같은 속도 옵션 끄기, 반복 검토와 하위 에이전트 수 줄이기, 확인 가능한 T0·T1 effort 한 단계↓. T2 이상은 유지 |
| 🔴 부족 | 사용률 95% 이상, 80% 이상이면서 소진 속도 1.0 초과, 또는 30% 이상이면서 1.5 초과 | 여유 있는 다른 구독의 같은 등급으로 넘기기. 없으면 T2 이상 effort 한 단계↓, 구매한 크레딧이면 Astra 대신 Sol `high`, 급하지 않은 판단 단계는 미루기 |
| ⛔ 소진 | 한도 도달 | 멈추고 보고: 리셋 대기, 다른 과금으로 넘기기, 추가 사용 켜기. 추가 비용은 승인 없이 쓰지 않는다 |
| ❔ 알 수 없음 | 읽을 수 없고 사용자도 모름 | 1순위로 시작하고, 한도 경고나 "limit" 오류가 나오면 즉시 다시 정한다 |

소진 속도는 사용률을 창에서 지난 시간의 비율로 나눈 값이다. 창 중 가장 나쁜 쪽을 기준으로 한다. 곧 갱신되면 모델을 낮추지 않고 기다리고, 주간 한도가 하루 안에 갱신되는데 많이 남았으면 그 구독을 먼저 쓴다. 기준값은 벤더가 정한 것이 아니라 이 스킬의 설계 판단이다. 과금별 세부 규칙은 [`references/plans.md`](references/plans.md)에 있다.

### 4. 승격은 effort가 아니라 다음 모델로

품질이 모자라면 effort를 끝까지 올리지 않고 **다음 모델의 낮은 effort**로 넘긴다. 어려운 부분만 넘기고, 해결 방향이 정해지면 후속 작업은 1순위 모델로 돌아온다.

```text
OpenAI  Luna low ──▶ Sol medium ──▶ Astra medium ──▶ Astra high ──▶ 다른 계열
Claude  Haiku low ──▶ Sonnet low ──▶ Opus medium ──▶ Opus high ──▶ 다른 계열
Gemini  Helium low ──▶ Helium medium ──▶ Neon high ──▶ Neon xhigh ──▶ 다른 계열
```

실패 횟수만으로 올리지 않는다. 재현 조건, 누락된 입력, 권한·환경 문제를 먼저 확인한다.

## 지원 하네스

하네스마다 쓸 수 있는 모델과 단계별 배치 수준이 다르다. 스킬은 감지한 하네스에 맞춰 적용 방법을 바꾼다.

| 하네스 | `npx skills` id | 배치 대상 모델 | 단계별 배치 | 사용량 확인 |
| --- | --- | --- | --- | --- |
| Claude Code | `claude-code` | Claude 계열 | 🟢 모델·effort | `/usage`, 상태 표시줄 |
| Codex CLI | `codex` | OpenAI 계열 (Astra 6.3 포함) | 🟢 모델·effort | `/status` |
| OpenCode | `opencode` | 공급자 설정에 따라 OpenAI·Claude·오픈 모델 | 🟢 모델·effort | 콘솔 (Go) |
| Kilo Code | `kilo` | 게이트웨이·BYOK로 여러 계열 | 🟢 모델·effort | `kilo stats` |
| Cursor | `cursor` | Claude 계열, Kimi·GLM·DeepSeek (GPT는 5.6 세대만 확인) | 🟢 모델·effort | 에디터 설정 |
| Factory Droid | `droid` | OpenAI 계열 (Sol 6.2·Astra 6.2 포함), BYOK | 🟢 모델·effort | `/limits` |
| GitHub Copilot | `github-copilot` | OpenAI·Claude 계열, Kimi K3 | 🟡 모델만 | `/usage`, 푸터 |
| Devin Desktop·CLI (구 Windsurf) | `windsurf`, `devin` | GPT-6 Astra, Sol 6.1, 오픈 모델 (6.2는 확인 못 함) | 🟡 모델만 | 사용량 미터 |
| Antigravity | `antigravity` | Neon·Carbon·Helium, Opus·Sonnet 5.5 (5.6은 없음) | 🟡 세션 단위 모델·effort (`agy --model`) | `agy usage` |
| Amp | `amp` | GPT-6 Astra, Sol 6.1 (6.2는 목록에 없음) | 🟠 지정 불가 (모드 전환으로 근사) | `amp usage` |
| Cline | `cline` | 공급자 설정에 따라 OpenAI·Claude·DeepSeek·Qwen·GLM | 🟠 지정 불가 | — |
| Aider | — | litellm 공급자 | ⚪ 세 자리(메인·editor·weak) | — |
| Gemini CLI | `gemini-cli` | Gemini 계열 (버전 확인 못 함) | ⚪ 확인 못 함 | — |

Claude Code, Codex, Antigravity는 2026-12-22에 확인했고 나머지 목록은 그 전 확인값이다. 새 세대가 없는 하네스에서는 같은 자리에 같은 계열의 이전 세대(Opus 5.5, Sonnet 5.5, Astra 6.2)를 쓴다.

🟢 단계마다 하위 에이전트를 띄워 모델·effort를 지정한다. 🟡 모델은 단계마다, effort는 세션 설정 하나로 맞춘다. Antigravity는 단계마다 세션을 따로 띄운다. 🟠 세션 모델 하나로 진행하고 배치표는 제안으로 공유한다. 등급 차이가 크면 세션 모델 전환을 제안한다. ⚪ 하위 에이전트가 없거나 확인하지 못했다. 다른 모델로 몰래 대체하지 않는다.

<details>
<summary><b>감지 신호와 승인 상태 확인</b></summary>

- **도구 이름**이 가장 믿을 만하다. 예: Claude Code `Agent`, Cline `spawn_agent`, Devin `run_subagent`, Antigravity `invoke_subagent`, Factory Droid `Task` + `GenerateDroid`.
- **셸 변수**는 보조 신호다. 예: `CLAUDECODE`, `CODEX_THREAD_ID`, `ANTIGRAVITY_AGENT`, `CURSOR_AGENT`, `GEMINI_CLI`. Amp도 `CLAUDECODE`를 설정한다는 보고가 있어 이것만으로 Claude Code라고 단정하지 않는다.
- `AGENTS.md`, `.agents/skills`, `.claude/skills`는 여러 하네스가 함께 읽으므로 근거로 쓰지 않는다.
- **Terra 승인 규칙:** Codex `approval_policy = "never"`나 `danger-full-access`, OpenCode `"permission": "allow"`, Copilot `--allow-all`·`--yolo`, Cline CLI 기본 자동 승인, 그리고 모든 헤드리스 실행(`claude -p`, `codex exec`, `opencode run`, `copilot -p` 등)에서는 Terra를 배치하지 않는다. OpenAI 시스템 카드에서 Terra는 max effort에서 차단을 인지하고도 다른 경로로 작업을 끝낸 비율이 29.60%였다 [제조사]. Astra 6.3도 29.28%라 권한 경계가 없고 격리된 작업에만 배치한다.

전체 표는 [`references/harnesses.md`](references/harnesses.md)에 있다.

</details>

## 오픈 모델

세 계열을 쓸 수 없거나 모두 예산이 부족할 때만 쓴다.

| 자리 | 오픈 모델 | 근거 |
| --- | --- | --- |
| T1 코딩 | DeepSeek V4.1 Flash 1214 `max` | arena 코딩 세션 1188·$0.26, Terminal-Bench 4.1 57% |
| T2 코딩 | Kimi K3.2 Flash `max` | arena 코딩 세션 1268·$0.48·24.5분, WebDev 1776·$0.30 |

- 보안 작업에는 오픈 모델을 쓰지 않는다.
- 회사 코드나 민감한 데이터는 사용자 확인 없이 해외 공식 API로 보내지 않는다.

## 설치

세 방법 중 하나만 고른다. 같은 스킬을 두 방법으로 설치하면 중복으로 로드된다. 설치 후에는 세션을 새로 열어야 스킬이 인식된다.

| 방법 | 대상 | 업데이트 | 맞는 경우 |
| --- | --- | --- | --- |
| [1. `npx skills`](#방법-1-npx-skills-권장) | 위 표의 하네스 대부분 | 명령 한 줄 | 여러 하네스를 쓸 때 **(권장)** |
| [2. Claude Code 플러그인](#방법-2-claude-code-플러그인) | Claude Code | 자동 업데이트 가능 | Claude Code만 쓸 때 |
| [3. git clone + 링크](#방법-3-git-clone--링크) | 스킬 폴더를 읽는 모든 하네스 | `git pull` | 스킬을 직접 고치며 쓸 때 |

### 방법 1. `npx skills` (권장)

Node.js 22.20 이상이 필요하다(skills CLI 1.7.4 기준). `-a` 뒤에 쓰는 하네스 id를 나열한다.

```bash
# Claude Code + Codex
npx skills add sangwookp9591/model-routing -g -a claude-code codex -y

# 여러 하네스에 한 번에
npx skills add sangwookp9591/model-routing -g -a claude-code codex opencode cursor github-copilot -y
```

| 옵션 | 의미 |
| --- | --- |
| `-g` | 사용자 전역에 설치. 빼면 현재 프로젝트에만 설치 |
| `-a <id ...>` | 설치 대상 하네스. id는 [지원 하네스](#지원-하네스) 표 참고 |
| `-y` | 확인 질문 생략 |

> [!WARNING]
> - **`-a`를 꼭 적는다.** 하네스 안에서 다른 하네스를 중첩 실행하면 `npx skills`가 바깥 하네스로 판단해 엉뚱한 경로에 설치할 수 있다.
> - **Cline:** `npx skills`는 `.agents/skills`에 설치하지만 Cline 공식 문서는 프로젝트 `.cline/skills`·`.clinerules/skills`·`.claude/skills`와 전역 `~/.cline/skills`만 적고 있다. 전역으로 쓰려면 `~/.cline/skills/model-routing`에 링크를 두고, 프로젝트 단위라면 `-a cline claude-code`로 `.claude/skills`에도 설치한다.
> - **Aider**는 SKILL.md를 지원하지 않는다. 배치표를 `--weak-model`(T0), `--editor-model`(T1), 메인 모델(T2) 설정의 참고로 쓴다.

설치 확인: `npx skills list -g`

### 방법 2. Claude Code 플러그인

Claude Code 2.1.275 이상에서는 세션 안에서 한 줄로 설치한다.

```text
/plugin install model-routing --marketplace sangwookp9591/model-routing
```

<details>
<summary>이전 버전 · 터미널에서 설치하기</summary>

```text
/plugin marketplace add sangwookp9591/model-routing
/plugin install model-routing@model-routing
```

터미널에서는 같은 동작을 `claude plugin ...`으로 실행한다.

```bash
claude plugin marketplace add sangwookp9591/model-routing
claude plugin install model-routing@model-routing
```

</details>

설치 후 `/reload-plugins`를 실행하거나 세션을 새로 연다. 플러그인으로 설치한 스킬의 명시적 호출 이름은 `/model-routing:model-routing`이다.

자동 업데이트는 직접 추가한 마켓플레이스에서 기본으로 꺼져 있다. `/plugin` → **Marketplaces** → `model-routing` → **Enable auto-update**로 켠다.

### 방법 3. git clone + 링크

<details>
<summary>Node.js 없이 쓰거나, 스킬을 직접 고치면서 쓰고 싶을 때</summary>

```bash
git clone https://github.com/sangwookp9591/model-routing.git ~/skills/model-routing
mkdir -p ~/.claude/skills ~/.agents/skills
ln -s ~/skills/model-routing ~/.claude/skills/model-routing   # Claude Code, OpenCode
ln -s ~/skills/model-routing ~/.agents/skills/model-routing   # Codex, Cursor, Copilot, Kilo, Droid, Devin, Gemini CLI
```

같은 경로에 이미 스킬이나 링크가 있으면 `ln -s`가 실패한다. 기존 항목을 확인한 뒤 필요한 것만 교체한다. 프로젝트 단위로만 쓰려면 링크를 저장소 안의 `.claude/skills/`·`.agents/skills/`에 둔다.

</details>

### 업데이트와 제거

| 설치 방법 | 새 버전 확인 | 업데이트 | 제거 |
| --- | --- | --- | --- |
| `npx skills` | `npx skills check` | `npx skills update model-routing` | `npx skills remove model-routing -g` |
| Claude Code 플러그인 | `/plugin` → **Installed** | `claude plugin update model-routing@model-routing` 또는 자동 업데이트 | `claude plugin uninstall model-routing@model-routing` |
| git clone | `git -C ~/skills/model-routing fetch && git -C ~/skills/model-routing status` | `git -C ~/skills/model-routing pull` | 링크와 clone 폴더 삭제 |

업데이트 후에는 세션을 새로 열어야 바뀐 규칙이 적용된다.

## 사용법

| 방식 | 방법 |
| --- | --- |
| **자동 호출** | 모델 배치, effort 선택, 사용량 절약, 작업 분배가 필요한 요청이면 에이전트가 스킬 설명을 보고 불러온다 |
| **명시적 호출** | Claude Code `/model-routing` (플러그인은 `/model-routing:model-routing`), Codex `$model-routing`, Kilo `/model-routing`, Devin Desktop `@model-routing` |

> [!NOTE]
> 스킬은 모델을 **고르고 배치표를 만드는** 규칙이다. 실제로 다른 모델을 띄우려면 하네스에 하위 에이전트·모델 선택 기능이 있어야 한다. 없으면 배치안을 제안만 하고 실제 실행 모델과 구분해 보고한다.

### 예시 1. 한도가 빠듯할 때

```text
/model-routing
이번 주 Claude 한도가 80% 넘게 찼어. 남은 작업을 정리하고 한도 안에서 끝낼 수 있게 배치해줘.
```

사용률과 갱신일을 읽어 상태를 정한다. 며칠 더 버텨야 하면 '부족'이고, 내일 갱신되면 급하지 않은 작업은 그 뒤로 미룬다. ChatGPT 구독처럼 여유 있는 다른 구독이 있으면 같은 등급의 그 계열로 넘기고, 없으면 T2 이상의 effort를 한 단계 낮춘다(Opus `medium` → `low`). 급하지 않은 추가 리뷰는 미루자고 제안한다.

### 예시 2. 실행 전에 배치표만 받기

```text
/model-routing
결제 모듈 리팩토링을 작업 단위로 나눠서, 작업별 모델·effort·근거·완료 기준 표만 먼저 보여줘. 실행은 아직 하지 마.
```

표 위에 환경 프로필 한 줄이 붙고, 단계마다 등급·근거 강도·결과 확인 방법이 나온다([빠른 시작](#빠른-시작)의 출력 예). Claude Code에서는 같은 단계가 Haiku `low` → Sonnet `low` → Opus `medium` → Sonnet `medium`으로 배치된다.

<details>
<summary><b>예시 3~6 더 보기</b> · 실패한 작업 넘기기, 화면·문서 작업, 모델 제한, 설정과 돌아보기</summary>

### 예시 3. 실패한 작업을 어디로 넘길지 판단

```text
/model-routing
Terra medium으로 이 race condition을 두 번 고쳤는데 테스트가 계속 간헐적으로 실패해. 다음에 어떻게 배치할지 판단해줘.
```

바로 올리지 않고 재현 조건·누락된 증거·환경 문제부터 확인한다. 동시성 문제는 T2 코딩이므로 Terra의 effort를 올리지 않고 어려운 부분만 Astra 6.3 `medium`(Claude Code면 Opus 5.6 `medium`)에 넘긴 뒤, 후속 작업은 1순위 모델로 돌려보낸다.

### 예시 4. 화면·문서 작업

```text
/model-routing
QA 스크린샷 40장에서 오류 화면을 분류하고 주간 보고서 초안을 써줘.
```

스크린샷 분류는 T1 시각이라 Astra 6.3 `medium`(Claude Code면 Sonnet 5.6 `medium`), 보고서 초안은 T2 글이라 Opus 5.6 `medium`에 둔다. 처음 몇 장은 정답과 대조해 채점한 뒤 배치를 확정한다.

### 예시 5. 모델 범위와 예산 지정

```text
/model-routing
이번 작업은 Claude 모델만 써. Opus는 리뷰 한 번에만 쓰는 수준으로.
```

사용자가 지정한 모델 범위·예산을 스킬 기본값보다 우선한다. 요청한 모델을 쓸 수 없으면 몰래 대체하지 않고 이유를 알린다.

### 예시 6. 처음 설정과 돌아보기

```text
/model-routing
라우팅 설정해줘.

/model-routing
지난 2주 동안 모델 배치가 적절했는지 보고, 고칠 게 있으면 제안해줘.
```

첫 요청은 구독을 감지해 보여 주고 허용 범위를 물은 뒤 저장한다. 두 번째 요청은 로그에서 규칙 위반, 실패, 승격을 찾아 근거 기록과 함께 수정안을 낸다. 배치표는 승인한 뒤에만 고친다.

</details>

## 근거

근거는 **실제 사용자 평가 → 작업당 비용 → 독립 벤치마크 → 제조사 발표** 순으로 본다. 확인일은 2026-12-22다.

| 출처 | 쓰는 곳 |
| --- | --- |
| [arena Agent](https://arena.ai/leaderboard/agent) (실사용 세션 543만 건) | 전체·코딩·업무·대화·이미지 작업의 사용자 평가와 작업당 비용 |
| arena [Text](https://arena.ai/leaderboard/text) · [WebDev](https://arena.ai/leaderboard/code/webdev) · [Vision](https://arena.ai/leaderboard/vision) 투표 | 글, 프런트엔드, 시각 |
| Hacker News 댓글 | 모델별 강점과 불만. 개발자에게 치우친 표본이다 |
| [Artificial Analysis Intelligence Index v5.1](https://artificialanalysis.ai/leaderboards/models) | 모델 × effort별 점수, 작업당 비용, 작업당 시간 |
| [Terminal-Bench 4.1](https://snorkel.ai/leaderboard/terminal-bench/), [Agents' Last Exam](https://snorkel.ai/leaderboard/agents-last-exam/) | 코딩, 장시간 작업 |
| 벤더 문서 | 기능, 가격, 한도, 안전장치 |

Opus 5.6과 Sonnet 5.6은 2026-12-21에 나와 arena의 사용자 평가가 아직 없다. 두 모델의 배치는 5.5의 사용자 평가와 5.6의 독립 측정으로 정한 잠정값이다. Reddit은 사람 확인 화면 때문에 읽지 못했다.

근거 강도는 **높음** = 사용자 평가와 독립 측정이 같은 방향, **중간** = 둘 중 하나만 있거나 서로 어긋남, **낮음** = 직접 근거가 없거나 제조사 발표뿐임이다. 사용자 평가는 [`references/user-voice.md`](references/user-voice.md), effort별 점수와 단가는 [`references/models.md`](references/models.md), 출처는 [`references/sources.md`](references/sources.md)에 있다.

## 세션 환경

모델과 함께 **어디서 돌릴지**도 정한다. 특정 작업 관리 도구가 필요하지 않다.

| 환경 | 맞는 작업 |
| --- | --- |
| 현재 세션 | 짧은 작업, 로그인·결제·삭제·배포처럼 사람 승인이 필요한 작업 |
| 하위 에이전트 | T0·T1, 같은 계열의 T2 |
| 다른 CLI 헤드리스 (`codex exec`, `claude -p`, `agy -p`) | 다른 계열 리뷰, 여유 있는 다른 구독으로 넘기는 단계 |
| 격리 worktree | 동시에 파일을 고치는 작업, 저장소 단위 수정 |
| 새 대화형 세션 | 사람이 지켜보며 이끄는 긴 작업 |
| 제안만 | 배치표만 원하거나 지금 세션으로는 할 수 없는 작업 |

쓸 수 없는 환경이면 다음으로 내려가고 그 사실을 적는다. 작업자나 터미널을 관리하는 도구를 이미 쓰고 있으면 순서와 상태는 그 도구가, 모델·effort·환경은 이 스킬이 맡는다. 실행 명령은 [`references/environments.md`](references/environments.md)에 있다.

독립 검증은 별도 컨텍스트에서 구현과 다른 모델로 한다. 테스트·빌드 확인 같은 기계적 검증은 Luna `low` 또는 Haiku `low`로 충분하고, 판단이 필요한 리뷰는 구현과 다른 계열의 T1 판단 배치를 따른다.

## 배치 로그와 화면

로그를 허용하면 배치마다 모델, 환경, **고른 이유**, 그때의 사용량, 결과를 이 컴퓨터의 `~/.model-routing/log.jsonl`에 남긴다. 코드와 프롬프트는 남기지 않는다.

- **Claude Code:** `/routing`을 입력하면 패널에 구독별 사용량·갱신일과 배치 기록이 나온다. 상태 표시줄에는 구독 상태가 한 줄로 나온다. 하위 에이전트와 다른 CLI가 실제로 실행한 모델도 기록해 계획과 대조한다.
- **다른 하네스:** `python3 <스킬 폴더>/scripts/routing.py review --days 14`로 같은 내용을 본다. 실제 실행 대조는 없다.

점검은 배치표의 1순위와 다른 배치, 소진된 구독이나 허용하지 않은 실행 같은 규칙 위반, 실패와 승격을 찾아 준다. 모인 기록으로 배치표를 고치는 방법은 [`references/logging.md`](references/logging.md)에 있다.

## 수정과 기여

- 규칙의 기준은 `SKILL.md`와 `references/`다. README는 요약과 사용법이므로 규칙을 바꾸면 함께 고친다.
- 수치를 추가할 때는 `references/sources.md`에 출처와 확인일을 남기고, 본문 수치에 `[사용자]`·`[독립]`·`[제조사]`를 붙인다. Artificial Analysis 지수는 버전이 다른 점수끼리 비교하지 않는다.
- 변경은 이슈나 PR로 제안한다.
- 배포할 변경은 `.claude-plugin/plugin.json`의 `version`(semver)을 올린 뒤 push한다. 버전을 그대로 두면 Claude Code 플러그인 사용자는 이전 사본을 계속 쓴다.
- `scripts/`를 고친 뒤에는 `python3 -m unittest discover -s tests`, `hooks/`를 고친 뒤에는 `claude plugin test .`를 실행한다. 배치표의 행 이름을 바꾸면 `scripts/routing.py`의 `TIERS`도 바꾼다.
- 매니페스트를 고친 뒤에는 저장소 루트에서 `claude plugin validate . --strict --profile directory`를 실행한다.

<details>
<summary><b>저장소 구조</b></summary>

```text
model-routing/
├── SKILL.md                     # 라우팅 순서, 제외 조건, 빠른 배치표 (스킬 본체)
├── references/
│   ├── harnesses.md             # 하네스 감지, 하네스별 모델·배치 수준, 승인 상태
│   ├── setup.md                 # 처음 설정: 구독 연결과 허용 범위
│   ├── logging.md               # 배치 로그 형식과 돌아보기
│   ├── environments.md          # 세션 환경 종류와 헤드리스 실행 명령
│   ├── plans.md                 # 과금 방식, 모델별 소진 속도, 예산 상태와 조정
│   ├── placement.md             # 등급표·배치표, 오픈 모델 대안, 단계 분해 예시
│   ├── opus-5-6.md              # Opus 5.6의 성향, 작업 나누는 기준, 브리프 틀
│   ├── models.md                # effort별 점수·비용·시간, 단가, 안전장치
│   ├── user-voice.md            # 실사용 순위와 사용자 후기
│   └── sources.md               # 출처와 확인일
├── scripts/usage.py             # 구독별 남은 사용량·갱신 시각 읽기
├── scripts/routing.py           # 설정, 사용량 캐시, 배치 로그와 점검
├── hooks/                       # Claude Code 화면(mod): /routing 패널, 상태 표시줄, 실행 기록
├── types/                       # mod 상태의 타입
├── tests/                       # 스크립트와 mod 테스트
├── README.md                    # 소개·설치·사용법
├── PRIVACY.md                   # 개인정보 처리방침
├── LICENSE                      # MIT
└── .claude-plugin/
    ├── plugin.json              # Claude Code 플러그인 매니페스트
    ├── marketplace.json         # 단일 플러그인 마켓플레이스
    └── icon.png                 # 디렉터리 목록 아이콘
```

</details>

---

<div align="center">

[MIT](LICENSE) · [개인정보 처리방침](PRIVACY.md) · [이슈 남기기](https://github.com/sangwookp9591/model-routing/issues)

</div>
