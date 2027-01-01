# 처음 설정

`scripts/routing.py status`가 '설정 안 됨'이면 배치하기 전에 한 번 한다. 쓰는 구독과 허용 범위를 사용자에게 승인받아 `~/.model-routing/config.json`에 저장한다. 모든 하네스와 프로젝트가 이 설정을 함께 쓴다.

사용자가 급한 일을 맡겼으면 설정을 나중으로 미뤄도 된다. 그때는 이번 배치에 필요한 것만 묻고, 로그는 남기지 않는다.

## 1. 감지

```bash
python3 <스킬 폴더>/scripts/routing.py detect
```

설치된 CLI, 플랜, 사용률, 갱신 시각이 나온다. 아무것도 저장하지 않는다.

- **설치됐지만 상태가 '알 수 없음':** `reason`을 보고, 로그인이 필요하면 `login`의 명령을 사용자에게 알려 준다. 로그인은 사용자가 직접 한다. 비밀번호나 키를 대신 받지 않는다. 끝나면 `detect`를 다시 실행한다.
- **설치되지 않은 CLI:** 설치를 권하지 않는다. 사용자가 쓰고 싶다고 할 때만 안내한다.

## 2. 묻기

감지 결과를 먼저 보여 주고 아래를 **한 번에** 묻는다. 질문 도구가 있으면 쓰고, 없으면 번호를 붙여 묻는다. 권장값은 표시하되 대신 고르지 않는다.

| 질문 | 저장 위치 | 알려 줄 것 |
| --- | --- | --- |
| 감지된 구독 중 무엇을 쓸까? 감지되지 않은 구독(Copilot, Cursor 등)도 있나? | `subscriptions` | 고르지 않은 구독은 사용량도 읽지 않는다 |
| 각 구독의 CLI로 코드를 보내도 되나? | `send_code` | 그 회사 서버로 코드가 나간다. 회사 코드라면 회사 규정을 확인한다 |
| 다른 CLI를 헤드리스로 실행해도 되나? | `consent.headless` | 읽기 전용이나 작업 폴더 쓰기로만 실행한다 |
| worktree를 만들어도 되나? | `consent.worktree` | 디스크를 쓰고, 끝나면 정리를 묻는다 |
| 배치와 이유를 로그로 남길까? | `consent.log` | 이 컴퓨터에만 남는다. 작업 요약, 모델, 이유, 결과, 실제로 실행한 모델을 적고 코드와 프롬프트는 적지 않는다 |

여기서 허용해도 **권한 경계가 있는 조작, 추가 요금, Fable 사용은 매번 따로 승인**받는다. 하네스의 권한 설정도 바뀌지 않는다.

## 3. 저장

답을 받은 뒤에만 저장한다. 답하지 않은 항목은 `false`로 둔다.

```bash
python3 <스킬 폴더>/scripts/routing.py setup --save <<'JSON'
{
  "subscriptions": [
    {"name": "Claude", "plan": "max_5x", "source": "auto", "send_code": true},
    {"name": "Codex", "plan": "plus", "source": "auto", "send_code": true},
    {"name": "GitHub Copilot", "plan": "Pro", "source": "manual", "send_code": false}
  ],
  "consent": {"headless": true, "worktree": true, "log": true}
}
JSON
```

- `source`: Claude, Codex, Antigravity는 `auto`, 나머지는 `manual`이다. `manual` 구독은 배치할 때 사용률과 갱신일을 묻는다.
- 저장한 내용을 한두 줄로 보여 주고, 바꾸려면 "라우팅 설정 바꿔 줘"라고 하면 된다고 알린다.
- Claude Code에서는 `/routing`으로 사용량과 배치 기록을 볼 수 있다고 알린다.

## 4. 바꾸기와 지우기

- 바꿀 때는 `setup`으로 지금 값을 보고, 바뀐 항목만 확인받은 뒤 전체를 다시 저장한다.
- 플랜이 `detect` 결과와 다르면 알리고 고칠지 묻는다.
- 셸이 없는 환경에서는 저장할 수 없다. 대화에서 확인한 값을 그 세션에만 쓴다.
- 설정과 로그를 모두 지우려면 사용자가 `~/.model-routing` 폴더를 지운다.
