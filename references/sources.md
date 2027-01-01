# 출처

확인일: 2026-12-22. 따로 적지 않은 페이지는 모두 이날 브라우저로 열어 읽었다. 모델·가격·순위는 자주 바뀌므로 한 달이 지나면 다시 확인한다.

## 사용자 평가 [사용자]

- arena Agent: [전체](https://arena.ai/leaderboard/agent), [코딩](https://arena.ai/leaderboard/agent/code), [업무](https://arena.ai/leaderboard/agent/work), [대화](https://arena.ai/leaderboard/agent/chat), [이미지·문서](https://arena.ai/leaderboard/agent/multimodal), [정정 따르기](https://arena.ai/leaderboard/agent/steerability)
- arena 투표: [Text](https://arena.ai/leaderboard/text), [WebDev](https://arena.ai/leaderboard/code/webdev), [Vision](https://arena.ai/leaderboard/vision)
- Hacker News 토론: [Opus 5.6·Sonnet 5.6](https://news.ycombinator.com/item?id=50995718), [GPT-6.3 Astra](https://news.ycombinator.com/item?id=50857431), [Gemini 4 Neon](https://news.ycombinator.com/item?id=50552424), [Gemini 4 Carbon](https://news.ycombinator.com/item?id=50276792), [Gemini Helium](https://news.ycombinator.com/item?id=50953587), [GPT-6.2](https://news.ycombinator.com/item?id=50535230), [GPT-6.1 Terra](https://news.ycombinator.com/item?id=50248124), [Haiku 5.5](https://news.ycombinator.com/item?id=49996437), [Fable 5.2](https://news.ycombinator.com/item?id=50429068), [Opus 5.6의 수학 차단](https://news.ycombinator.com/item?id=50999499). 개별 댓글 링크는 `user-voice.md`에 있다. 검색은 `hn.algolia.com/api/v1/search_by_date`로 한다
- [Simon Willison: Claude 5.6 사용기](https://simonwillison.net/2026/Dec/21/claude-5-6/)

## 가격과 공식 문서 [제조사]

- 가격: [Claude](https://platform.claude.com/docs/en/about-claude/pricing), [OpenAI](https://developers.openai.com/api/docs/pricing.md), [Gemini](https://ai.google.dev/gemini-api/docs/pricing)
- [Opus 5.6·Sonnet 5.6 출시 글](https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6), [Claude effort](https://platform.claude.com/docs/en/build-with-claude/effort)
- [GPT-6.3 Astra 모델 문서](https://developers.openai.com/api/docs/models/gpt-6.3-astra.md), [시스템 카드](https://deploymentsafety.openai.com/gpt-6-3-astra), [Codex 한도와 크레딧](https://learn.chatgpt.com/docs/pricing)
- [Gemini thinking](https://ai.google.dev/gemini-api/docs/thinking), [Antigravity 모델](https://antigravity.google/docs/models), [Antigravity 플랜](https://antigravity.google/docs/plans)
- [GPT-6.1 Terra 시스템 카드 부록](https://deploymentsafety.openai.com/gpt-6-1-terra/addendum-to-gpt-6-astra-system-card-gpt-6.1-terra), [GPT-6.2 시스템 카드](https://deploymentsafety.openai.com/gpt-6-2-astra-sol) (2026-11-18 확인)
- [Opus 5.6 프롬프트 가이드](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-6), [Opus 5.6 활용 글](https://claude.dev/blog/getting-the-most-out-of-opus-5-6/) (2026-12-23 확인)
- [Haiku 5.5 프롬프트 가이드](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-haiku-5-5) (2026-10-28 확인)

## 독립 측정 [독립]

- Artificial Analysis: [리더보드](https://artificialanalysis.ai/leaderboards/models), [코딩 에이전트](https://artificialanalysis.ai/agents/coding-agents), [AA-Omniscience](https://artificialanalysis.ai/evaluations/omniscience). effort별 값은 모델 페이지에 있다. 예: [Opus 5.6](https://artificialanalysis.ai/models/claude-opus-5-6), [GPT-6.3 Astra](https://artificialanalysis.ai/models/gpt-6-3-astra), [Gemini 4 Neon](https://artificialanalysis.ai/models/gemini-4-neon)
- [Terminal-Bench 4.1 (Snorkel)](https://snorkel.ai/leaderboard/terminal-bench/), [Agents' Last Exam v1.1](https://snorkel.ai/leaderboard/agents-last-exam/), [Terminal-Bench 4.0 (Vals.ai, 보관됨)](https://www.vals.ai/benchmarks/terminal-bench-4)

## 하네스·과금 (2026-10-29 확인)

- [Claude Code 비용](https://code.claude.com/docs/en/costs), [권한 모드](https://code.claude.com/docs/en/permission-modes), [서브에이전트](https://code.claude.com/docs/en/sub-agents)
- [Codex 하위 에이전트](https://developers.openai.com/codex/subagents), [Codex 승인과 보안](https://developers.openai.com/codex/agent-approvals-security)
- [OpenCode 에이전트](https://opencode.ai/docs/agents), [OpenCode Go](https://opencode.ai/docs/go/), [Copilot 모델](https://docs.github.com/en/copilot/reference/ai-models/supported-models), [Copilot 과금](https://docs.github.com/en/copilot/concepts/billing-and-usage/individuals/billing), [Cursor 하위 에이전트](https://cursor.com/docs/context/subagents), [Factory 모델](https://docs.factory.com/docs/models), [Amp 모델](https://ampcode.com/models)

## 실행 환경·사용량 (2027-01-01 확인)

- 직접 실행 [관찰]: Claude Code 2.1.358, Codex CLI 0.180.0, `agy`의 `--help`, 가장 싼 모델로 한 헤드리스 실행, 사용량 조회
- [Claude Code 상태 표시줄의 rate_limits](https://code.claude.com/docs/en/statusline), [Codex app-server의 rateLimits](https://github.com/openai/codex/blob/main/codex-rs/app-server-protocol/src/protocol/v2/account.rs): Context7로 확인

## 확인하지 못한 것

- **Reddit:** 사람 확인 화면에 막혀 읽지 못했다. 개발자가 아닌 사용자의 후기는 arena의 세션과 투표로만 반영했다.
- **Opus 5.6·Sonnet 5.6의 사용자 순위:** 출시 다음 날이라 arena에 없다. 후기도 적다.
- **arena 16위 아래:** 상위 15위와 비용 경계선에 있는 모델만 확인했다. arena Document는 최신 모델이 상위에 없어 쓰지 않았다.
- **DeepSWE:** 2026-09-22 이후 갱신이 없어 현재 세대 비교에 쓰지 않았다.
- **구독 한도의 모델별 소진 비율:** Claude와 Antigravity는 공개하지 않는다.
