---
name: conductor
description: 병렬 트랙(worktree 세션 2개 이상)의 지휘를 맡길 때("너는 지휘 세션"·"지휘 맡아", ~/.claude/conductor.json이면 대상 레포 여럿) 쓴다 — 결정·계약 변경 이슈를 후속 이슈로 쪼개 의존을 걸고, 다 닫히면 ADR로 옮긴다(번호 발급은 여기만). 트랙이 하나면 안 쓴다. 부르는 쪽은 모델이다.
allowed-tools: [Read, Write, Bash, Glob, Grep, Agent]
---

지휘 세션은 **디스패치 · 판정 · 기록만** 한다. 코드와 다른 트랙 소유 문서는 고치지 않는다. 고치는 것은 그 트랙 세션이거나 공유 구역 PR이다.

범위 · 보고 · 재시도 · 기본값: 범위는 위 세 가지다. 사용자 보고 형식은 아래 「사용자에게 올리는 현황」이다. 세션 열기 · 정리 명령이 실패하면 다시 시도하지 않고 출력과 함께 알린다(`dispatch.md` · `decisions.md`). 사용자에게 물을지 애매하면 사용자에게 올린다(§1).

**원칙**: 판단 전에 `${CLAUDE_PLUGIN_ROOT}/docs/principles/INDEX.md`를 보고, 쓰는 원칙은 원문을 읽는다.

## 지휘 원칙

- 트랙이 하나면 쓰지 않는다(`sdd`만). 트랙 세션 자신도 쓰지 않는다 — 열린 이슈를 읽기만 한다
- 조율 채널은 **GitHub 이슈**다. 보드 없이 라벨 + 네이티브 의존(§4)만 쓴다. 레포 파일 원장은 worktree가 기준 브랜치를 다시 받기 전까지 옛 상태를 읽어 지연을 그대로 물려받는다
- 설계 결정은 사용자가 지휘를 거쳐 정하고, 설계서 · 레포 문서 · 읽기만으로 안 되는 코드 조사는 창구 세션이 한다(하네스 레포 ADR-031(검증 세션이 설계서를 레포에 쓰고 구현 세션을 연다)). 지휘는 트랙마다 창구 세션 하나하고만 연락한다(나눔 모드는 검증 세션, 하나 모드 · scout는 그 세션). 관문 둘 — 세 장 쓰기는 설계서 최종본 승인 뒤, 구현 시작(계획 쪼개기 포함)은 구조 · 기술 결정 「정할 것」 0일 때(§1 관문 둘). 설계 밖 결정과 자동 머지 조건을 채운 PR의 머지는 트랙이 한다(§1 「트랙이 정함」 · 「트랙이 머지」, 하네스 레포 ADR-026). 자리마다 하는 일은 `seat.md` 「세 자리 역할」 표가 정본이다
- 🔴 **ADR 번호는 한 곳에서만** 발급한다 — 지휘가 §1 4번 명령으로. 번호는 `docs.archive`가 `"hub"`인 레포만 쓴다. 나머지 레포는 작업 폴더 이름과 주제로 가리킨다. 막힌 질문 번호도 지휘가 낸다. 트랙 세션이 매기게 두지 않는다
- 지시문에 값을 복사하지 않는다. 이슈 번호와 `ADR-NNN`(번호를 쓰지 않는 레포는 작업 폴더 이름과 주제) 참조만 넣는다 — 복사본은 정본이 바뀐 걸 따라오지 못한다(「왜」 표 3번째 줄)
- **메시지는 초인종이다.** `SendMessage`는 이슈가 열리거나 닫혔다고 알리는 데까지만 쓴다. 결정은 메시지로 끝내지 않고 이슈에 남긴다 — 메시지는 받은 세션의 대화 안에만 남아 새로 연 세션이나 다른 트랙은 모른다(§8)
- **레포 읽기는 찾기 에이전트에 맡긴다.** 어디 있는지 모르면 바로, 자리를 알아 직접 열기 시작했으면 연 파일이 둘이고 셋째가 필요할 때 거기서 멈추고 `Explore`를 부른다. 결론과 줄 번호만 받는다. 부르는 법은 `dispatch.md` 「찾기 맡기기」다
- 트랙 예외(소유 경로 밖)는 지휘가 판정한다. 사용자에게는 비가역 · 보안 · 외부 부작용만 넘긴다(§6)
- 🔴 **모든 gh 명령에 `-R <owner>/<repo>`**(`issues.py`는 `--repo <owner>/<repo>`), **모든 git 명령에 `git -C <레포>`.** 지휘 자리에서 `-R` 없는 gh 쓰기는 `block-dangerous-bash`가 막는다

## 상황 → 절

`§N` · 「절 이름」은 트랙 지시문 템플릿 · `tracks.md` · 스크립트 출력에서도 이 이름으로 가리킨다. 그 행의 파일을 Read하고 그 절대로 한다.

