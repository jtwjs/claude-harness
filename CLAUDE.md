# claude-harness

Claude Code 플러그인을 만드는 레포다. 마켓플레이스는 `plugins/claude-harness/`만 설치한다.

## 검증

- 플러그인에는 테스트가 없다(ADR-072, 사용자 2026-12-19). 테스트는 `dotfiles/tests/`와 `kits/`에 있다. `dotfiles/tests/`를 돌리는 법은 `dotfiles/CLAUDE.md`에 있고, `kits/`의 테스트는 kit CI가 돌린다. 훅 · 규칙 재설계 때 필요한 테스트를 상의해 다시 만든다. 그때까지 이 레포에 새 테스트를 쓰지 않고, sdd step은 모두 `tdd: false`(사유: ADR-072)다. 예외는 상태판이다. 밖을 바꾸는 곳(입력 줄에 글 넣기 · 폴더 신뢰 설정 · 메모리 노트 지우기)이나 그 앞의 판정을 고치면 `dotfiles/tests/test_seat.py`도 같이 고친다. 화면 모양은 시험하지 않는다.
- 평소(커밋 전 · PR 전): `bash scripts/syntax-check.sh`. 셸 · 파이썬 · JSON 파일이 읽히는지만 본다.
- PR 체크: 이 레포는 PR · main push에 하네스 CI를 돌리지 않는다(ADR-034). `kits/**`를 바꾼 push에만 kit CI(`kits.yml`)가 돌고, 머지 가드는 PR 머리 커밋의 그 체크도 본다. kit 체크는 kits 변경이 든 push의 머리 커밋에 붙어서, 그 뒤 kits 변경 없는 push로 머리가 바뀌면 머리에는 없다. 그때는 마지막 kit 실행(`gh run list --workflow kits.yml --branch <브랜치> -L 1 --json headSha,conclusion`)이 `success`이고 그 `headSha`가 `kits/` 마지막 변경을 품는지 본다(ADR-071 결정 5). 브랜치를 push한 뒤 PR을 만들기 전에 `bash scripts/local-verify.sh`를 돌린다. 이 스크립트는 훅 장면 모음(`scripts/hook-scenes.py`) · 상태판 시험(`dotfiles/tests/test_seat.py`, 상태판이 바뀐 PR만) · PR 전 평소 검증을 차례로 돌리고, 모두 통과하면 머리 커밋에 `local-test` 체크를 올린다. 트랙 머지 조건의 「CI 체크 전부 통과」는 이 체크 통과다. 커밋을 더 올리면 다시 돌린다.
- main 보호: GitHub이 main의 강제 push와 삭제를 막는다(2026-12-26에 켬). 막히면 다른 길로 돌아가지 않고, 되돌리는 커밋을 PR로 올린다.
- 스킬이나 에이전트 글이 `verify`나 전체 테스트를 돌리라고 해도, 이 레포에서는 위 기준을 따른다. `commit` 스킬로 커밋할 때도 같다.
- 리뷰: 코드를 바꾼 PR은 새 맥락 `code-reviewer`가, 규칙 · 기준 · 절차 글을 바꾼 PR은 새 맥락 `design-reviewer`가 본다(사용자, 2026-12-21). 어느 글이 거기 드는지는 `.claude/harness.json`의 `review.docPaths`가 정본이다. 규칙이나 기준을 바꾸는 설계도 새 맥락이 본다. ③ REVIEW의 순서는 `sdd`의 `references/review.md`를 따른다.

명령의 글자는 [.claude/harness.json](.claude/harness.json)의 `verify`가 정본이다. 언제 돌릴지는 위 기준을 따른다.

## 구조

진입점

- 플러그인: `plugins/claude-harness/hooks/hooks.json`(훅 등록) · `plugins/claude-harness/skills/*/SKILL.md`(스킬) · `plugins/claude-harness/agents/*.md`(에이전트)
- 개발 쪽: `scripts/syntax-check.sh`(문법 검사, 테스트 없음 · ADR-072) · `scripts/release.sh`(릴리스) · `evals/README.md`(eval 실행법)
- 설치 범위: `.claude-plugin/marketplace.json`의 `source`

실제 훅은 `plugins/claude-harness/hooks/`에서 고친다. 훅을 만들거나 고치면 먼저 [훅 작성 기준](docs/hook-authoring.md)을 읽는다.

의존 방향: 개발 쪽 → 플러그인. 개발 쪽은 플러그인 파일을 읽고 실행한다. 플러그인의 훅과 스크립트는 개발 쪽 파일을 불러오지 않는다(import · source). 설치본에는 개발 쪽 파일이 없어서 그 파일에 기대면 설치한 곳에서 깨진다. 플러그인 글에서 개발 쪽 파일을 가리킬 때는 앞에 「하네스 레포」를 붙인다.

- 시스템 문서는 두지 않는다. 낱말의 뜻은 플러그인은 `plugins/claude-harness/docs/glossary.md`, `dotfiles/`는 `dotfiles/docs/glossary.md` 한 장에만 둔다
- 설계 세트는 PR에 남기고 지휘에 보고한다
