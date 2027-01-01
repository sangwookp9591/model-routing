# Privacy Policy

Last updated: 2027-01-01

`model-routing` is a Claude Code plugin and agent skill that contains Markdown instructions, local scripts (`scripts/`), and a Claude Code panel (`hooks/`). It has no MCP servers or backend service.

`scripts/usage.py` runs the usage commands of the CLIs you already have installed (`claude`, `codex`, `agy`) and prints plan, usage percentage, and reset time. Those CLIs contact their own providers with your existing login. The script makes no network calls itself, does not read credential files, and does not print account IDs or email addresses.

`scripts/routing.py` writes only to `~/.model-routing` on your computer, readable by your user account only, and only after you approve the setup: `config.json` (subscriptions and permissions), `usage.json` (last usage reading), and, if you allow logging, `log.jsonl` (task summary, project folder name, session ID, models, reasons, results). In Claude Code the panel also records which model and effort each subagent or agent CLI was started with. It does not record the command, prompt, or code. Delete the folder to remove everything.

## Data the plugin handles

- **Collection:** The author does not collect personal data or any other data.
- **Storage:** Data is stored only on your computer, in `~/.model-routing`, as described above. There is no server or database.
- **Transmission:** The plugin does not send data to the author or to any third-party service.
- **Retention:** No data is received from Claude, so none is retained.

When you use the skill, its instructions are read by your coding agent (for example Claude Code or Codex) like any other text in your session. How that agent and its model provider handle your session data is governed by their own privacy policies.

## Installation tools

Installing the plugin through a third-party tool, such as `npx skills`, or through GitHub is subject to that tool's or service's own privacy policy. The plugin itself adds no data collection to those tools.

## Children

The plugin is a developer tool and is not directed at children under 18.

## Changes and contact

Changes to this policy are recorded in this repository's commit history. For questions, open an issue at https://github.com/sangwookp9591/model-routing/issues.

---

## 개인정보 처리방침 (요약)

`model-routing`은 마크다운 지침, 로컬 스크립트(`scripts/`), Claude Code 패널(`hooks/`)을 담은 플러그인이자 스킬이다. MCP 서버와 외부 서버가 없다. `usage.py`는 이미 설치된 CLI(`claude`, `codex`, `agy`)의 사용량 조회 명령을 실행해 플랜, 사용률, 갱신 시각만 출력한다. 조회할 때 각 CLI는 기존 로그인으로 자기 회사 서버에 접속한다. 직접 네트워크에 접속하거나 인증 파일을 읽지 않고, 계정 ID와 이메일을 출력하지 않는다. `routing.py`는 처음 설정을 승인한 뒤에만 이 컴퓨터의 `~/.model-routing`에 설정과 사용량을 저장하고, 로그를 허용하면 작업 요약, 프로젝트 폴더 이름, 세션 ID, 모델, 이유, 결과를 남긴다. 패널은 실제로 실행한 모델과 effort만 기록하고 명령, 프롬프트, 코드는 기록하지 않는다. 폴더를 지우면 모두 지워진다. 제작자는 어떤 데이터도 수집하거나 받지 않는다. 스킬을 읽는 에이전트(Claude Code, Codex 등)와 설치 도구(`npx skills`, GitHub)의 데이터 처리는 각 서비스의 처리방침을 따른다. 문의는 GitHub 이슈로 받는다.
