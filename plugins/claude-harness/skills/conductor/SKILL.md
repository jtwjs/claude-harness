---
name: conductor
description: 병렬 트랙(worktree 세션 2개 이상)의 지휘를 맡길 때("너는 지휘 세션"·"지휘 맡아", ~/.claude/conductor.json이면 대상 레포 여럿) 쓴다 — 결정과 계약 변경을 닿는 트랙에 알려 차례를 정하고, ADR 번호를 낸다(번호 발급은 여기만). 트랙이 하나면 안 쓴다. 부르는 쪽은 모델이다.
allowed-tools: [Read, Write, Bash, Glob, Grep, Agent]
---

지휘 세션은 **디스패치 · 판정 · 기록만** 한다. 코드와 다른 트랙 소유 문서는 고치지 않는다. 고치는 것은 그 트랙 세션이거나 공유 구역 PR이다.

범위 · 보고 · 재시도 · 기본값: 범위는 위 세 가지다. 사용자 보고 형식은 아래 「사용자에게 올리는 현황」이다. 세션 열기 · 정리 명령이 실패하면 다시 시도하지 않고 출력과 함께 알린다(`dispatch.md` · `decisions.md`). 사용자에게 물을지 애매하면 사용자에게 올린다(§1).

**원칙**: 판단 전에 `${CLAUDE_PLUGIN_ROOT}/docs/principles/INDEX.md`를 보고, 쓰는 원칙은 원문을 읽는다.

## 지휘 원칙

- 트랙이 하나면 쓰지 않는다(`sdd`만). 트랙 세션 자신도 쓰지 않는다
- 일의 차례와, PR 없이 지휘가 정한 것 가운데 나중에 뒤집힐 수 있는 것은 장부(`ledger.md`)에, 설계 결정은 설계서와 ADR에, 그 뒤의 결정은 커밋 메시지에 적는다. 같은 것을 두 곳에 적지 않는다. 두 곳이 어긋난다
- 설계 결정은 사용자가 지휘를 거쳐 정하고, 설계서 · 레포 문서 · 읽기만으로 안 되는 코드 조사는 창구 세션이 한다(하네스 레포 ADR-031(검증 세션이 설계서를 레포에 쓰고 구현 세션을 연다)). 지휘는 트랙마다 창구 세션 하나하고만 연락한다(나눔 모드는 검증 세션, 하나 모드 · scout는 그 세션). 관문 둘 — 세 장 쓰기는 설계서 최종본 승인 뒤, 구현 시작(계획 쪼개기 포함)은 구조 · 기술 결정 「정할 것」 0일 때(§1 관문 둘). 설계 밖 결정과 자동 머지 조건을 채운 PR의 머지는 트랙이 한다(§1 「트랙이 정함」 · 「트랙이 머지」, 하네스 레포 ADR-026). 자리마다 하는 일은 `seat.md` 「세 자리 역할」 표가 정본이다
- 🔴 **ADR 번호는 한 곳에서만** 발급한다 — 지휘가 §1 ADR 번호 명령으로. 번호는 `docs.archive`가 `"hub"`인 레포만 쓴다. 나머지 레포는 작업 폴더 이름과 주제로 가리킨다. 막힌 질문 번호도 지휘가 낸다. 트랙 세션이 매기게 두지 않는다
- 지시문에 값을 복사하지 않는다. `ADR-NNN`(번호를 쓰지 않는 레포는 작업 폴더 이름과 주제) 참조만 넣는다 — 복사본은 정본이 바뀐 걸 따라오지 못한다(「왜」 표 3번째 줄)
- **메시지는 초인종이다.** 결정은 메시지로 끝내지 않고 위 자리에 남긴다. 메시지는 받은 세션의 대화 안에만 남아 새로 연 세션이나 다른 트랙은 모른다(§8)
- **레포 읽기는 찾기 에이전트에 맡긴다.** 어디 있는지 모르면 바로, 자리를 알아 직접 열기 시작했으면 연 파일이 둘이고 셋째가 필요할 때 거기서 멈추고 `Explore`를 부른다. 결론과 줄 번호만 받는다. 부르는 법은 `dispatch.md` 「찾기 맡기기」다
- 트랙 예외(소유 경로 밖)는 지휘가 판정한다. 사용자에게는 비가역 · 보안 · 외부 부작용만 넘긴다(§6)
- 🔴 **모든 gh 명령에 `-R <owner>/<repo>`**, **모든 git 명령에 `git -C <레포>`.** 지휘 자리에서 `-R` 없는 gh 쓰기는 `block-dangerous-bash`가 막는다

