# Step 1: rm-guard-lib

## 읽어야 할 파일

- CLAUDE.md · docs/hook-authoring.md · docs/ask-2026-12-19/{PRD,ARCHITECTURE,ADR,DESIGN-DOC}.md (DESIGN-DOC은 「8. 상황별 동작」 · 「10. 상세 설계」)
- plugins/claude-harness/hooks/lib/worktree_session.py(`pieces` · `resolve` · `under` · `_git`) · identifier_check.py(`segments` · `words_of`) · worktree_guard.py(`FIXED_TEMP` · `_nonopts`)

## 의도

- 채우는 수용 조건: AC-5 — 재귀 지우기의 갈래를 정하는 본체다

## 작업

- 새 파일 `plugins/claude-harness/hooks/lib/rm_guard.py`. 파일 머리에 docs/hook-authoring.md 「머리 주석 틀」의 칸을 채운다. 틀리는 방향은 더 막기다
- `judge(cmd, cwd, root, forced, env) -> (갈래, 대상) | None`
  - 갈래: `outside` · `empty-var` · `dot-git` · `root` · `unreadable`. None은 통과다
  - `forced`: 지금 `rm-recursive-force` 패턴에 걸렸나
  - 판정 순서는 DESIGN-DOC 「10. 상세 설계」의 번호 그대로다. 대상이 여럿이면 처음 걸린 것을 돌려준다
  - 읽어 낸 `rm` 조각 수와 원문의 낱말 `rm` 수(앞뒤가 영문 · 숫자 · `_` · `-` · `.`가 아닌 `rm`. `/bin/rm`은 센다)가 다르면: `forced`면 `unreadable`, 아니면 None. `pieces`가 None이어도 같다
- `work_root(data) -> str | None`: `CLAUDE_PROJECT_DIR`, 없으면 입력 `cwd`의 git 꼭대기 실제 경로. git이 아니면 그 폴더 실제 경로. 홈이나 `/`면 None
- 임시 폴더: `worktree_guard.FIXED_TEMP`와, 그 아래에 있는 `TMPDIR`만. 그 폴더 자체는 통과가 아니다
- 같은 명령에서 넣은 값은 조각 전체가 `NAME=글자`(앞에 `export` 하나 허용)일 때만 안다. 같은 이름을 두 번 넣었거나 값에 `$` · 백틱이 있으면 모르는 값이다. 훅 환경 값은 그 이름을 이 명령이 넣지 않았을 때만 쓴다
- 명령줄: `python3 rm_guard.py <forced 0|1>` + 표준 입력으로 훅 입력 JSON. 첫 줄에 갈래, 둘째 줄에 대상(제어 글자를 뺀 200자까지). 통과면 출력 없음. 종료 0. 예외는 잡지 않고 0이 아닌 종료로 둔다(부르는 쪽이 막는다)
- `worktree_session.py` · `identifier_check.py` · `worktree_guard.py`는 고치지 않는다. 표준 라이브러리만 쓴다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0 (`verify`의 타입 검사 · 빌드 칸은 없다)
- `tdd: false` 사유: 이 레포는 테스트를 쓰지 않는다(ADR-072). 검증 세션이 실행 출력으로 확인한다

## 검증 절차

1. 검증 세션이 DESIGN-DOC 「8. 상황별 동작」의 지우기 줄과 우회 꼴을 `judge`에 넣어 갈래를 본다
2. ARCHITECTURE 「불변 규칙」과 대조한다
3. 결과는 검증 세션이 `phases/ask/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 만들기 금지
- 쌓기만 하는 기록(`docs/`의 지난 설계 · 회고 · 다른 `phases/`)을 고치지 않는다
- `~/.claude` 아래를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다
- 실제 폴더를 지우는 명령으로 시험하지 않는다. `judge`에 글자만 넣는다
