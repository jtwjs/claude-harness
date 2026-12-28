# Step 1: extract-pieces

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/undo-check-2026-12-28/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-8 · AC-14
- docs/plans/undo-check-2026-12-28/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-6 · 「코드 지도」 · 「상세 설계」의 「부르는 법」 · 「조각」 · 「사본」
- scripts/front-kits-check.py: 이 레포의 개발 쪽 스크립트가 쓰는 꼴(docstring에 쓰는 법과 종료 코드)
- plugins/claude-harness/scripts/base-branch.sh: 기준 브랜치 이름을 내는 법

## 의도

- 채우는 수용 조건: AC-8 · AC-14. 시작할 수 없는 때를 가리고, 고친 조각을 빠짐없이 뽑는 앞 절반이다

## 작업

- `scripts/undo-check.py`를 새로 쓴다. docstring에 쓰는 법 · 종료 코드 · 못 잡는 것을 적는다
- `find_base(root, arg)`: 받은 커밋이나, 기준 브랜치와 갈라진 자리. 못 찾으면 까닭을 stderr에 내고 종료 2
- `check_clean(root)`: 커밋 안 한 변경이나 추적 안 하는 새 파일이 있으면 까닭을 내고 종료 2
- `pieces(root, base)` → (조각 목록, 안 본 파일 목록). 조각은 파일 · 옛 줄 · 새 줄 · 되돌릴 patch 글을 가진다. 조각이 0개면 종료 2
- `undo(copy, piece)`: 사본에서 그 조각만 되돌린다. 실패하면 까닭을 낸다
- 이 step의 끝에서는 조각 수와 「안 본 파일」만 stdout에 낸다. 시험은 다음 step이 돌린다
- 파일 경로에 빈칸과 한글이 있어도 빠지지 않게 한다. `git -c core.quotePath=false`와 `-z`를 쓴다(`.claude/rules/non-obvious-patterns.md` 「테스트 파일 변경은」 줄)
- 줄바꿈 없이 끝나는 파일의 `\ No newline at end of file` 줄을 patch에서 잃지 않는다
- 이름이나 권한만 바뀐 파일은 `git diff --raw -z --no-renames`의 blob 값으로 가린다
- tdd: false. 까닭: ADR-072(이 레포에 새 테스트를 쓰지 않는다). 확인은 검증 세션이 지난 커밋의 임시 사본에 돌려서 한다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 검증 세션의 확인: 커밋 안 한 변경이 있는 사본 · 새 파일만 있는 사본에서 종료 2(AC-8) · 지움 · 이름만 바꿈 · 고침을 섞은 사본에서 고친 파일만 조각(AC-14) · `da5fc1e3`을 `2cfb3a6e`와 견주면 조각 51개, `ceb989d0`을 `df19a3b1`과 견주면 29개
- 위 두 수는 시제품이 잰 값이다. 다르면 다른 조각을 하나씩 견줘 까닭을 찾는다

## 검증 절차

1. 검증 세션이 위 확인을 돌린다. 구현 세션은 테스트(장면 모음 · `dotfiles/tests/` · 판정 스크립트)를 돌리지 않는다. 문법 검사는 돌려도 된다
2. ARCHITECTURE.md의 경계와 불변 규칙을 대조한다
3. 결과는 검증 세션이 `phases/undo-check/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(`scripts/hook-scenes.py` · `dotfiles/tests/`) 금지
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다
