# Step 6: review-fix-2

PR-1 새 맥락 리뷰 2회차(머리 3833bff) 🟡 2와 🟢 하나를 고친다. 앞 지적(a5cfc14-1 · a5cfc14-2)은 고쳐진 것으로 확인됐다.

## 읽어야 할 파일

- CLAUDE.md, docs/mrg-2026-12-18/ADR.md 결정 8, docs/mrg-2026-12-18/PRD.md AC-13
- 고칠 파일: `plugins/claude-harness/hooks/lib/paths.py`(`private_list`) · `plugins/claude-harness/hooks/lib/identifier_check.py`(`is_outgoing` 근처)
- 이 step의 테스트(검증 세션이 커밋한다, 고치지 않는다): `hooks/tests/paths-contract.sh` `paths-private-list-unreadable-exit2`(키 빠진 계약 넷을 더함) · `hooks/tests/identifier-check.sh` `idc-contract-unreadable-blocks-outgoing-only`(gh PR 입력을 더함)

## 의도

- 계약이 JSON으로 읽혀도 목록 자리를 풀 키가 없거나 비면 「못 읽음」과 같은 갈래다. 빠진 키가 「목록 없음」(종료 0 · 빈 출력)으로 풀리면 검사가 조용히 꺼진다(리뷰 🟡 3833bff-1, ADR-071 결정 8)
- 내보내는지 가르는 판정이 검사 판정과 갈라지지 않게 한다(리뷰 🟡 3833bff-2의 뒤쪽 · 🟢)

## 작업

- `paths.py` `private_list`: `local`이 객체가 아니거나, `local.dir` · `local.privatePatterns`가 없거나 빈 문자열이면 `ContractUnreadable`(→ `private-list` 종료 2 · 출력 없음 · 「paths: 계약 파일을 못 읽음 (…)」 한 줄). `local.legacyDir`는 없어도 된다(사본 정리 PR에서 지울 키다). 있으면 지금처럼 문자열이어야 한다
- `identifier_check.py`: `is_outgoing`과 검사 쪽이 똑같이 가진 안전망 한 줄(`{"git","push"} <= raw or …gh…` 꼴)을 함수 하나로 묶어 두 곳이 같이 부른다. 판정 결과는 바꾸지 않는다
- 막을 때 알림에 계약을 못 읽은 이유(paths.py의 오류 줄)를 붙이지 않는다. 그 줄에는 계약 파일 경로(홈 절대 경로일 수 있다)가 들 수 있어서다 — 리뷰 🟢를 받지 않은 이유
- CRITICAL: 표준 라이브러리만. 알림에 목록 낱말 원문 · 홈 절대 경로를 쓰지 않는다. 플러그인 파일의 ADR 번호는 「하네스 레포 ADR-NNN」

## Acceptance Criteria

- `verify."$step".test` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: `paths-private-list-unreadable-exit2`(`privatePatterns` 빈 문자열)
  - 비정상 입력: `paths-private-list-unreadable-exit2`(`local` 없음 · `dir` 없음 · `privatePatterns` 없음)
  - 실패 경로: `idc-contract-unreadable-blocks-outgoing-only`(gh PR도 막힘 — 지금도 통과, gh 반쪽 회귀를 지킨다)
  - 상태 전이: 해당 없음: 이 step은 상태를 바꾸지 않는다
  - 동시성: 해당 없음: 읽기만 한다
- 본 동작: 해당 없음(고침 step)

## 검증 절차

1. 검증 세션이 판정 스크립트 둘을 돈다. 구현 세션은 테스트를 돌리지 않는다.
2. 아키텍처 대조 — 정상 계약에서 막지 않은 호출의 python 띄우기 수가 그대로다.
3. 결과는 검증 세션이 `phases/mrgi-paths/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/` · `docs/changes/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)와 `~/.config/` 아래 실제 목록 파일을 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다.
