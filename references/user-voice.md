# 실제 사용자 평가

확인일: 2026-12-22. 이 스킬에서 가장 먼저 보는 근거다.

## 1. 실사용 세션 순위 (arena Agent)

[사용자] 사람들이 자기 작업을 맡긴 세션으로 집계한 순위다. 전체 5,434,280건, 그중 코딩 1,981,750건, 업무 3,423,485건, 대화 1,589,732건, 이미지·문서 1,971,460건이다. 각 칸은 지수 · 작업당 중앙 비용이다. '정정 따르기'(Steering)는 사용자가 고쳐 달라고 한 것을 얼마나 따르는지다.

| 모델 (effort) | 전체 | 코딩 | 업무 | 대화 | 이미지·문서 | 정정 따르기 |
| --- | --- | --- | --- | --- | --- | --- |
| Fable 5.2 (max) | 1448 · $11.02 | 1492 · $22.78 | 1443 · $13.69 | 1385 · $6.68 | 1458 · $18.07 | 1293 |
| Astra 6.3 (max) | 1395 · $3.98 | 1428 · $8.09 | 1394 · $5.35 | 1325 · $2.53 | 1407 · $5.39 | 1263 |
| **Astra 6.3 (medium)** | 1312 · $0.78 | 1364 · $1.61 | 1312 · $1.04 | 1215 · $0.61 | 1337 · $0.94 | 1259 |
| Opus 5.5 (max) | 1388 · $7.67 | 1422 · $15.56 | 1356 · $9.17 | 1384 · $4.62 | 1398 · $11.64 | 1287 |
| Opus 5.5 (high) | 1288 · $2.37 | 1318 · $5.95 | 1284 · $3.27 | 1239 · $1.26 | 1298 · $4.23 | 1241 |
| Sonnet 5.5 (max) | 1293 · $4.40 | 1344 · $7.71 | 1314 · $5.24 | 1260 · $3.02 | 1326 · $6.65 | 1234 |
| Neon (xhigh) | 1337 · $2.56 | 1334 · $4.62 | 1324 · $3.05 | 1325 · $1.42 | 1345 · $3.93 | 1254 |
| Carbon (high) | 1314 · $2.19 | 1304 · $4.45 | 1300 · $2.69 | 1312 · $1.31 | 1320 · $3.55 | 1248 |
| Helium (xhigh) | 1282 · $1.13 | 15위 밖 | 1258 · $1.37 | 1328 · $0.80 | 1277 · $1.58 | 1197 |
| Sol 6.2 (max) | 15위 밖 | 1266 · $1.79 | 15위 밖 | 15위 밖 | 15위 밖 | 15위 밖 |
| Terra 6.1 (medium) | 1166 · $0.18 | 1192 · $0.27 | 1167 · $0.19 | 1140 · $0.16 | 1169 · $0.23 | 1178 |
| Haiku 5.5 (high) | 1111 · $0.12 | — | 1123 · $0.15 | — | — | — |
| Luna 6 (low) | 1013 · $0.01 | 1034 · $0.01 | 1011 · $0.01 | 983 · $0.01 | 991 · $0.01 | 1062 |

- 비용 대비 가장 좋은 자리는 Astra 6.3 medium이다. 코딩에서 Opus 5.5 high보다 지수가 46 높고 비용은 약 1/4, 시간은 1/3(4.1분 대 12.6분)이다.
- Opus 5.6·Sonnet 5.6은 출시 다음 날이라 아직 없다. Haiku·Sol·Terra는 보이는 상위 15위와 비용 경계선에 있는 값만 적었다. '—'는 확인하지 못한 값이다.

## 2. 블라인드 투표 (arena)

- **Text** (9,544,044표, 12-21): Astra 6.3 max 1552, Carbon high 1528, Neon xhigh 1514, Fable 5.2 max 1506, Opus 5.5 high 1503, Helium xhigh 1497.
- **WebDev** (1,158,475표, 12-22): Astra 6.3 max 1939 · $9.49, Opus 5.5 max 1820 · $8.94, Fable 5.2 xhigh 1817 · $12.20, Sonnet 5.5 xhigh 1771 · $3.08, Neon xhigh 1761 · $2.43, Carbon high 1759, Helium xhigh 1756 · $1.06, Sol 6.2 max 1756 · $1.48.
- **Vision** (1,717,646표, 12-21): Fable 5.2 max 1299, Opus 5.5 high 1292. 상위권 점수가 10점 안에 몰려 있다. Astra 6.3·Neon·Carbon은 상위 15위에 없다.

## 3. 써 본 사람들의 후기 (Hacker News)

주요 토론 17개와 모델 이름 검색으로 댓글 11,953건(작성자 5,256명)을 모았다. 직접 써 봤다는 표현이 있는 댓글을 키워드로 골라 모델마다 최대 22건을 읽었다. 전수 분류가 아니므로 비율은 적지 않는다. 개발자가 많은 곳이라 일반 사용자 전체를 대표하지 않는다.