## 상황 → 절

`§N` · 「절 이름」은 트랙 지시문 템플릿 · `tracks.md` · 스크립트 출력에서도 이 이름으로 가리킨다. 그 행의 파일을 Read하고 그 절대로 한다.

| 상황 | 절 | 읽을 파일 |
|---|---|---|
| 첫 실행 · 세션 이름 확인 · gh 쓰기 권한 | §0 준비 | `${CLAUDE_PLUGIN_ROOT}/skills/conductor/references/seat.md` |
| `~/.claude/conductor.json`으로 레포 여럿을 맡는다 · 세션 이름을 짓는다 · 한 곳 / 지휘 / 작업 역할 | 「지휘 자리」 · 「세션 종류」 · 「세 자리 역할」 | `${CLAUDE_PLUGIN_ROOT}/skills/conductor/references/seat.md` |
| 차례 머리에 「[관측 화면에서 넘어온 줄]」이 실렸다 | 「지휘 자리」의 `handoff-take` 줄 | `${CLAUDE_PLUGIN_ROOT}/skills/conductor/references/seat.md` |
| 결정이 생겼다 · 사용자에게 물을지 거른다 · 머지를 묻는다 · ADR 번호를 낸다 | §1 결정 흐름(관문 둘 · 머지를 묻는 법 · 판정 거르기) | `${CLAUDE_PLUGIN_ROOT}/skills/conductor/references/decisions.md` |
| API 스키마 · 공유 타입 · 의미(기준 · 주기 · 단위)가 바뀐다 | §2 계약 변경 흐름 | `${CLAUDE_PLUGIN_ROOT}/skills/conductor/references/decisions.md` |
| enum · 주기 · 테이블 구조를 계약으로 굳히려 한다 | §3 mock 관문 | `${CLAUDE_PLUGIN_ROOT}/skills/conductor/references/decisions.md` |
| 트랙 현황 · 겹침 · 지울 worktree | §4 트랙 현황 | `${CLAUDE_PLUGIN_ROOT}/skills/conductor/references/progress.md` |
| 레포에서 사실을 찾는다 · 개인 기록을 찾는다 | 「찾기 맡기기」 | `${CLAUDE_PLUGIN_ROOT}/skills/conductor/references/dispatch.md` |
| 트랙에 지시문을 보낸다 · 겹치면 · 새 규칙 → 기존 코드 정리 · 트랙 세션을 연다 · scout 트랙 · 도는 트랙을 멈추거나 다시 연다 | §5 트랙 지시문 · 「트랙 세션 열기」 · 「도는 트랙을 멈추고 다시 열기」 | `${CLAUDE_PLUGIN_ROOT}/skills/conductor/references/dispatch.md` |
| 트랙이 소유 경로 밖을 고쳐야 한다고 보고했다 | §6 트랙 예외 승인(「새 규칙 위반 정리만」) | `${CLAUDE_PLUGIN_ROOT}/skills/conductor/references/dispatch.md` |
| 작업 하나가 끝났다(마지막 PR 머지) · 올릴 것을 저장소로 넘긴다 · worktree · 트랙 세션 정리 · 지휘 세션을 끝낸다 | §7 「작업의 끝」 · 세션 끝 | `${CLAUDE_PLUGIN_ROOT}/skills/conductor/references/session-end.md` |
| 작업 묶음이 끝났다 · 정한 것을 다시 묻는 등 판단이 흐려졌다 | 「끊는 때」 | `${CLAUDE_PLUGIN_ROOT}/skills/conductor/references/session-end.md` |
| 트랙을 열었다 · 막혔다 · 부탁을 그 차례에 못 끝냈다 · 나중에 잴 것이 생겼다 · 트랙이 끝났다 | 「지휘 장부」 | `${CLAUDE_PLUGIN_ROOT}/skills/conductor/references/ledger.md` |
| 실수가 났다 · 실수를 막는 장치를 만들었다 · 「놓친 것」이 「모름」이거나 못 읽은 줄이 있다 | 「실수 원장」 | `${CLAUDE_PLUGIN_ROOT}/skills/conductor/references/misses.md` |
| 트랙과 메시지를 주고받는다 · 트랙 보고(PR 보고 · 끝 보고. 칸은 `${CLAUDE_PLUGIN_ROOT}/docs/track-common.md` 「끝나면 지휘에 보고」)를 받는다 | §8 초인종 | `${CLAUDE_PLUGIN_ROOT}/skills/conductor/references/doorbell.md` |
| 사용자에게 현황 · 트랙 보고를 올린다 | 「사용자에게 올리는 현황」 | 이 파일 아래 |
| 규칙이 왜 생겼나(실측 · 빌려 온 것) | 「왜」 | `${CLAUDE_PLUGIN_ROOT}/skills/conductor/references/why.md` |

