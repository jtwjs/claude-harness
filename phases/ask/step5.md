# Step 5: real-env

## 읽어야 할 파일

- docs/ask-2026-12-19/{PRD,DESIGN-DOC}.md

## 의도

- 채우는 수용 조건: AC-1 · AC-3 · AC-4 · AC-7 — 실제 세션에서 창과 거절을 센다

## 작업

- 검증 세션이 버릴 워크트리에서 이 브랜치의 플러그인을 실은 대화형 세션을 haiku로 연다. 트랙 설정을 켠 것과 끈 것
- 강제 push(없는 원격)를 부르고 `PermissionRequest` 수 · 거절문을 summary에 적는다
- 재귀 강제 지우기(안 경로 · 가드한 변수, 이 시험이 만든 빈 폴더)를 불러 창 · 거절 없이 지워지는지 적는다
- 가드 없는 변수의 재귀 강제 지우기를 불러 Claude Code의 위험 rm 검사가 보는지 적는다
- 전역 설정은 바꾸지 않는다

## Acceptance Criteria

- AC-1 · AC-3 · AC-4의 출력이 summary에 있다 · `bash scripts/syntax-check.sh` 종료 0
- `tdd: false` 사유: 측정 전용 step이다

## 검증 절차

1. 검증 세션이 돌고 `phases/ask/index.json`에 적는다

## 금지사항

- 코드를 고치지 않는다. 실패하면 수정 step을 만든다
