# Step 3: sdd-side-text

## 읽어야 할 파일

- docs/hgf-2026-12-10/{PRD,ADR}.md
- docs/desk-hypothesis-gate-2026-11-12/SDD-SIDE.md — 「줄 형식」 · 「판정 기준」 표

## 의도

- 채우는 수용 조건: AC-7 — 칸 정의 정본을 코드와 맞춘다

## 작업

- 「판정 기준」 diff 행을 「hyp=true면 gate 값과 상관없이 easy · mid · hard 중 하나, hyp=false면 null」로 고친다
- 「줄 형식」에 선택 칸 `src` 한 줄(값 `inbox`, plannotator 답 줄에만, 없으면 사람이 친 프롬프트, ADR-053)
- 「지휘 자리는 기록만, 재요구 없음」 한 줄(이슈 #17, 사용자 2026-12-10)
- tdd: false — 글만 바뀌고 실행할 동작이 없다

## Acceptance Criteria

- `bash hooks/test.sh --since {since}` 통과(검증 세션)
- 검증 세션이 세 줄이 있는지 읽고 확인한다

## 검증 절차

1. 하나 모드: 같은 세션이 고치고 읽어 확인한다
2. 결과를 `phases/hgf/index.json`에 적는다

## 금지사항

- 요청 범위 밖 수정 금지. SDD-SIDE의 다른 결정 행은 고치지 않는다
- `~/.claude` 아래를 읽지 않는다
