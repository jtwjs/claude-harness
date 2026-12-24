# Step 6: pre-push-doc-fixes

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/wkt-2026-12-24/PRD.md: 「무엇을」 · 「수용 조건」의 AC-21 · AC-55
- docs/plans/wkt-2026-12-24/ARCHITECTURE.md: 「불변 규칙」의 R-8 · R-9 · 「상세 설계」의 「환경 파일 스크립트」(목록 줄만) · 「현황 스크립트」(지울 목록 줄만)
- plugins/claude-harness/docs/worktrees.md (통째로)
- plugins/claude-harness/skills/conductor/references/session-end.md (통째로)
- plugins/claude-harness/templates/.claude/references/tracks.md (통째로. 「계약 먼저 PR」 절과 공유 구역 표)

## 의도

- 채우는 수용 조건: AC-21 · AC-55. 올리기 전 글 시험(새 맥락이 글만 읽고 따라 해 보기 둘 · 옛 글과 새 글 맞대기 하나)이 짚은 곳을 고친다. 이 PR이 새로 만든 빈틈만 고친다
- `tdd: false`: 이 레포는 테스트를 두지 않는다(ADR-072)

## 작업

`plugins/claude-harness/docs/worktrees.md`

- 5절 첫 문단: 「API 계약 · 공유 타입 · 루트 설정처럼 여러 곳이 쓰는 파일은 `shared` 워크트리에서만 고친다」를 「공유 파일 목록에 든 파일은 `shared` 워크트리에서만 고친다. API 계약 · 공유 타입 · 루트 설정이 흔한 예다」로 고친다. 한 줄을 더한다: 「계약을 제공 트랙이 고치는 레포(`tracks.md` 「계약 먼저 PR」)는 계약 경로를 목록에 넣지 않는다. 넣으면 제공 트랙의 계약 커밋이 막힌다」
- 2절 「설치물도 따라오지 않는다. 의존성 설치부터 돌린다」 뒤에 옛 글의 설명을 되살린다: 「패키지 저장소 · 빌드 캐시는 전역이라 오래 걸리지 않는다」
- 1절 「역할을 적는 자리」: 트랙 표의 자리(그 레포의 `.claude/references/tracks.md`)와 틀(하네스 플러그인의 `templates/.claude/references/tracks.md`)을 적는다. 표를 새로 만들 때 이미 있는 워크트리의 행도 같이 적는다고 쓴다
- 1절이나 2절: `<레포>`는 본 클론의 폴더 이름이다. `<기준 브랜치>`는 그 레포 `.claude/harness.json`의 `git.baseBranch`다(없으면 지휘에 묻는다)
- 2절: 역할 워크트리는 그 역할의 첫 작업이 정해졌을 때 연다. 작업 없이 미리 열지 않는다(만드는 명령에 주제가 들어간다)
- 3절 머리: 이 절차는 그 워크트리에서 일할 세션이 한다. 「알린다」의 받는 쪽은 지휘다. 지휘가 없으면 사용자다
- 3절 1번 「안 보낸 커밋」: PR 번호는 지휘에 묻거나 `gh pr list --head <브랜치> --state all`로 찾는다. PR이 없거나 번호를 못 찾으면 남은 것으로 보고 멈춘다. 못 찾은 것을 없는 것으로 읽지 않는다. 브랜치가 남아 있는 채로 시작하면(9절의 정리가 안 된 것) 그 사실도 같이 알린다
- 3절 2번 앞: 받기 전에 지금 커밋을 적어 둔다(`git rev-parse HEAD`). 3번에서 그 커밋과 새 커밋 사이에 바뀐 파일(`git diff --name-only <옛 커밋> HEAD`)로 무엇을 다시 만들지 가린다. 다시 만드는 명령은 그 레포의 `CLAUDE.md`에서 찾는다
- 3절 4번과 2절 끝 줄: 환경 파일은 그 레포의 `.worktreeinclude`에 적은 무늬에 맞고 git이 무시하는 파일이다. 목록 파일이 없으면 견줄 것이 없다고 한 줄 알린다. 스크립트 이름과 명령은 적지 않는다(R-9)
- 9절 표의 임시 워크트리 행: 「언제」를 「지휘가 「작업의 끝」의 셋(머지됨 · 안 올린 변경 0 · 안 보낸 커밋 0)을 확인했다」로 고친다. 표 아래에 두 줄을 더한다: 「조건을 확인하는 명령의 정본은 `session-end.md` 「작업의 끝」 3번이다. 워크트리 세션은 치우지 않는다. 치우는 쪽은 지휘다(phase 워크트리는 합친 검증 세션)」 · 「`git worktree remove`가 거절하면 `--force`를 쓰지 않는다. 남은 파일을 알리고 멈춘다」
- 9절: 임시 워크트리와 phase 워크트리는 폴더를 지운 뒤 그 브랜치도 지운다고 적는다

`plugins/claude-harness/skills/conductor/references/session-end.md` 「작업의 끝」 3번

- 닫는 순서 줄: 닫는 것은 그 작업의 세션만이다. 역할 워크트리에는 같은 역할의 다음 작업 세션이 있을 수 있으니, 이름이 `<레포>-<트랙>-impl`로 시작해도 그 작업의 것이 아니면 닫지 않는다. 임시 워크트리에서 돈 작업도 같다
- 역할 워크트리 줄: 떼기 전에 끝난 브랜치의 이름을 적어 둔다(`git -C <작업 폴더> branch --show-current`). 셋을 못 채웠으면 브랜치를 그대로 두고 멈춘다
- 임시 · phase 지우기 줄: `<레포>`는 본 클론이다. 폴더를 지운 뒤 그 브랜치를 지운다(`git -C <레포> branch -D <브랜치>`. 위 셋을 채운 뒤에만). `worktree remove`가 거절하면 `--force`를 쓰지 않고 남은 파일을 사용자에게 알린다
- 「남은 phase worktree … 도 같은 셋을 보고 지운다」를 「남은 phase worktree는 `${CLAUDE_PLUGIN_ROOT}/docs/worktrees.md` 「치우는 법」의 조건 셋을 보고 지운다」로 고친다. phase 브랜치에는 PR이 없어서 위 셋으로 볼 수 없다
- 이 절의 그 밖의 줄(머지됨을 보는 명령이 없는 것 · PR 번호의 출처 등 원래 있던 빈틈)은 고치지 않는다

- 고친 뒤 한 장과 `session-end.md`와 `tracks.md` 틀이 서로 어긋나는 줄이 새로 생기지 않았는지 세 글을 나란히 읽고, 본 것을 끝 메시지에 적는다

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
