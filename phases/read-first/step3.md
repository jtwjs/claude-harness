# Step 3: run-acceptance

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/read-first-2027-01-01/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」
- docs/plans/read-first-2027-01-01/ARCHITECTURE.md: 「불변 규칙」 · 「코드 지도」
- .claude/rules/non-obvious-patterns.md: local-docs-old-path-in-plugin, local-docs-report-frame-same-pr, local-git-no-private-lines. 첫 파일을 쓰기 전에 읽는다

## 의도

- 채우는 수용 조건: AC-1 ~ AC-7. 바뀐 글과 지금 스크립트를 실제로 돌려 본다

## 작업

검증 세션이 원격 없는 임시 복제본에서 돌리고, 명령과 결과를 `summary`에 적는다.

- AC-1: 새 꼴 설계서로 칸 순서 검사. 칸 하나를 뺀 것도
- AC-2: 새 꼴 설계서로 기준선 검사 · 복사 · 지문 · 관문. PRD에 접기 태그가 없는지
- AC-3: 옛 꼴 설계서로 같은 넷. 고치기 전 플러그인이 낸 PRD와 글자를 견준다
- AC-4: 구조로 더 나은 안을 까닭 없이 버린 설계서와, 까닭을 쓴 같은 설계서를 새 글의 `design-reviewer`에 한 번씩 넣는다. 못 잡으면 글을 더하지 않고 지휘에 알린다
- AC-5: 새 맥락 에이전트가 새 글과 본보기의 재료로 설계서를 쓴다. 같은 셈법으로 세고, 1440×900으로 첫 화면을 찍는다. 본보기와 그 결과는 커밋하지 않는다
- AC-6: step 1의 명령
- AC-7: 이번 설계서로 `design` 카드의 작업 요약을 쓰고 기준선의 할 일 글과 견준다

## Acceptance Criteria

- 일곱 모두 실행한 명령과 결과가 `summary`에 있다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 검사 · 스크립트 · 훅의 코드를 고치지 않는다. 고쳐야 할 것 같으면 멈추고 알린다.
- 적힌 새 글자를 다듬지 않는다. 이상하면 멈추고 알린다.
