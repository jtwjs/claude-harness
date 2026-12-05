# Step 6: review-fix-keyboard-scroll

## 읽어야 할 파일

- CLAUDE.md, docs/lrn-2026-12-06/{PRD,ARCHITECTURE,ADR}.md
- plugins/claude-harness/skills/explain/assets/learn-template.html (장 넘기기 `keydown` 처리, `main.stage`)
- plugins/claude-harness/skills/explain/references/learn-look.md 「한 장씩 넘기기」

## 의도

- 채우는 수용 조건: AC-7 쪽 읽기(긴 장을 끝까지 읽는다). PR 전 실제 키 입력으로 확인함: 몸통 스크롤을 잠그고 `main.stage`가 스크롤을 맡는데, `.stage`가 초점을 받지 않아 ↓ · ↑가 긴 장을 내리지 않는다(scrollTop 0 그대로). 사용자가 「고치고 머지」를 골랐다(2026-12-06, AI 추천 수용, 지휘 전달)

## 작업

- 바꿀 파일: `assets/learn-template.html`의 장 넘기기 `keydown` 처리(필요하면 `learn-look.md` 「한 장씩 넘기기」에 한 줄)
- 한 장씩 보기에서 ↓ · ↑를 누르면 `main.stage`가 위아래로 스크롤된다
  - 지금 막는 조건(전체 보기 · Alt/Ctrl/Meta · 입력 칸 · contentEditable)은 그대로 둔다
  - 전체 보기에서는 손대지 않는다(이미 페이지 스크롤이다)
  - 움직임 줄이기 설정이면 부드러운 스크롤을 쓰지 않는다
- ← · → · Space · PageDown · PageUp · Home · End 동작은 바꾸지 않는다
- `.stage`가 없는 문서에서도 오류가 나지 않는다(AC-11)

## Acceptance Criteria

- `.claude/harness.json`의 `verify.typecheck`: 없음
- `verify."$step".test` 통과 — 검증 세션이 `bash hooks/test.sh --since <이 step 기준 sha>`로 판정한다
- `<script>` 안 `node --check` 통과
- 검증 세션이 채운 예시 HTML을 창 높이 600으로 열고, 긴 장에서 초점 없이 실제 키 입력(DevTools 입력 경로) ↓를 세 번 누르면 `.stage` scrollTop이 0보다 커지고, ↑로 다시 줄어든다
- 검증 세션이 퀴즈 · 결과 줄 · 지도 · 도착 표를 뺀 문서에서 콘솔 오류 0을 다시 본다
- tdd false 이유: 틀 JS 테스트는 PRD 「하지 않을 것」(트랙 결정)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. 타입 검사 · 린트 · 빌드는 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/lrn-2026-12-06/ARCHITECTURE.md` 불변 규칙.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/lrn/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 step만의 멈춤 조건: 🟢 남은 지적(두 번 실행 막기 · Shift+Space · 인코딩 id · `.grow` 흐림)은 고치지 않는다
