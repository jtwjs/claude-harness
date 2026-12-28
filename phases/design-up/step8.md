# Step 8: real-run

실제로 돌려 보기

## 읽어야 할 파일

- CLAUDE.md · .claude/rules/non-obvious-patterns.md
- docs/plans/design-up-2026-12-28/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-1 ~ 20
- docs/plans/design-up-2026-12-28/ARCHITECTURE.md: 「불변 규칙」의 R-1 ~ R-6 · 「코드 지도」 · 「상세 설계」

## 의도

- 채우는 수용 조건: AC-1 ~ 20

## 작업

- 증거 검사를 임시 레포에서 장면마다 돌려 출력과 종료 코드를 남긴다
- 넘침을 재는 식을 브라우저에서 잰다: 안 넘침 · 페이지가 넘침 · 표만 제 안에서 밀림 · 폭이 소수인 화면
- 고친 글마다 새 맥락 에이전트가 실제 대상 하나에 그대로 해 본다
- 평소 읽는 세 글의 크기를 `wc -c`로 다시 잰다. 28,023을 넘으면 까닭을 적는다
- `tdd: false` 사유: ADR-072(플러그인에 테스트를 새로 쓰지 않는다)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 결과를 summary에 적는다. 실패하면 수정 step을 만든다

## 금지사항

- hook 우회 · 요청 범위 밖 수정 금지. 소유 경로 밖은 허락받은 두 줄뿐이다
- 공개 레포에 사람 이름 · 개인 프로젝트 이름 · 고른 까닭의 출처를 쓰지 않는다
- `~/.claude` 아래를 읽지 않는다. 스킬이 시키는 플러그인 문서는 예외다
