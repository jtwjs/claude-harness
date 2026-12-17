# Step 4: real-env

## 읽어야 할 파일

- docs/cin-2026-12-17/{PRD,ARCHITECTURE,ADR}.md
- `plugins/claude-harness/hooks/lib/review_status.py`(지적 · 결과 줄 읽기)
- `plugins/claude-harness/docs/learning-level.md` 「입구 카드」(step 2 결과)

## 의도

- 채우는 수용 조건: AC-3의 실제 꼴 확인(「카드 재료」 칸이 끝 훅의 지적 세기를 바꾸지 않는다). AC-4(실제 카드 보내기)는 ⑤ 마무리에서 한다 — PR 번호가 그때 생긴다
- `kind: "measure"`: 검증 세션이 돈다. 구현 세션에 넘기지 않는다

## 작업

- 설치본 에이전트는 0.78.0이라 「카드 재료」 칸이 실제 리뷰 보고에 나오지 않는다. 그래서 끝 훅에 가린 샘플 보고를 흘려 본다:
  1. 스크래치에 가린 샘플 보고 둘을 만든다. 둘 다 지적 줄 `- [0000000-1] 🟡 a.py:3 — …` 하나와 결과 줄 `REVIEW-RESULT <0 40자> resolved=-`을 갖는다. 하나는 그 사이에 step 2 꼴의 「카드 재료」 칸(두 줄)을 넣는다
  2. `review_status.py`의 지적 · 결과 줄 읽는 함수를 두 샘플에 불러(gh는 부르지 않게 함수만 import 하거나 `gh`를 가짜로 둔 PATH) 지적 수 · 등급 · 결과 커밋이 둘이 같은지 본다
- 실행한 명령과 출력 끝 줄을 `summary`에 남긴다. 다르면 수정 step을 만든다

## Acceptance Criteria

- 두 샘플의 지적 목록이 같다(번호 · 등급) — 출력으로 보인다
- 실제 `gh` · 실제 저장소 · 레포 밖 파일에 쓰지 않는다

## 금지사항

- 실제 `~/.claude` · 실제 커밋 상태(`gh api statuses`)를 건드리지 않는다
- 테스트 파일 · 플러그인 글을 고치지 않는다(측정만)
