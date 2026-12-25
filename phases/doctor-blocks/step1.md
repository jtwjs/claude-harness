# Step 1: version-only-unchanged

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/doctor-2026-12-25/PRD.md: 「무엇을」 · 「수용 조건」의 AC-2 · AC-3
- docs/plans/doctor-2026-12-25/ARCHITECTURE.md: 「불변 규칙」의 R-10 · R-12 · 「상세 설계」의 「무변경 판정」
- plugins/claude-harness/skills/sdd/scripts/tests_unchanged.py
- plugins/claude-harness/skills/sdd/references/implement.md: 83번째 줄

## 의도

- 채우는 수용 조건: AC-2 · AC-3 — 버전만 올린 PR이 무변경 판정에서 실패하지 않게 한다
- `tdd: false` — 이 레포에는 새 테스트를 쓰지 않는다(ADR-072).

## 작업

- `tests_unchanged.py`에 함수를 하나 더한다: `only_version_changed(root, sha, path) -> bool`.
  - 넘긴 커밋의 내용(`git show <sha>:<path>`)과 지금 작업 폴더의 내용을 JSON으로 읽는다. 두 쪽에서 `harness` 객체의 `version`만 빼고 나머지가 같으면 `True`다.
  - 한쪽을 못 읽음 · JSON이 아님 · 맨 위가 객체가 아님 · 파일이 없음 · 링크임이면 `False`다. 예외를 밖으로 내지 않는다.
- `main`에서 `WATCH`의 파일이 바뀐 목록에 있으면 이 함수로 거른다. `True`인 파일만 뺀다. 테스트 파일 판정은 그대로 둔다.
- 파일 머리 글의 「보는 범위」에 이 예외를 한 줄로 적는다.
- `implement.md` 83번째 줄의 뒷문장을 바꾼다.
  - 지금: 테스트 커밋 뒤에 `.claude/harness.json`이 바뀌면 `tests_unchanged.py`가 종료 1을 낸다
  - 바꾼 뒤: 테스트 커밋 뒤에 `.claude/harness.json`에서 `harness.version` 값 말고 다른 것이 바뀌면 `tests_unchanged.py`가 종료 1을 낸다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0 (`verify.test`)
- 임시 레포에서 버전 값만 바꾼 뒤 `python3 plugins/claude-harness/skills/sdd/scripts/tests_unchanged.py <sha>` 종료 0
- 임시 레포에서 버전 값과 `verify` 칸을 같이 바꾸면 종료 1이고 출력에 `.claude/harness.json`이 있다
- 임시 레포에서 파일을 깨진 JSON으로 바꾸거나, 지우거나, `harness` 칸을 지우면 종료 1이다
- 버전 값과 테스트 파일이 같이 바뀌면 종료 1이고 출력에 테스트 파일만 있다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 판정 스크립트와 `scripts/hook-scenes.py`를 돌리지 않는다. `bash scripts/syntax-check.sh`와, 고친 파일을 임시 폴더에서 한두 번 불러 보는 것은 해도 된다.
2. 검증 세션이 ARCHITECTURE.md 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/doctor-blocks/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 · `.claude/harness.json` 수정 금지. 버전 파일 셋은 검증 세션이 마지막에 올린다.
- 쌓기만 하는 기록(`docs/plans/` · ADR 본문 · `phases/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서는 예외다.
- 가드를 비켜 가는 꼴을 찾으면 코드 주석 · 커밋 메시지에 쓰지 않는다. 검증 세션에 메시지로 보낸다.