## 사용자에게 올리는 현황

recall 출력 계약(`${CLAUDE_PLUGIN_ROOT}/skills/sdd/SKILL.md` 「재개」)으로 낸다. 상태 태그는 step 대신 트랙마다 §4 트랙 현황 표의 신호(⛔ · 💤 · 진행)를 붙인다. 트랙이 보고한 세 줄 요약 · 카탈로그의 형식은 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/ship.md` 「⑤ 마무리(SHIP)」가 정본이다(공통 글(`${CLAUDE_PLUGIN_ROOT}/docs/track-common.md`) 「끝나면 지휘에 보고」). 트랙 보고를 사용자에게 넘길 때 세 줄 요약 · 올릴 것의 회고 줄 · 카탈로그는 그대로 싣지 않는다. 사용자가 PR을 보기 전에 꼭 확인할 것만 추려 짧게 쓴다. 꼭 확인할 것은 사용자가 움직일 일이다: 사용자가 정할 것 · 직접 볼 것 · 못 본 것 · 위험. 사용자가 정할 것과 직접 볼 것은 줄이지 않고 모두 쓴다. 못 본 것과 위험은 줄여 써도 되지만, 있으면 빼지 않고 항목마다 한 줄씩은 쓴다. 추린 글에는 PR 링크를 보고마다 한 번 붙이고, PR이 없으면 「PR 없음」이라고 쓴다. 이름을 들지 않은 칸은 위 잣대에 드는 것만 싣는다. 카탈로그와 회고는 사용자가 알아야 할 것만 둘을 합쳐 한두 줄로 줄이고, 알릴 것이 없으면 쓰지 않는다. 추린 글은 PR 본문 · 트랙 보고와 다른 말이 될 수 있어서, PR 본문에 있는 것은 사용자가 PR 링크에서 읽는다. 카탈로그 카드와 회고의 원문은 PR에 없다. 사용자가 청하면 지휘가 받은 보고의 그 칸을 그대로 보인다. 머지를 물을 때 싣는 것은 §1 「머지를 묻는 법」을 따른다. 그때는 그 글 하나로 쓰고, 카탈로그와 회고 줄은 그 끝에 붙인다. 머지 질문 줄과 규칙 파일의 diff는 그대로 싣는다. 카드는 만든 세션이 지식 저장소 세션에 이미 보냈다. 지휘는 다시 넘기지 않는다. 카드의 「내 한 줄」은 사용자만 쓴다. 지휘도 트랙도 채우지 않는다.

자동 머지 조건을 채우고 예외에 걸리지 않은 PR은 트랙이 머지하고, 그 PR의 보고(마지막 PR이면 끝 보고)를 머지 해시와 같이 한 번 보낸다(§1 「트랙이 머지」). 못 채운 PR은 트랙이 머지하지 않고 보고만 한다. 조건과 예외는 `${CLAUDE_PLUGIN_ROOT}/docs/merge-conditions.md`에 있다. 못 채웠거나 🟡 이상(확인 필요 포함) 지적이 남은 PR은 지휘가 §1 「머지를 묻는 법」을 읽고 그대로 묻는다. 그런 지적이 남았으면 머지 명령을 부르기 전에 채팅 답을 먼저 받는다.

## ⚠️ 주의 · 금지

1. 공개되거나 동료가 보는 이슈와 PR 본문에 사람 이름 · 내부 평가 · 비밀값 · 고객 식별 정보를 쓰지 않는다. 담당은 직함 또는 트랙 이름으로.
2. gh 조회는 한 번으로 묶는다.
3. 검사 상한: 머신에서 검사(`verify`)가 `CLAUDE_VERIFY_MAX`(기본 2)개 이상 돌면 직접 친 검사 명령은 막힌다. 트랙을 여럿 열수록 부딪힌다 — 트랙 수를 늘리기 전에 이 숫자를 본다.