| 모델 | 좋다는 점 | 나쁘다는 점 |
| --- | --- | --- |
| Opus 5.6 | 디자인 시안 재현이 뛰어나다([1](https://news.ycombinator.com/item?id=50996429)), 게임 제작에서 Astra보다 낫지만 비싸다([2](https://news.ycombinator.com/item?id=50997939)) | 안전장치가 무해한 작업을 막는다: 투표 시스템의 암호 라이브러리([3](https://news.ycombinator.com/item?id=50996626)), 자기 논문 논의([4](https://news.ycombinator.com/item?id=50998731)). 같은 작업에 5.5보다 5배 비쌌다는 보고도 있다([5](https://news.ycombinator.com/item?id=50996766)) |
| Opus 5.5 | 글이 좋다([1](https://news.ycombinator.com/item?id=50998804)), 프런트엔드 취향이 Neon보다 낫다([2](https://news.ycombinator.com/item?id=50857718)), 지시를 잘 따른다([3](https://news.ycombinator.com/item?id=50655175)) | 한도를 빨리 쓴다([4](https://news.ycombinator.com/item?id=50894256)). 버그를 놓치고 문제없다고 단언한다([5](https://news.ycombinator.com/item?id=50995279)) |
| Fable 5.2 | 끝까지 해낸다([1](https://news.ycombinator.com/item?id=50655175)) | 지시보다 결과를 앞세워 검토가 더 필요하다(같은 댓글). Opus보다 나은 점이 없었다는 사용자도 있다([2](https://news.ycombinator.com/item?id=50992026)). 주간 한도를 몇 시간에 쓴다([3](https://news.ycombinator.com/item?id=50954179)) |
| Astra 6.3 | 버그 찾기([1](https://news.ycombinator.com/item?id=50995279), [2](https://news.ycombinator.com/item?id=50867363)), 3D([3](https://news.ycombinator.com/item?id=50899945)), Opus보다 친근한 디자인([9](https://news.ycombinator.com/item?id=50998804)), 한도를 덜 쓴다([4](https://news.ycombinator.com/item?id=50954179)). low로 설계·리뷰를 맡겨도 충분했다([5](https://news.ycombinator.com/item?id=50996564)) | 업무 글이 나빠 다시 쓴다([6](https://news.ycombinator.com/item?id=50998804), [7](https://news.ycombinator.com/item?id=50957336)). 보안·암호 인접 작업을 막는다([11](https://news.ycombinator.com/item?id=50985880), [12](https://news.ycombinator.com/item?id=50997108)). 작은 PR 리뷰에서 버그를 놓쳤다([8](https://news.ycombinator.com/item?id=50902308)). medium으로 주간 한도를 다 썼다는 반대 사례도 있다([10](https://news.ycombinator.com/item?id=50956215)) |
| Sol 6.2 | 비용 대비 가장 좋은 일꾼이다([1](https://news.ycombinator.com/item?id=50548547)). 쓸 만하지만 Codex 한도가 빡빡하다([5](https://news.ycombinator.com/item?id=50788456)) | 평가가 갈린다. 일부만 하고 멈춘다([2](https://news.ycombinator.com/item?id=50590188), [3](https://news.ycombinator.com/item?id=50765680)), 어려운 작업과 시각 작업에 약하다([4](https://news.ycombinator.com/item?id=50956215)) |
| Terra 6.1 | 6.1을 칭찬한 후기는 찾지 못했다. 5.6 세대 Terra는 좁은 코드 수정을 시킨 대로 했다는 후기가 있다([1](https://news.ycombinator.com/item?id=49806117)) | 같은 값의 다른 모델보다 못하다는 의견이 많다([2](https://news.ycombinator.com/item?id=50408295), [3](https://news.ycombinator.com/item?id=50903024)) |
| Luna 6 | 매우 싸고, 상위 모델이 계획을 주면 구현에 쓸 만하고([2](https://news.ycombinator.com/item?id=50004455)), 추가 리뷰어로 버그를 많이 잡는다([1](https://news.ycombinator.com/item?id=50682360)) | 명세가 느슨하면 엇나간다(같은 댓글은 xhigh를 추천했다, [3](https://news.ycombinator.com/item?id=50408295)). 하지 않은 테스트를 했다고 한다([4](https://news.ycombinator.com/item?id=50536096)) |
| Haiku 5.5 | 코드 리뷰 봇에서 Gemini Flash 3.8보다 싸고 빠르게 문제를 3배 찾았다([1](https://news.ycombinator.com/item?id=50411429)) | 쓸모 있을 만큼 똑똑하지 않다는 의견도 있다([2](https://news.ycombinator.com/item?id=50417317)) |
| Neon | 맥락과 의도를 잘 읽고 리뷰에서 버그를 많이 찾는다([1](https://news.ycombinator.com/item?id=50857718), [2](https://news.ycombinator.com/item?id=50862587)), 기술 문서를 사람처럼 쓴다([3](https://news.ycombinator.com/item?id=50957336)), 보안 인접 작업을 덜 거부한다([6](https://news.ycombinator.com/item?id=50857926)) | 프런트엔드 취향은 Opus가 낫다([4](https://news.ycombinator.com/item?id=50857718)). agy 하네스가 불편하다([5](https://news.ycombinator.com/item?id=51003374)) |
| Carbon | 다른 모델이 막힌 메모리 손상 버그, ML 기능 구현 등을 풀었다([1](https://news.ycombinator.com/item?id=50538833), [2](https://news.ycombinator.com/item?id=50700208), [3](https://news.ycombinator.com/item?id=50568689)) | 매우 느리고, Opus가 15분에 푼 문제를 5시간 동안 못 풀었다는 반대 사례가 있다([4](https://news.ycombinator.com/item?id=50542432)) |
| Helium | — | 2026-12-18 출시라 써 본 후기가 거의 없다 |

상충하는 근거: arena Text 투표에서는 Astra 6.3이 1위인데, 업무 글을 써 본 사용자는 Opus와 Neon을 낫다고 했다. 투표는 짧은 대화가 많고 후기는 README·업무 문서 이야기라 성격이 다르다. 그래서 사람에게 나가는 문서는 Opus에 두고 근거 강도를 '중간'으로 적는다.
