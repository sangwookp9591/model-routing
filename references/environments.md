# 세션 환경 고르기와 실행 방법

확인일: 2027-01-01. 명령은 Claude Code 2.1.358, Codex CLI 0.180.0, `agy`에서 가장 싼 모델로 실행해 확인했다 [관찰]. 다른 버전이면 `--help`로 다시 본다.

특정 도구를 전제하지 않는다. 지금 환경에서 **할 수 있는 것**만 확인하고, 그 안에서 고른다.

## 1. 할 수 있는 것 확인

하네스 이름을 몰라도 아래 네 가지면 정할 수 있다.

| 질문 | 확인 방법 | 가능하면 |
| --- | --- | --- |
| 하위 에이전트를 띄우고 모델을 지정할 수 있는가 | 지금 가진 도구의 인자에 `model`이 있는지 본다 | E2 |
| 셸에서 다른 에이전트 CLI를 실행할 수 있는가 | `command -v claude codex agy opencode copilot droid` | E3, E4 |
| git 저장소이고 worktree를 만들 수 있는가 | `git rev-parse --is-inside-work-tree` | E4 |
| 사람이 지금 승인할 수 있는가 | 대화형 세션인지, 무승인 설정인지 본다. 모르면 불가 | E1에서 권한 작업 |

## 2. 환경 종류

| 환경 | 내용 | 맞는 작업 | 쓰지 않을 때 |
| --- | --- | --- | --- |
| **E1 현재 세션** | 지금 대화에서 바로 한다 | 짧은 작업, 대화 맥락이 필요한 작업, 권한 경계가 있는 조작 | 긴 로그나 탐색으로 맥락이 채워질 때 |
| **E2 하위 에이전트** | 같은 하네스에서 모델·effort를 지정해 띄운다 | T0·T1, 같은 계열의 T2, 맥락을 따로 두는 리뷰 | 하네스가 모델 지정을 지원하지 않을 때 |
| **E3 다른 CLI 헤드리스** | 다른 계열을 한 번 실행하고 결과를 받는다 | 다른 계열 리뷰, 다른 구독으로 넘기는 단계 | 실행 중 사람의 답이나 승인이 필요할 때 |
| **E4 격리 worktree** | E2·E3를 별도 worktree에서 실행한다 | 여러 작업자가 동시에 파일을 고칠 때, T3 코딩 | 읽기만 하는 작업, 커밋하지 않은 변경에 기대는 작업 |
| **E5 새 대화형 세션** | 사용자가 모델을 정해 새로 연다 | 사람이 지켜보며 이끌 긴 T2·T3, 지금 세션에서 모델을 못 바꿀 때 | 한두 번에 끝나는 작업 |
| **E6 제안만** | 배치표와 실행 명령을 주고 사용자가 고른다 | 배치만 원할 때, 지금 세션으로는 할 수 없을 때 | 현재 세션에서 바로 할 수 있을 때 |

## 3. 작업 수준별 기본 환경

| 작업 | 기본 | 권한 |
| --- | --- | --- |
| T0 | E2. 한두 번이면 E1 | 읽기 전용 |
| T1 코딩 | E2. 둘 이상이 동시에 고치면 E4 | 작업 폴더 쓰기 |
| T1 판단·사실·시각 | E2 | 읽기 전용 |
| T2 코딩·디자인 | 1순위 계열이 지금 하네스에 있으면 E2, 없으면 E3 | 작업 폴더만 쓰는 샌드박스. 샌드박스가 없으면 헤드리스 Astra는 E4 |
| T2 판단·사실·글 | 위와 같음 | 읽기 전용, 결과는 글로 받는다 |
| T2 권한 | **E1만.** 승인할 사람이 없으면 멈춘다 | 사람 승인 |
| T3 | E4 또는 E5 | 작업 폴더 쓰기 |
| 독립 검증 | 구현과 다른 계열. 지금 하네스에 있으면 E2, 없으면 E3. 한 계열뿐이면 E2의 다른 모델 | 읽기 전용 |

원하는 환경을 쓸 수 없으면 이 순서로 내려간다: **E2 → E3 → E5 → E1**. 사용자가 실행 말고 배치만 원하거나 지금 세션으로는 할 수 없는 일이면 E6으로 한다. 내려간 사실을 배치표에 적는다.

