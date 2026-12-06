# Step 7: brief-role-line

## 읽어야 할 파일

- docs/opn-2026-12-06/ADR.md(ADR-043 결정 7)
- plugins/claude-harness/templates/.claude/references/track-brief.md 표의 「세션 역할」 행

## 의도

- 채우는 수용 조건: AC-7 — 리뷰 2회차 🟡. 지시문 틀은 「검증 세션이 같은 지시문을 「세션 역할: 구현」으로 바꿔 구현 세션에 넘긴다」인데, `sdd` 「구현 세션 열기」는 본문을 고쳐 쓰지 않고 같은 파일 경로로 「…구현으로 실행」을 넘긴다. 이 트랙이 만든 어긋남이라 같은 PR에서 닫는다(소유 경로 밖 한 줄, 지휘 승인 §6, 2026-12-06)

## 작업

1. `track-brief.md` 「세션 역할」 행의 문장 「검증 세션이 같은 지시문을 「세션 역할: 구현」으로 바꿔 구현 세션에 넘긴다.」 하나만 「검증 세션은 같은 파일 경로로 「세션 역할: 구현으로 실행」을 넘긴다. 첫 입력의 역할이 이 칸보다 앞선다(하네스 레포 ADR-043 결정 7).」로 바꾼다
2. 같은 행의 다른 문장 · 같은 파일의 다른 칸은 고치지 않는다

## Acceptance Criteria

- `verify."$step".test` 통과(문서 묶음) — 검증 세션이 판정한다
- tdd: false 이유: 템플릿 한 문장만 바뀐다
- 글 확인: `grep -n '세션 역할' plugins/claude-harness/templates/.claude/references/track-brief.md`에 새 문장이 있고 옛 문장이 없다 · `git diff`가 그 한 줄뿐이다

## 금지사항

- 테스트 파일 수정 금지. 그 한 문장 밖 수정 금지(지휘 승인 범위)
- 파일은 Edit로 고친다. 셸 heredoc을 쓰지 않는다
