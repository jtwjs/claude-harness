# Step 2: review-status-hook

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/rvw-2026-12-20/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-13, AC-18, AC-19, AC-21, AC-22
- docs/plans/rvw-2026-12-20/ARCHITECTURE.md: 「불변 규칙」의 R-1 ~ R-6, R-9 · 「상세 설계」의 「끝 훅의 기록」과 「이어 적기의 순서」
- docs/plans/rvw-2026-12-20/ADR.md: `check-per-kind` · `second-review` · `verify-after-fix`
- docs/hook-authoring.md
- plugins/claude-harness/hooks/lib/review_status.py
- plugins/claude-harness/hooks/hooks.json의 `SubagentStop`
- plugins/claude-harness/hooks/lib/review_kind.py(step 1)

## 의도

- 채우는 수용 조건: AC-13, AC-18, AC-19, AC-21, AC-22 — 끝 훅이 종류와 역할에 맞는 체크를 올린다

## 작업

- `tdd: false` 사유: 이 레포는 새 테스트를 쓰지 않는다(ADR-072(훅 · 규칙 재설계 때까지 테스트를 걷어 낸다)). 장면 실행은 step 8이 한다
- 바꿀 파일: `plugins/claude-harness/hooks/lib/review_status.py` · `plugins/claude-harness/hooks/hooks.json`
- `hooks.json`: `design-reviewer` 매처를 하나 더 둔다(`^claude-harness:design-reviewer$`). 한 매처에 `|`를 쓰지 않는다. 부르는 명령은 같다
- 보고의 역할 줄은 줄 머리의 `ROLE: 첫 리뷰` 또는 `ROLE: 검증`이다. 없으면 첫 리뷰다. 결과 줄 · 번호 꼴은 그대로 읽는다
- `design-reviewer`: 결과 줄이 없으면 아무것도 하지 않는다(gh 0번). 있으면 `claude-doc-review.json`에 적고 `doc-review`를 올린다
- `code-reviewer` 첫 리뷰: 지금 동작 그대로 `code-review`를 올린다. 그 뒤 이어 적기를 본다
- `code-reviewer` 검증: 남은 지적을 고쳐 적은 뒤 `code-review`를 다시 올리고 `code-review-verify`를 성공으로 올린다. 브랜치 기록의 `verified`를 이 커밋으로 바꾼다. 결과 줄이 없으면 `code-review`에 실패만 올린다
- 검증의 새 지적 번호가 이미 열린 번호나 `resolved`에 든 번호와 같고 글이 다르면, 같은 커밋 접두의 다음 빈 번호를 붙인다. 하나도 버리지 않는다
- 첫 리뷰의 보고에서는 `resolved`에 든 번호를 본문이 다시 말해도 새 지적으로 세지 않는다(지금 동작)
- 검증이 `resolved`에 넣은 🔴는 번호의 커밋과 상관없이 「확인 필요」로 내려 남기고, 글 앞에 `검증이 반박함 · 원래 🔴`를 붙인다. 이미 내린 것은 검증이 닫지 못하고 첫 역할만 닫는다. 🟡와 「확인 필요」는 지운다
- `reviews`의 한 줄에 `role`을 더한다. `verified`와 `role`이 없는 옛 기록도 읽는다
- 보고 원문을 git 공용 폴더의 `claude-harness/review-<code|doc>-<first|verify>-<브랜치를 파일 이름으로 바꾼 글>.md`에 적는다. 첫 줄은 `<브랜치> <커밋 40자>`다. 끝 훅과 부르는 스크립트가 같은 이름을 쓰게, 이름을 만드는 함수를 이 파일에 둔다
- 이어 적기: `verified`가 있고 리뷰한 커밋과 다를 때만 본다. `verified`가 조상인지는 `git merge-base --is-ancestor`로 본다. 바뀐 파일은 `git -c core.quotePath=false diff --no-renames --name-only -z`로 받는다. 설정은 `git show origin/HEAD:.claude/harness.json`으로 읽는다. `origin/HEAD`가 없으면 못 읽은 것이고, 브랜치는 있는데 파일이 없으면 설정이 없는 것이다. `needs`가 검증이 필요 없다고 하면 올리고, 오류나 모름이면 올리지 않는다. 설명은 `이어 적음: 검증은 <7자>에서 돌았다`다
- 실제로 돈 검증의 `code-review-verify` 설명은 `검증이 이 커밋에서 돌았다`다. 이 글과 이어 적은 글의 앞머리는 `review_kind.py`의 상수로 둔다. 가드가 같은 상수로 가른다
- patch가 필요하면 파일마다 `git diff`로 받는다
- GitHub는 상태 설명의 이모지를 거절한다. 설명은 글로만 쓴다
- 올리기가 실패하면 지금처럼 `systemMessage` 한 줄이다. 어떤 경우에도 종료 0이다
- 머리 주석의 틀리는 방향은 「더 막기」다. 모르면 체크를 올리지 않는다. 고치는 줄에 걸린 작성 기준만 맞춘다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. `verify.typecheck`와 `verify.build`는 비어 있다)
- 가짜 `gh`를 `PATH` 앞에 두고 AC-19 · AC-21을 한 번씩 돌린 명령과 출력을 끝 메시지에 적는다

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
