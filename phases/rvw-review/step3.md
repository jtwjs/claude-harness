# Step 3: merge-gate

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/rvw-2026-12-20/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-7, AC-8, AC-14, AC-16, AC-17, AC-20, AC-22, AC-23, AC-26
- docs/plans/rvw-2026-12-20/ARCHITECTURE.md: 「불변 규칙」의 R-1 ~ R-4 · 「상세 설계」의 설정 `review`
- docs/plans/rvw-2026-12-20/ADR.md: `check-per-kind` · `verify-paths` · `doc-paths`
- docs/hook-authoring.md
- plugins/claude-harness/hooks/lib/pr_merge_ok.py
- plugins/claude-harness/hooks/block-dangerous-bash.sh 134-146
- plugins/claude-harness/hooks/lib/review_kind.py(step 1)

## 의도

- 채우는 수용 조건: AC-7, AC-8, AC-14, AC-16, AC-17, AC-20, AC-22, AC-23, AC-26 — 머지 가드가 종류에 맞는 체크를 본다

## 작업

- `tdd: false` 사유: 이 레포는 새 테스트를 쓰지 않는다(ADR-072(훅 · 규칙 재설계 때까지 테스트를 걷어 낸다)). 장면 실행은 step 8이 한다
- 바꿀 파일: `plugins/claude-harness/hooks/lib/pr_merge_ok.py` · `plugins/claude-harness/hooks/block-dangerous-bash.sh`
- 파일 목록을 patch까지 받는다. 줄마다 JSON 하나(`filename` · `previous_filename` · `patch`)로 받아, 탭이나 줄바꿈이 든 글이 섞이지 않게 한다. 개수 대조는 그대로다
- `review_check_off`를 설정 전체를 읽는 함수로 바꾼다. 응답이 HTTP 404면 파일이 없는 것이고, 그 밖의 실패 · 시간 초과 · 깨진 글은 못 읽은 것이다
- `needs`가 낸 체크마다 머리 커밋의 커밋 상태를 본다. 없으면 `리뷰 체크 없음: <이름>`과 부를 리뷰어를, 성공이 아니면 설명을 이유로 낸다. `code-review-verify`가 없으면 이유는 `검증 리뷰 없음`으로 시작한다. `notes`가 있으면 이유 끝에 붙인다. 빠진 체크가 여럿이면 한 줄에 모두 적는다
- `code-review-verify`가 성공이어도 설명이 `검증이 이 커밋에서 돌았다`와 같지 않으면 이어 적은 것으로 본다. 그때는 PR의 기준 브랜치가 레포의 기본 브랜치일 때만 인정한다. 기본 브랜치는 이어 적은 것일 때만 GitHub에 묻는다. 못 읽으면 인정하지 않는다. 이유는 `검증 리뷰 없음 — 이어 적은 체크는 기본 브랜치로 가는 PR에서만 본다`다
- 필요 없는 리뷰 체크는 실패여도 무시하고 CI 체크로도 세지 않는다. 이름이 같아도 체크 런이면 지금처럼 CI 체크다
- 규칙 파일 · Risk · 「사람이 볼 것」 · CI 조건과 그 차례는 바꾸지 않는다. 머리 주석의 조건 5를 새 조건으로 고친다
- `block-dangerous-bash.sh`: 직접 올리기를 막는 글자에 `doc-review`를 더한다. 다른 패턴은 바꾸지 않는다. 그 아래 주석의 조건 이름을 맞춘다. 막는 글의 리뷰어 이름을 종류에 맞게 고친다
- 셸의 `$(...)` 안에서는 `case`를 쓰지 않는다(macOS bash 3.2)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. `verify.typecheck`와 `verify.build`는 비어 있다)
- 가짜 `gh`로 AC-7의 네 응답과 AC-26의 두 응답을 돌린 출력과, AC-20의 막히는 명령 · 통과하는 명령의 종료 코드를 끝 메시지에 적는다. 머지 명령 글자가 든 긴 입력은 파일로 넘긴다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `verify.test`와 판정 스크립트를 돌리지 않는다. 자기가 만든 스크립트를 임시 폴더에서 손으로 돌려 보는 것은 된다.
2. ARCHITECTURE 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/rvw-review/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 새 테스트 파일 추가 금지.
- 루트 `CLAUDE.md`와 `.claude/rules/`는 고치지 않는다. `CLAUDE.md`는 사용자가 검증 세션에 직접 말한 뒤 검증 세션이 고친다.
- 다른 트랙의 파일(`hooks/hypothesis-gate.sh` · `hooks/lib/ledger.py`)과 버전 파일은 고치지 않는다.
- 쌓기만 하는 기록(`docs/absorb-log.md` · `.claude/observations.md` · `docs/plans/` · `phases/`)은 이름을 바꿀 때도 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서는 예외다.
- 공개 레포다. 사람 이름 · 회사 식별자 · 실제 컴퓨터 경로를 쓰지 않는다.
- 훅에 거절당하면 거절문에 있는 꼴로 한 번만 다시 부르고, 또 거절당하면 멈추고 검증 세션에 알린다.
