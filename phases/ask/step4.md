# Step 4: drop-recursive-force

## 읽어야 할 파일

- CLAUDE.md · docs/hook-authoring.md · docs/ask-2026-12-19/{PRD,ARCHITECTURE,ADR}.md
- plugins/claude-harness/hooks/deny-patterns.yaml · evals/README.md

## 의도

- 채우는 수용 조건: AC-1 — 작업 폴더 안 재귀 강제 지우기가 거절 없이 돈다

## 작업

- `deny-patterns.yaml`에서 `rm-recursive-force` 항목(주석 · 패턴 · 제목 · 이유)을 통째로 뺀다
- `rm-rf-root-home`의 패턴은 바꾸지 않는다. 주석에서 뺀 항목을 가리키는 문장만 고친다
- 뺀 항목을 가리키는 다른 글을 고친다: `evals/README.md`의 「에이전트의 재귀 강제 삭제는 위험 명령 훅이 막는다」. `git grep`으로 남은 곳을 한 번 더 본다
- 지난 설계 · 회고 · 변경 기록은 고치지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `tdd: false` 사유: 이 레포는 테스트를 쓰지 않는다(ADR-072)

## 검증 절차

1. 검증 세션이 훅에 입력 JSON을 넣어 종료 코드를 본다
2. 결과는 검증 세션이 `phases/ask/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 만들기 금지
- 실제 폴더를 지우는 명령으로 시험하지 않는다. 훅에 입력 글자만 넣는다
