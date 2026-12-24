# Step 9: session-names-and-second-test-fixes

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/wkt-2026-12-24/PRD.md: 「수용 조건」의 AC-21 · AC-55
- docs/plans/wkt-2026-12-24/ARCHITECTURE.md: 「불변 규칙」의 R-8 · R-9
- plugins/claude-harness/docs/worktrees.md (통째로)
- plugins/claude-harness/skills/conductor/references/session-end.md (통째로)
- plugins/claude-harness/skills/conductor/references/seat.md (통째로)
- plugins/claude-harness/skills/conductor/references/dispatch.md (통째로)
- plugins/claude-harness/skills/sdd/references/implement.md: 「구현 세션 열기」
- plugins/claude-harness/templates/.claude/references/tracks.md: 「세션 종류」 표

## 의도

- 채우는 수용 조건: AC-21 · AC-55. 글 시험 2회차가 짚은 곳을 고친다. 역할 워크트리를 여러 작업이 이어 쓰면 세션 이름의 머리가 같아져, 「작업의 끝」에서 닫을 세션을 이름의 머리로는 못 가른다
- `tdd: false`: 이 레포는 테스트를 두지 않는다(ADR-072)

## 작업

세션 이름(지휘, 2026-12-24. 새로 여는 세션부터 쓴다)

- 세션 이름의 `<트랙>`은 그 작업 브랜치에서 `feature/`를 뗀 글자다. 역할의 작업은 `<역할>-<주제>`, 임시 워크트리의 작업은 `<역할>-tmp-<작업>`이다. 그래서 이름은 `<레포>-<역할>-<주제>-verify` · `-impl` · `-impl2`, `<레포>-<역할>-tmp-<작업>-verify` · `-impl`이다. 지휘 자리의 트랙 이름도 같은 글자로 적는다
- 이 뜻을 `seat.md` 「세션 종류」 표의 검증 · 구현 행 가까이에 한 번 적는다(정본). `dispatch.md`의 세션 이름 줄 · 트랙 줄, `implement.md` 「구현 세션 열기」의 이름 줄, `tracks.md` 틀의 검증 · 구현 행은 이 뜻과 어긋나는 글자만 맞춘다. 표의 `<기능>`은 `<주제>`로 맞춘다. 임시 워크트리 작업의 이름 꼴이 없는 표에는 한 마디로 잇는다
- `implement.md` 이름 줄의 「지휘가 「작업의 끝」에서 `<레포>-<트랙>-impl`로 시작하는 이름으로 남은 세션을 찾는다」와 `session-end.md`의 같은 뜻 줄 둘(「작업의 끝」 3번의 닫는 순서 · 「못 닫은 세션」 줄): 「시작하는 이름」을 다음으로 바꾼다. 닫는 것은 `<레포>-<트랙>` 바로 뒤가 `-verify` · `-impl` · `-impl<숫자>`로 끝나는 이름뿐이다. `web-pay`를 닫다가 `web-pay-card-impl`을 닫지 않는다. 이름이 이 꼴이 아니거나 가를 수 없으면 닫지 않고 사용자에게 묻는다
- `session-end.md` 닫는 순서 줄의 「이름이 … 로 시작해도 그 작업의 것이 아니면 닫지 않는다」는 위 문장으로 대신한다

`plugins/claude-harness/skills/conductor/references/session-end.md` 「작업의 끝」 3번

- 「머지됨」 줄에 확인 명령을 적는다: `gh pr view <N> -R <owner>/<repo> --json state`가 `MERGED`다. PR이 여럿인 작업이면 PR마다 본다
- 역할 워크트리 줄: 폴더의 지금 브랜치가 끝난 브랜치가 아니면(다음 작업이 이미 새 브랜치로 일하고 있다) 떼지 않는다. 그때는 셋을 끝난 브랜치로 보고 그 브랜치만 지운다
- 「임시 워크트리와 phase 워크트리 지우기를 먼저 한다」: 범위는 이 작업에 딸린 것뿐이라고 적는다. 같은 역할의 다른 작업의 임시 워크트리는 건드리지 않는다

`plugins/claude-harness/docs/worktrees.md`

- 1절 「역할을 적는 자리」: 트랙 표를 새로 만들 때는 `shared` 워크트리에서 만든다. `shared`가 없으면 본 클론에서 기준 브랜치로부터 브랜치를 따 작은 PR로 올려 먼저 머지한다(워크트리가 아직 없을 때의 첫 걸음이라 본 클론에서 해도 된다). 차례는 표 → 사용자 승인 → 머지 → 워크트리 만들기다
- 3절 1번과 9절에서 「PR이 머지됐는지」를 말하는 줄: 확인 명령은 `gh pr view <N> -R <owner>/<repo> --json state`가 `MERGED`라고 한 번 적는다(9절에 적고 3절은 가리킨다)

- 그 밖의 줄은 고치지 않는다. 고친 뒤 `grep -rn "로 시작하는 이름" plugins/claude-harness/skills plugins/claude-harness/docs plugins/claude-harness/templates`로 남은 줄을 찾아 끝 메시지에 적는다. 세션 이름을 글자로 읽는 스크립트는 없다(검증 세션이 찾아 봤다). 찾았으면 고치지 않고 알린다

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
