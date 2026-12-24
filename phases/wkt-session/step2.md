# Step 2: review-round1-fixes

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/wkt-2026-12-24/DESIGN-DOC.md: 「10. 상세 설계」에서 「세션 수는 역할이 정한다」로 시작하는 줄부터 넷(둘째 줄이 바뀌었다)
- plugins/claude-harness/skills/sdd/references/implement.md: 「병렬 갈래 (나눔 모드)」 절
- plugins/claude-harness/skills/sdd/references/plan.md: 「2. 범위」 · 「3. Step 분해 원칙」 · `after` 설명
- plugins/claude-harness/skills/sdd/references/design.md: 「테스트 계획」의 「맡는 쪽」 줄과 Readiness의 phase 나눔 줄
- plugins/claude-harness/skills/conductor/references/seat.md · dispatch.md · decisions.md: step 1에서 고친 자리
- plugins/claude-harness/templates/.claude/references/tracks.md · track-brief.md: step 1에서 고친 자리

## 의도

- 새 맥락 글 리뷰 1회차(🔴 0 · 🟡 9 · 🟢 3 · 확인 필요 1)의 지적을 고친다. step 1에서 적은 「스펙을 계획과 같이 커밋하고 FE · BE에 `after`를 두지 않는다」는 버린다. 이 하네스의 백엔드 규칙과 kit은 계약 파일을 코드에서 만들어, 구현 전에 손으로 쓸 스펙이 없다. 그래서 스펙을 phase로 둔다(지휘, 2026-12-24)
- `tdd: false`: 이 레포는 테스트를 두지 않는다(ADR-072)

## 작업

세 묶음 구조(정본은 `plan.md` 한 자리, 나머지는 가리킨다)

- `plan.md`의 「한 세션이 FE와 BE를 다 맡으면, 스펙(계약 파일)을 계획과 같이 …」 줄을 아래 뜻으로 다시 쓴다. 나눔 모드에서 한 역할이 FE와 BE를 다 맡고 기능이 FE와 BE에 걸치면 phase를 셋으로 둔다

| phase | after | 하는 일 |
|---|---|---|
| 스펙 | 없음 | 같은 트랙 브랜치에서 계약 파일을 먼저 굳힌다. 계약 파일을 코드에서 만드는 레포면 동작 없는 API 껍데기(경로 · 요청 · 응답 · 에러 꼴)를 쓰고 계약 파일을 다시 만든다. 손으로 쓰는 레포면 그 파일을 쓴다 |
| FE · BE | 둘 다 스펙 | 나란히 돈다. FE는 목으로 만든다 |
| 붙임 | FE와 BE | 목을 끄고 실제 BE로 확인하는 실제 환경 step |

  - 그 아래에 줄로 적는다: 그 계약을 쓰는 다른 트랙이 있으면 스펙 phase 대신 「계약 먼저」 차례(그 레포 `tracks.md`)를 따른다. 하나 모드와 한 층만 고치는 기능은 지금처럼 동작 단위로 나눈다. 나란히 도는 중에 스펙을 바꿔야 하면 구현 세션은 멈추고 검증 세션에, 검증 세션은 지휘에 알린다. FE · BE를 다른 세션에 맡겼으면 병렬은 각 세션 안에서만 쓴다(하네스 레포 ADR-118)
- `plan.md` 「나눌 때는 층이 아니라 동작 단위로 나눈다」 뒤에 step 1이 이은 예외: 「구현을 둘로 나눠 동시에 돌리려면」을 「나눔 모드에서 한 역할이 FE와 BE를 다 맡고 기능이 둘에 걸치면」으로 고쳐 위 줄과 조건을 같게 한다
- `plan.md` 「phase는 끝까지 돈다」: step 1이 고친 문장을 「FE · BE를 나눠 맡긴 세션이거나 위 세 phase로 나눴으면 그 phase에서 확인되는 수용 조건이다(예: BE는 API 계약 테스트). 스펙 phase는 계약 테스트가 덮는 수용 조건을 맡는다. 그런 수용 조건이 없으면 스펙 phase는 이 줄의 예외다」로
- `plan.md` 「`after` 없는 phase끼리는 나눔 모드에서 구현 세션 여럿이 동시에 돈다」: 「선행이 합쳐져 지금 시작할 수 있는 phase끼리는」으로
- `plan.md`의 `after` 설명에서 step 1이 더한 예시(`be-cp-name` · `fe-cp-name` 둘 다 `after: []`): 세 phase 꼴로 바꾼다(`spec-cp-name`은 `after: []`, `be-cp-name` · `fe-cp-name`은 `after: ["spec-cp-name"]`, `join-cp-name`은 `after: ["be-cp-name", "fe-cp-name"]`). 조건 말도 위 줄과 같게 한다
- `implement.md` 「병렬 갈래」 머리 문단: 「계획에 `after` 없는 phase가 둘 이상이면」을 「선행이 트랙 브랜치에 합쳐져 지금 시작할 수 있는 phase가 둘 이상이면(`after`가 없는 phase는 처음부터 시작할 수 있다)」으로. 「phase가 하나뿐이거나 모두 `after`로 이어져 있으면」은 「지금 시작할 수 있는 phase가 하나뿐이면」으로. 상한 2와 「셋째 phase는 먼저 끝난 phase를 합친 뒤 연다」는 그대로 둔다
- `implement.md` 「병렬 갈래」 8번(「실제 환경 step · ③ REVIEW · PR은 모든 phase가 합쳐진 뒤 트랙 worktree에서 한다」)에 한 마디: 실제 환경 step만 담은 phase(선행이 다른 모든 phase인 것, 예: 붙임 phase)는 워크트리를 따로 만들지 않고 트랙 worktree에서 돈다
- `implement.md` 「병렬 갈래」 끝(예 문단 앞)에 한 줄: 나란히 도는 중에 계약 파일을 바꿔야 하면 구현 세션은 멈추고 검증 세션에 알린다. 검증 세션은 지휘에 알린다. phase worktree가 트랙 브랜치를 받는 차례는 정하지 않았다
- `seat.md`의 「(FE · BE를 `after` 없는 phase 둘로, `sdd` 「병렬 갈래」)」: 「(phase 나눔은 `sdd`의 `references/plan.md` 「2. 범위」)」로. 표는 그대로 둔다
- `design.md` Readiness의 phase 나눔 줄(「기본은 PRD 하나 = phase 하나, 나누면 동작 단위」를 말하는 줄): 끝에 「나눔 모드에서 한 역할이 FE와 BE를 다 맡고 기능이 둘에 걸치면 `plan.md` 「2. 범위」의 세 phase로 나눈다」 한 마디를 잇는다

