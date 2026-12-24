# Step 13: track-name-and-pr-branches

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/wkt-2026-12-24/PRD.md: 「수용 조건」의 AC-21 · AC-55
- docs/plans/wkt-2026-12-24/ARCHITECTURE.md: 「상세 설계」의 「워크트리의 종류를 가리는 법」(세션 이름 줄)
- plugins/claude-harness/docs/worktrees.md (통째로)
- plugins/claude-harness/skills/conductor/references/seat.md (통째로)
- plugins/claude-harness/skills/conductor/references/session-end.md (통째로)
- plugins/claude-harness/skills/conductor/references/dispatch.md: 「트랙 세션 열기」
- plugins/claude-harness/skills/sdd/references/implement.md: 「구현 세션 열기」
- plugins/claude-harness/templates/.claude/references/tracks.md (통째로)

## 의도

- 채우는 수용 조건: AC-21 · AC-55. 글 리뷰 1회차의 남은 🟡(PR이 여럿인 작업은 둘째 PR에서 막힌다)을 고친다. step 9가 적은 「세션 이름의 트랙은 브랜치에서 `feature/`를 뗀 글자」는 PR이 여럿인 작업에서 틀려서 바로잡는다(지휘, 2026-12-24)
- `tdd: false`: 이 레포는 테스트를 두지 않는다(ADR-072)

## 작업

트랙 이름과 브랜치(정본은 `seat.md` 「세션 종류」의 그 줄)

- 트랙 이름은 `<역할>-<주제>`이고 작업 내내 같다. 임시 워크트리의 작업은 `<역할>-tmp-<작업>`이다. 세션 이름과 지휘 자리의 트랙 이름은 여기서 나온다. 「브랜치에서 `feature/`를 뗀 글자」라는 말을 이것으로 바꾼다
- 브랜치는 PR이 하나인 작업이면 `feature/<트랙>`, 여럿이면 PR마다 `feature/<트랙>-<PR 주제>`다. 세션을 닫을 때는 브랜치가 아니라 트랙 이름으로 본다
- 이 뜻과 어긋나는 글자를 맞춘다: `dispatch.md` · `implement.md` · `session-end.md`에서 step 9 · 10이 「브랜치에서 `feature/`를 뗀」 뜻으로 적은 곳, `tracks.md` 틀의 「작업(PR) 하나 = `feature/<역할>-<주제>` 브랜치 하나」(PR 하나 = 브랜치 하나. PR이 하나인 작업은 `feature/<역할>-<주제>`, 여럿이면 PR마다 `-<PR 주제>`를 붙인다), 한 장 1절 표의 브랜치 칸과 2절(여럿이면 `-<PR 주제>`가 붙는다는 한 마디)

PR이 여럿인 작업의 다음 브랜치(한 장 3절)

- 3절에 적는다: 같은 작업의 앞 PR이 머지되면, 검증 세션이 기준 브랜치의 끝에서 다음 PR의 새 브랜치(`feature/<트랙>-<PR 주제>`)를 연다. 1번의 「PR이 머지됐는데 브랜치가 남아 있으면 알리고 멈춘다」는 같은 트랙의 앞 PR 브랜치에는 걸지 않는다. 작업이 끝나지 않아 아직 정리 전이다. 그 밖의 1번(안 올린 변경 · 안 보낸 커밋)은 그대로 본다
- 앞 PR의 브랜치는 남겨 둔다. 작업의 끝에 지휘가 지운다

`plugins/claude-harness/skills/conductor/references/session-end.md` 「작업의 끝」 3번

- 역할 워크트리 줄: PR이 여럿인 작업은 지울 브랜치가 PR마다 하나씩 있다. 폴더가 걸고 있지 않은 브랜치는 이미 있는 갈래의 조건(PR이 머지됐고 끝 커밋이 그 PR의 머리 커밋과 같다)으로 하나씩 본다. 조건을 다시 적지 않고 그 줄을 가리킨다

본 클론 되돌리기(한 장 1절의 `chore/<주제>` 줄)

- 「머지되면 지휘가 본 클론을 기준 브랜치로 되돌리고」 앞에 넣는다: 되돌리기 전에 본 클론에 남은 변경이 없는지 본다. 있으면 되돌리지 않고 알린다

- 그 밖의 줄은 고치지 않는다. 고친 뒤 `grep -rn "feature/를 뗀\|를 뗀 글자" plugins/claude-harness`로 남은 줄을 찾아 끝 메시지에 적는다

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
