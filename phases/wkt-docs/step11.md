# Step 11: third-test-fixes

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/wkt-2026-12-24/PRD.md: 「수용 조건」의 AC-21 · AC-55
- docs/plans/wkt-2026-12-24/ARCHITECTURE.md: 「불변 규칙」의 R-8 · R-9 · 「상세 설계」의 「워크트리의 종류를 가리는 법」
- plugins/claude-harness/docs/worktrees.md (통째로)
- plugins/claude-harness/skills/conductor/references/session-end.md (통째로)

## 의도

- 채우는 수용 조건: AC-21 · AC-55. 글 시험 3회차가 짚은 것 가운데 지휘가 고르기로 한 다섯을 고친다(지휘, 2026-12-24). 이 step 뒤에는 글 시험을 더 부르지 않는다
- `tdd: false`: 이 레포는 테스트를 두지 않는다(ADR-072)

## 작업

`plugins/claude-harness/docs/worktrees.md`

- 3절 머리: 2절의 명령으로 방금 만든 워크트리의 첫 작업은 1 · 2번을 건너뛰고 3 · 4번만 한다. 방금 딴 브랜치에는 PR이 없어서 1번이 멈추기 때문이다
- 1절 「역할을 적는 자리」: 트랙 표를 `shared` 워크트리 없이 만들거나 고칠 때의 자리를 넓힌다. `shared`가 없으면, 다른 워크트리가 이미 있든 없든 본 클론에서 기준 브랜치로부터 `chore/<주제>` 브랜치를 따 작은 PR로 올려 먼저 머지한다
- 3절 1번: PR은 머지됐는데 브랜치가 남아 있으면(9절의 정리가 안 된 것) 알리고 멈춘다. 워크트리 세션은 브랜치를 지우지 못한다. 지금 「그 사실도 같이 알린다」로만 적힌 줄을 이 뜻으로 고친다
- 1절 이름 규칙: 한 줄을 더한다. 주제는 같은 역할의 다른 주제에 `-`를 붙인 글자로 시작하지 않게 짓는다(`login`이 있으면 `login-api`를 쓰지 않는다). phase 워크트리의 브랜치가 `<부모 브랜치>-<phase>`라서, 그렇게 지으면 다른 작업의 브랜치가 phase처럼 보인다

`plugins/claude-harness/skills/conductor/references/session-end.md` 「작업의 끝」 3번의 역할 워크트리 줄

- 차례를 적는다: 먼저 폴더의 지금 브랜치를 본다(`branch --show-current`). 그다음 셋을 본다
- 폴더의 지금 브랜치가 끝난 브랜치가 아니면(다음 작업이 이미 새 브랜치로 일하고 있다): `HEAD`로 보는 명령은 다음 작업을 본다. 그대로 끝난 브랜치를 지우면 push 안 한 커밋을 잃을 수 있다. 이때는 떼지 않고, 끝난 브랜치의 끝 커밋(`git -C <작업 폴더> rev-parse <끝난 브랜치>`)이 그 PR의 머리 커밋(`git -C <작업 폴더> fetch -q origin refs/pull/<N>/head && git -C <작업 폴더> rev-parse FETCH_HEAD`)과 같을 때만 그 브랜치를 지운다. 다르거나 못 보면 지우지 않고 사용자에게 알린다. 「안 올린 변경」은 그 폴더가 다음 작업의 것이라 이 갈래에서는 보지 않는다
- step 9가 넣은 「그때는 셋을 끝난 브랜치로 보고 그 브랜치만 지운다」는 위 글로 대신한다

- 그 밖의 줄은 고치지 않는다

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