되돌리는 것

- `design.md` 「맡는 쪽」 줄: step 1의 「한 세션이 다 맡으면 비운다(층이 하나일 때도 같다)」를 옛 말 「층이 하나면 비운다」로 되돌린다. 비우면 어느 수용 조건이 어느 phase 몫인지 못 가른다

글자로 고치는 것

- `decisions.md` 「**계약 먼저** … 계약을 만드는 쪽과 쓰는 쪽을 다른 세션에 맡긴 기능이면:」: 「다른 세션에 맡긴」을 「다른 트랙이 맡은」으로. 한 역할이 둘 다 맡으면 구현 세션이 둘이라 「다른 세션」은 그 경우까지 잡는다
- `tracks.md` 틀 「계약 먼저 PR」 5번의 「만드는 쪽과 쓰는 쪽을 다른 세션에 맡겼으면」: 「만드는 쪽과 쓰는 쪽이 다른 트랙이면」으로
- `tracks.md` 틀 「계약 먼저 PR」 머리 줄의 「스펙은 그 브랜치의 첫 커밋이고」: 「스펙은 같은 트랙 브랜치에서 먼저 굳히고(`sdd`의 `references/plan.md` 「2. 범위」)」로
- `decisions.md` 「2. 계약 변경 흐름」에 step 1이 더한 줄은 그대로 둔다
- `dispatch.md` 「역할마다 따로 열었으면 계약은 …」: 「역할이나 레포마다 따로 열었으면 계약은 …」으로
- `tracks.md` 틀의 「한 역할에 검증 세션은 하나다. 한 역할이 FE와 BE를 다 맡으면 구현만 둘로 나눈다. 한 기능이 역할 둘에 걸치면 역할마다 검증 · 구현을 따로 둔다(세션 4개).」: 「(세션 4개)」를 지우고 끝에 「구성마다 세션 수는 하네스 플러그인의 `conductor` `references/seat.md` 세션 종류 아래 표가 정본이다」를 잇는다
- `tracks.md` 틀에 step 1이 더한 「트랙은 `<역할>-<주제>`다. …」 줄: 「세션 이름의 트랙은 `<역할>-<주제>`다. 임시 워크트리의 작업은 `<역할>-tmp-<작업>`이다. 위 트랙 표의 「트랙」 열은 역할이다」로
- `track-brief.md`의 세션 이름 줄(`<레포>-<이름>` · `/rename <레포>-<이름>`): `<이름>`을 `<트랙>`으로. 그 줄에 나눔 모드 꼬리표 설명이 이미 있으면 그대로 둔다

고치지 않는 것

- 규칙 파일(`templates/stacks/**` 포함) · `evals/` · 스크립트 · 한 장(`docs/worktrees.md`) · phase 브랜치 이름
- 이 목록 밖의 줄. 고치다 다른 곳이 걸리면 넓히지 않고 끝 메시지에 적는다. 「지금 말」이 파일과 다르면 파일이 맞고, 다른 곳을 끝 메시지에 적는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. 이 레포에는 타입 검사 · 빌드 명령이 없다)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조: `docs/plans/wkt-2026-12-24/ARCHITECTURE.md`의 「경계와 의존 방향」 · 「불변 규칙」.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/wkt-session/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 규칙 파일(`CLAUDE.md` · `.claude/rules/**` · `plugins/claude-harness/templates/.claude/rules/**` · 템플릿 스택 규칙 · 장부 틀 · `CLAUDE.md.tmpl`)은 고치지 않는다(R-8).
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 지난 세션에서 본 명령의 원문을 파일과 커밋에 쓰지 않는다(R-7). 이 묶음이 어디서 온 생각인지도 쓰지 않는다. 우리 말로 이유만 쓴다.
- 테스트 파일을 새로 쓰지 않는다(R-6, 이 레포의 ADR-072).
