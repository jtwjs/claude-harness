# Step 8: version-only-three-places

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/doctor-2026-12-25/PRD.md: 「수용 조건」의 AC-2 · AC-3
- plugins/claude-harness/skills/sdd/scripts/tests_unchanged.py

## 의도

- 채우는 수용 조건: AC-3 — 검증 리뷰의 제안에서 나온 고침. 파일 머리 글이 말하는 범위(커밋 · 스테이징 · 작업 폴더)와 `only_version_changed`가 견주는 범위를 맞춘다
- `tdd: false` — 이 레포에는 새 테스트를 쓰지 않는다(ADR-072).

## 작업

- `only_version_changed`가 넘긴 커밋의 내용을 세 곳과 견준다: 지금 머리 커밋(`HEAD:<경로>`) · 스테이징(`:<경로>`) · 작업 폴더. 셋이 모두 `harness.version` 말고 같을 때만 `True`다.
- 한 곳이라도 못 읽거나 없으면 `False`다. 함수의 이름과 인자는 그대로 둔다. docstring을 맞춘다.
- `main`이 바뀐 목록을 구하는 법은 바꾸지 않는다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0 (`verify.test`)
- 버전만 바뀐 세 경우(작업 폴더만 · 스테이징까지 · 커밋까지)는 종료 0이다
- 세 곳 가운데 하나라도 다른 칸이 바뀌어 있고 작업 폴더가 바뀐 목록에 드는 경우는 종료 1이다

## 검증 절차

1. 검증 세션이 임시 레포에서 위 경우를 고치기 전 스크립트와 나란히 돌린다.
2. 결과는 검증 세션이 `phases/doctor-blocks/index.json`에 적는다.

## 금지사항

- 이 파일 말고 다른 코드를 고치지 않는다. 테스트 파일 · `.claude/harness.json` 수정 금지.
- 커밋 메시지와 주석에는 무엇을 견주는지만 적는다.