| 상황 | 절 | 읽을 파일 |
|---|---|---|
| 첫 실행 · 세션 이름 확인 · gh 쓰기 권한 · 라벨 만들기 | §0 준비 · 라벨 표 | `${CLAUDE_PLUGIN_ROOT}/skills/conductor/references/seat.md` |
| `~/.claude/conductor.json`으로 레포 여럿을 맡는다 · 세션 이름을 짓는다 · 한 곳 / 지휘 / 작업 역할 | 「지휘 자리」 · 「세션 종류」 · 「세 자리 역할」 | `${CLAUDE_PLUGIN_ROOT}/skills/conductor/references/seat.md` |
| 결정이 생겼다 · 사용자에게 물을지 거른다 · ADR 번호를 낸다 | §1 결정 흐름(관문 둘 · 판정 거르기 · 결정 이슈 틀) | `${CLAUDE_PLUGIN_ROOT}/skills/conductor/references/decisions.md` |
| API 스키마 · 공유 타입 · 의미(기준 · 주기 · 단위)가 바뀐다 | §2 계약 변경 흐름 | `${CLAUDE_PLUGIN_ROOT}/skills/conductor/references/decisions.md` |
| enum · 주기 · 테이블 구조를 계약으로 굳히려 한다 | §3 mock 관문 | `${CLAUDE_PLUGIN_ROOT}/skills/conductor/references/decisions.md` |
| 의존 · 하위 이슈를 건다(`issues.py`) · 지금 진행 가능한 것 · 트랙 현황 · 겹침 · 지울 worktree | §4 의존과 "지금 진행 가능한 것"(「실패하면」 · 트랙 현황) | `${CLAUDE_PLUGIN_ROOT}/skills/conductor/references/progress.md` |
| 레포에서 사실을 찾는다 · 개인 기록을 찾는다 | 「찾기 맡기기」 | `${CLAUDE_PLUGIN_ROOT}/skills/conductor/references/dispatch.md` |
| 트랙에 지시문을 보낸다 · 겹치면 · 새 규칙 → 기존 코드 정리 · 트랙 세션을 연다 · scout 트랙 · 이슈 묶음 | §5 트랙 지시문 · 「트랙 세션 열기」 | `${CLAUDE_PLUGIN_ROOT}/skills/conductor/references/dispatch.md` |
| 트랙이 소유 경로 밖을 고쳐야 한다고 보고했다 | §6 트랙 예외 승인(「새 규칙 위반 정리만」) | `${CLAUDE_PLUGIN_ROOT}/skills/conductor/references/dispatch.md` |
| 작업 하나가 끝났다(마지막 PR 머지) · 올릴 것을 저장소로 넘긴다 · worktree · 트랙 세션 정리 · 지휘 세션을 끝낸다 | §7 「작업의 끝」 · 세션 끝 | `${CLAUDE_PLUGIN_ROOT}/skills/conductor/references/session-end.md` |
| 작업 묶음이 끝났다 · 정한 것을 다시 묻는 등 판단이 흐려졌다 | 「끊는 때」 | `${CLAUDE_PLUGIN_ROOT}/skills/conductor/references/session-end.md` |
| 트랙을 열었다 · 막혔다 · 부탁을 그 차례에 못 끝냈다 · 나중에 잴 것이 생겼다 · 트랙이 끝났다 | 「지휘 장부」 | `${CLAUDE_PLUGIN_ROOT}/skills/conductor/references/ledger.md` |
| 실수가 났다 · 실수를 막는 장치를 만들었다 · 「놓친 것」이 「모름」이거나 못 읽은 줄이 있다 · 실수 원장을 새 꼴로 옮긴다 | 「실수 원장」 | `${CLAUDE_PLUGIN_ROOT}/skills/conductor/references/misses.md` |
| 트랙과 메시지를 주고받는다 · 트랙 보고(PR 보고 · 끝 보고. 칸은 `${CLAUDE_PLUGIN_ROOT}/docs/track-common.md` 「끝나면 지휘에 보고」)를 받는다 | §8 초인종 | `${CLAUDE_PLUGIN_ROOT}/skills/conductor/references/doorbell.md` |
| 사용자에게 현황 · 트랙 보고를 올린다 | 「사용자에게 올리는 현황」 | 이 파일 아래 |
| 규칙이 왜 생겼나(실측 · 빌려 온 것) | 「왜」 | `${CLAUDE_PLUGIN_ROOT}/skills/conductor/references/why.md` |

## 사용자에게 올리는 현황

