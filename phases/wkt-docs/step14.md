# Step 14: review-round2-fixes

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/wkt-2026-12-24/PRD.md: 「수용 조건」의 AC-21 · AC-55
- plugins/claude-harness/docs/worktrees.md (통째로)
- plugins/claude-harness/skills/conductor/references/seat.md (통째로)
- plugins/claude-harness/skills/conductor/references/dispatch.md (통째로)
- plugins/claude-harness/templates/.claude/references/tracks.md (통째로)

## 의도

- 채우는 수용 조건: AC-21 · AC-55. 새 맥락 글 리뷰 2회차가 짚은 🟡 셋과 🟢 셋을 고친다. 모두 step 12 · 13이 고치면서 생긴 어긋남이다
- `tdd: false`: 이 레포는 테스트를 두지 않는다(ADR-072)

## 작업

- 🟡 한 장 1절의 `chore/<주제>` 줄: 본 클론을 되돌리고 그 브랜치를 지우기 전에 보는 것에 「그 브랜치에 push 안 한 커밋이 없다」를 더한다. 보는 법은 `session-end.md` 「작업의 끝」 3번의 명령을 가리킨다. 남은 변경이나 안 보낸 커밋이 있으면 되돌리지도 지우지도 않고 알린다
- 🟡 임시 워크트리의 작업이 PR 여럿일 때
  - 한 장 1절 이름 규칙의 「`feature/<역할>-tmp-<작업>` 꼴로만 짓는다」: PR이 여럿이면 그 뒤에 `-<PR 주제>`를 붙인다는 말과 맞춘다(「이 꼴로 시작한다」)
  - 임시 워크트리를 「PR이 머지되면 지운다」고 적은 세 곳(한 장 1절 표 · `seat.md` 「세션 종류」 표 · `tracks.md` 틀 「세션 종류」 표): 「그 작업의 마지막 PR이 머지되면」으로 맞춘다. 한 장 9절과 같은 말이 된다
- 🟡 `<트랙>`의 두 뜻. step 13이 트랙 이름을 `<역할>-<주제>`로 정했는데, 역할의 뜻으로 쓴 옛 줄이 남았다. 트랙 표의 행 이름 · `track:` 라벨 · 현황이 브랜치를 묶는 머리는 역할이다. 이렇게 맞춘다
  - `seat.md` 「세션 종류」의 트랙 이름 문단에 한 줄: 트랙 표의 행 이름과 `track:<역할>` 라벨은 역할이다. 현황은 브랜치가 `feature/<역할>-`로 시작하면 그 역할에 묶는다. 트랙 이름(`<역할>-<주제>`)은 그 역할의 작업 하나를 가리킨다
  - `seat.md` §0의 「트랙 이름은 … 트랙 표에서 읽는다」: 「역할 이름은」으로. 라벨 표의 `track:<이름>` 줄: 「담당 역할. tracks.md 트랙 표의 행마다 하나」
  - `dispatch.md` 「트랙 세션 열기」 아래의 「브랜치 이름이 `feature/<트랙>-…`이 아니게 되어」: `feature/<역할>-…`로
  - 스크립트와 `progress.md`는 고치지 않는다
- 🟢 한 장 3절 「PR이 여럿인 작업의 다음 PR」: 여는 쪽을 「검증 세션(세션 하나 모드면 그 세션)」으로
- 🟢 한 장 3절 2번의 `switch -c` 명령과 `dispatch.md`의 `worktree add` 명령: PR이 여럿인 작업이면 브랜치 이름 뒤에 `-<PR 주제>`가 붙는다는 주석이나 한 마디를 명령 옆에 둔다
- 🟢 한 장 8절: 승인받은 파일이 공유 파일 목록에 들어 있으면 승인받아도 `shared` 워크트리에서 고친다고 한 문장을 더한다

- 그 밖의 줄은 고치지 않는다. 줄 번호 대신 글자로 찾는다. 못 찾으면 고치지 않고 알린다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. 이 레포에는 타입 검사 · 빌드 명령이 없다)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조: `docs/plans/wkt-2026-12-24/ARCHITECTURE.md`의 「경계와 의존 방향」 · 「불변 규칙」.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/wkt-docs/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).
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
