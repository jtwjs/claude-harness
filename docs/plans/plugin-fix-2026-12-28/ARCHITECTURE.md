# ARCHITECTURE: 트랙 여닫기와 점검의 작은 고침 열하나
<!-- 설계서 지문: 맨 앞 글=3ab3cd1b · 기준선=716e429b · 추정 모음=ffc6c1b4 · 스펙 카드=b90244df · 전체 구조=d1ff777a · 가설=05f66d7c · 간단히=e06dec5f · 한 줄 요약=9d9ded25 · 문제=c69ab03e · 맥락=a4a7bc5d · 고른 안과 버린 안=b5f16808 · 트레이드오프=73b2141d · 우리 칸=756d82dc · 자세히=6025240d · 목표와 비목표=e283037a · 대안 비교=bef6df7d · 상황별 동작=22e0e643 · 테스트 계획=ac407e78 · 열린 질문과 누가 정하나=4c4c18a1 · 아주 자세히=d9d5794a · 상세 설계=126bb509 · 공통 관심사=92c4ca08 · 배포와 롤백=02096709 -->

기존 구조 그대로다. 바뀌는 층: 없음. (← 맥락)

## 불변 규칙

- R-1: 이름을 가르고 세는 규칙은 `track_ledger.py` 한 곳에 둔다. 여는 도구와 `state`가 같은 함수를 부른다 (← 10. 상세 설계)
- R-2: 지휘 자리가 없으면 여는 명령의 출력은 지금과 글자까지 같다 (← 우리 칸)
- R-3: 이미 이름이 겹친 장부를 읽는 규칙은 바꾸지 않는다 (← 맥락)
- R-4: 실제 장부의 글과 트랙 이름을 레포에 옮기지 않는다 (← 우리 칸)

## 코드 지도

| 파일 | 하는 일 | 출처 |
|---|---|---|
| `plugins/claude-harness/skills/conductor/scripts/track_ledger.py` | 끝난 이름 · 상한 · 트랙 없는 막힘 · 회고 꼴 · 먼저 연 스레드 | 4 · 8 |
| `plugins/claude-harness/scripts/session_open.py` | 여는 명령에서 막는다. 종료 4 | 4 · 8 |
| `plugins/claude-harness/skills/conductor/scripts/usage_tally.py` | 임시 파일 치우기 · 못 읽은 줄의 시각 | 4 · 8 |
| `plugins/claude-harness/skills/conductor/references/{ledger,dispatch}.md` | 새 동작 | 8 |
| `scripts/front-kits-check.py` · `.github/workflows/kits.yml` · `scripts/hook-scenes.py` | 웹 틀 견주기를 떼어 두 곳이 부른다 | 6 |
| `plugins/claude-harness/skills/harness-doctor/scripts/doctor.py` | 운영 장부 거절 | 8 |
| `plugins/claude-harness/agents/ledger-reviewer.md` · `plugins/claude-harness/scripts/rule_index.py` | 「미정」과 안 닿는 폴더 | 4 · 8 |
| `dotfiles/herdr/seat/seat.py` · `dotfiles/tests/test_seat.py` | 늦은 답 | 4 |
| `dotfiles/claude/hooks/korean-reply.py` | 주석 | 6 |

## 상세 설계

- `track_ledger.py`에 `last_ended(rows, track)`, `running_tracks(rows)`, `open_gate(name)`을 둔다. `open_gate`는 막는 까닭과 알릴 것을 돌려주고, 여는 도구는 그것을 표준 오류로 낸다 (← 10. 상세 설계)
- `state --json`에 「트랙 상한」 칸을 더한다. 있던 칸은 바꾸지 않는다. 설정에 `maxTracks`가 없으면 칸의 items가 비고 글에는 줄이 없다 (← 테스트 계획)
- 사용량 세기의 읽은 자리 꼴이 바뀌어 `FORMAT`을 올린다. 옛 파일은 버리고 처음부터 읽는다 (← 4. 고른 안과 버린 안)
- 웹 틀 견주기 잡은 kit 하나하나의 잡과 나란히 돌고 `ci-gate`가 기다린다 (← 테스트 계획)
- 상태판은 늦은 답마다 글 · 시각 · 확인되면 할 일을 하나만 들고, 다음 바퀴의 판정 전에 푼다 (← 4. 고른 안과 버린 안)

## 공통 관심사

- 대화 기록에서는 넣은 글이 있는지만 본다. 글을 쓰거나 남기지 않는다 (← 11. 공통 관심사)

## 테스트 전략

상태판은 `test_seat.py`, 그 밖은 장면 모음과 직접 돌린 출력이다. (← 테스트 계획)

## 배포와 롤백

PR마다 되돌린다. 되돌리면 이미 적은 트랙 없는 막힘은 못 읽은 줄로 보인다. (← 12. 배포와 롤백)

## ADR 문턱을 못 넘은 결정

다섯 결정 모두 PR 하나로 되돌릴 수 있어 ADR을 쓰지 않는다. 주체는 설계서 「4. 고른 안과 버린 안」에 있다. (← 4. 고른 안과 버린 안)