recall 출력 계약(`${CLAUDE_PLUGIN_ROOT}/skills/sdd/SKILL.md` 「재개」)으로 낸다. 상태 태그는 step 대신 트랙마다 §4 트랙 현황 표의 신호(⛔ · 💤 · 진행)를 붙인다. 트랙이 보고한 세 줄 요약 · 카탈로그의 형식은 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/ship.md` 「⑤ 마무리(SHIP)」가 정본이다(공통 글(`${CLAUDE_PLUGIN_ROOT}/docs/track-common.md`) 「끝나면 지휘에 보고」). 트랙 보고를 사용자에게 넘길 때 세 줄 요약 · 회고 두세 줄 · 카탈로그는 **그대로** 싣는다. 지휘가 요약하거나 다시 풀어 쓰지 않는다 — 다시 쓰면 PR 본문 · 트랙 보고와 다른 말이 된다. 카드는 만든 세션이 지식 저장소 세션에 이미 보냈다. 지휘는 보여 주기만 하고 넘기지도 거르지도 않는다. 카드의 「내 한 줄」은 사용자만 쓴다. 지휘도 트랙도 채우지 않는다.

자동 머지 조건을 채운 PR은 트랙이 머지하고, 그 PR의 보고(마지막 PR이면 끝 보고)를 머지 해시와 같이 한 번 보낸다(§1 「트랙이 머지」). 못 채운 PR은 트랙이 머지하지 않고 보고만 한다. 머지 가드(`hooks/lib/pr_merge_ok.py`)는 이 조건을 기계로 본다: 규칙 파일 변경 0 · Risk 30 이하 · 「사람이 볼 것」에 남은 항목 없음 · CI 체크 전부 통과 · PR 머리 커밋에서 변경 종류에 맞는 리뷰 체크 성공(코드는 `code-review`, 검증 `code-review-verify`는 설정 `review.verify`대로(기본은 위험한 코드), 글은 `doc-review`, 기록만 바뀌었으면 없음) · 그 리뷰 체크마다 이 컴퓨터의 리뷰 기록이 있음(리뷰 장부에 PR 머리 커밋을 리뷰하고 체크를 올린 줄이 있고 남은 지적이 없다. 다른 컴퓨터에서 리뷰한 PR은 기록이 없어 저절로 머지되지 않는다, 하네스 레포 ADR-112). 리뷰 체크는 새 세션 리뷰가 끝날 때 끝 훅이 올리고, 🔴 · 🟡 · 확인 필요 지적이 남았거나 리뷰를 안 돌렸으면 조건을 못 채운다(하네스 레포 ADR-044). 레포 기준 브랜치의 `.claude/harness.json`에 `review.requireReviewCheck: false`가 있으면 리뷰 체크 · 새 세션 리뷰 실행 조건을 빼고 센다(하네스 레포 ADR-072). 그래서 트랙의 머지 조건(§1 「트랙이 머지」) 중 리뷰 지적(새 세션 리뷰 것만) · 새 세션 리뷰 실행도 가드가 본다. 그 조건 중 하나라도 못 채우면 지휘가 채팅에 머지 질문 줄을 쓰고 머지 명령을 부른다. 확인 창에서 사용자가 한 번 정한다. 예외: 가드는 새 세션 리뷰의 지적만 본다. 리뷰 체크리스트의 결과 표에 🟡 이상(확인 필요 포함)이 남았으면 지휘는 채팅의 머지 질문 줄에 사용자 답을 먼저 받은 뒤 머지 명령을 부른다. 다른 조건이 다 채워졌으면 확인 창 없이 머지되기 때문이다. 머지 질문 줄은 PR마다 한 줄로 낸다: `Risk n · 심각도 · 사람이 볼 것 n개 · 규칙 diff 있음/없음`(값은 PR 본문의 Risk Score · 리뷰 심각도 · 「사람이 볼 것」 절에서). 볼 것이 있으면 머지를 묻기 직전에 PR 본문에서 검증 카드를 옮겨 줄 아래에 그대로 붙인다. 지휘가 고쳐 쓰지 않는다. 카드의 꼴은 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/human-card.md`에 있다. 규칙 파일(`CLAUDE.md` · `.claude/rules/**` · 하네스 템플릿의 스택 규칙 · 장부 틀 · `CLAUDE.md.tmpl`)이 바뀐 PR이면 그 diff를 줄 아래에 그대로 붙인다 — 머지는 「조건 맞으면 머지」 한 줄로 승인되므로, PR에만 실린 규칙 diff는 사람이 실제로 보지 않는다.

## ⚠️ 주의 · 금지

1. 이슈는 팀 레포에서 동료에게 보인다. 본문에 사람 이름 · 내부 평가 · 비밀값 · 고객 식별 정보를 쓰지 않는다. 담당은 직함 또는 트랙 라벨로.
2. 이슈가 정본이 되면 안 된다. 확정된 결정은 ADR(git)로 옮기고 이슈를 닫는다. 열린 이슈만 실시간 상태다.
3. gh 호출 비용 · 권한: 조회는 한 번으로 묶는다. 이슈를 만드는 계정의 쓰기 권한을 첫 실행 때 확인한다.
4. 검사 상한: 머신에서 검사(`verify`)가 `CLAUDE_VERIFY_MAX`(기본 2)개 이상 돌면 직접 친 검사 명령은 막힌다. 트랙을 여럿 열수록 부딪힌다 — 트랙 수를 늘리기 전에 이 숫자를 본다.
5. 네이티브 의존은 `issues.py`(§4)로만 건다 — gh CLI에는 의존 플래그가 없어 `gh api graphql`로만 걸린다. 실패하면(종료 1) 본문 첫 줄 `Blocked-by: #N` + `blocked` 라벨로 대신한다.
