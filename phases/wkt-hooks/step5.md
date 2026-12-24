# Step 5: hook-docs

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/wkt-2026-12-24/PRD.md: 「무엇을」
- docs/plans/wkt-2026-12-24/ARCHITECTURE.md: 「코드 지도」의 하네스 레포 `docs/after-install.md` 행
- 하네스 레포 docs/after-install.md (통째로)
- plugins/claude-harness/docs/worktrees.md (통째로)
- plugins/claude-harness/skills/sdd/references/implement.md: 「병렬 갈래 (나눔 모드)」의 2번
- plugins/claude-harness/docs/terms.md: 「phase worktree」 행
- docs/plans/wkt-2026-12-24/ARCHITECTURE.md: 「상세 설계」의 「phase 브랜치는 `<부모 브랜치>--<phase>`다」 줄

## 의도

- 채우는 수용 조건: 없음(설치 뒤 안내가 새 훅 둘을 빠뜨리지 않게 한다)
- `tdd: false`: 이 레포는 테스트를 두지 않는다(ADR-072). 수용 조건은 검증 세션이 장면으로 돌려 확인한다

## 작업

- 하네스 레포 `docs/after-install.md`의 훅 이름 목록 두 자리만 고친다. 「모든 레포에서 도는 훅」 목록의 `worktree-guard` · `commit-sweep` 줄과, 그 아래 언제 내는지를 적은 목록의 같은 줄이다
  - `shared-commit`은 워크트리 세션에서만 도는 줄에 더한다
  - `worktree-read-first`는 어느 세션에서든 도니 따로 한 줄로 더한다(명령에 `worktree`가 있을 때만)
- 이 파일의 그 밖의 줄은 고치지 않는다. 지휘가 이 두 자리만 소유 경로에 넣었다
- phase 브랜치의 꼴을 `<부모 브랜치>--<phase>`로 고친다(지휘, 2026-12-24)
  - `plugins/claude-harness/docs/worktrees.md`: 「종류와 이름」 표의 phase 워크트리 행 · 만드는 명령의 phase 줄 · 이름 규칙 4번. 4번은 지우고 그 자리에 「역할 · 주제 · 작업 · PR 주제 · phase의 이름 안에 `--`를 쓰지 않는다. phase 워크트리의 브랜치가 `<부모 브랜치>--<phase>`라서, 그렇게 지으면 다른 브랜치가 phase처럼 보인다」를 둔다
  - 같은 장에 한 줄: 옛 꼴(`<부모 브랜치>-<phase>`)로 만든 phase 워크트리가 남아 있으면 새 판정에서는 밖이다. 부모 브랜치에 합쳐서 지운 뒤 플러그인을 올린다. 자리는 이름 규칙 아래나 「치우는 법」의 phase 줄 가운데 맞는 곳을 고른다
  - `plugins/claude-harness/skills/sdd/references/implement.md` 「병렬 갈래」 2번의 브랜치 꼴과 그 풀이(「트랙 브랜치 이름 뒤에 `-<phase>`」)
  - `plugins/claude-harness/docs/terms.md`의 「phase worktree」 행
  - 고친 뒤 `grep -rnE '브랜치>-<phase>|`-<phase>`' plugins/`로 남은 옛 꼴을 찾아, 줄마다 고치거나 남기는 까닭을 끝 메시지에 적는다. 영어 설명(frontmatter `description`)도 같이 찾는다
- `plugins/claude-harness/docs/worktrees.md`의 「훅이 막는 것과 못 보는 것」 절이 step 2 ~ 4에서 실제로 만든 훅의 동작(거절문 머리 · 예외 · 통과시키는 때)과 어긋나면 한 장을 실제에 맞춘다. 어긋난 곳이 없으면 손대지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. 이 레포에는 타입 검사 · 빌드 명령이 없다)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조: `docs/plans/wkt-2026-12-24/ARCHITECTURE.md`의 「경계와 의존 방향」 · 「불변 규칙」.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/wkt-hooks/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).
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