- **모델이 하나뿐이면** 모델은 그대로 두고 effort와 작업 순서만 정한다. effort는 배치표에서 그 모델이 있는 같은 능력의 행을 따르고, 없으면 T0·T1은 low, T2·T3는 medium으로 둔다. SKILL.md §5의 '쓰지 않는 조합'은 다른 모델로 바꿀 수 있을 때의 이야기라, 결과가 부족하면 high까지 올려도 된다. effort도 못 바꾸면 그대로 진행하고 그렇게 보고한다.
- **내가 작업자로 불렸으면** 맡은 조각만 한다. 다시 나누거나 다른 모델을 띄우지 않는다. 지금 모델로 어려우면 이유와 추천 배치를 부른 쪽에 보고한다.
- **작업자끼리** 같은 파일을 쓰게 하지 않는다. 먼저 파일이나 폴더로 나누고, 안 되면 E4로 가른다.
- **외부 작업 관리 도구**(작업자·터미널·worktree를 관리하는 도구)는 사용자나 프로젝트 지침이 정했을 때 쓴다. 그때도 모델·effort·권한은 이 표로 정해 그 도구의 실행 인자로 넘긴다. 도구가 모델 지정을 지원하지 않으면 실제로 쓴 모델을 확인해 보고한다.

## 4. 헤드리스 실행 명령

브리프를 파일로 쓰고 표준 입력으로 넘긴다. 따옴표 문제가 없고 기록이 남는다.

**읽기 전용: 조사, 리뷰**

```bash
codex exec -m gpt-6.2-sol --effort medium -s read-only -o out.md - < brief.md
claude -p --model claude-opus-5-6 --effort high --permission-mode plan --permission-prompts none < brief.md > out.md
agy --model gemini-4-neon-medium --mode plan -p "$(cat brief.md)" < /dev/null > out.md
```

**파일 수정: 구현**

```bash
codex exec -m gpt-6.2-sol --effort medium -s workspace-write -o out.md - < brief.md
claude -p --model claude-sonnet-5-6 --effort low --permission-mode acceptEdits --permission-prompts none < brief.md > out.md
agy --model gemini-4-neon-high --mode accept-edits --sandbox -p "$(cat brief.md)" < /dev/null > out.md
```

**격리:** 위 구현 명령에 `codex exec --worktree`나 `claude -p -w <이름>`을 더한다. agy는 `git worktree add ../<이름> -b <브랜치>` 뒤 그 폴더에서 실행한다.

- worktree에는 커밋하지 않은 변경이 없다.
- 결과는 원래 폴더에 생기지 않는다. Codex는 `~/.codex/worktrees/` 아래(브랜치 없는 상태), Claude Code는 `.claude/worktrees/<이름>`(브랜치 `worktree-<이름>`)에 만든다 [관찰]. `git worktree list`로 찾아 diff를 확인하고 옮긴다.
- 실행이 끝나도 worktree는 남는다. 결과를 옮긴 뒤 사용자에게 알리고 지운다.

주의할 점:

- effort는 전용 인자로 준다. `codex exec`의 `-c model_reasoning_effort=...`는 0.180.0에서 폐기 예정이다. `agy`는 모델 ID 끝의 effort와 `--effort` 둘 다 된다.
- `codex exec`는 승인 요청을 바로 거절하고, `claude -p --permission-prompts none`도 물어야 할 일을 거절한다. 거절로 빠진 일이 없는지 결과에서 확인한다.
- `--dangerously-bypass-approvals-and-sandbox`, `--permission-mode bypassPermissions`, `--dangerously-skip-permissions`는 쓰지 않는다. 권한이 모자라면 사용자에게 묻는다.
- 결과 파일이 비었거나 종료 코드가 0이 아니면 실패로 본다. `head`처럼 출력을 중간에 끊는 명령에 연결하면 실행이 끊겨 결과 파일이 빌 수 있다 [관찰].
- 실제로 쓴 모델을 확인한다. `codex exec`는 시작 로그의 `model:`·`reasoning effort:`, `claude -p --output-format json`은 `modelUsage`에 나온다.
- 오래 걸리는 실행은 하네스의 백그라운드 실행을 쓰고 완료 알림을 기다린다.
- 다른 CLI로 보내면 그 회사로 코드가 나간다. 설정에서 `send_code`를 허용한 구독이거나 사용자가 이번에 쓰라고 한 경우에만 보낸다.

OpenCode, Copilot, Droid, Cursor도 헤드리스 실행이 있지만 모델·effort 인자는 확인하지 않았다. `--help`로 확인하고 쓴다.

## 5. 브리프에 넣을 것

받는 쪽은 지금 대화를 모른다. 목표, 합격 기준, 유지할 것, 필요한 파일 경로, 하지 말 것, 보고 형식을 적는다. 틀은 `opus-5-6.md`에 있고 다른 모델에도 쓸 수 있다.
