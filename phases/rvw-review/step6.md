# Step 6: review-procedure

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/rvw-2026-12-20/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-1, AC-3, AC-9
- docs/plans/rvw-2026-12-20/ARCHITECTURE.md: 「계층 배치와 각 층의 책임」의 절차 · 기준 줄
- docs/plans/rvw-2026-12-20/ADR.md: `criteria-home` · `verify-after-fix`
- docs/plans/rvw-2026-12-20/line-map.md: `skills/sdd-review/SKILL.md` · `skills/sdd/references/review.md` · 「머지 조건을 적은 글」 · 「소유 경로 밖」 표
- plugins/claude-harness/skills/sdd-review/SKILL.md
- plugins/claude-harness/skills/sdd/references/review.md
- plugins/claude-harness/docs/principles/write-for-agents.md

## 의도

- 채우는 수용 조건: AC-1, AC-3, AC-9 — 절차를 한 파일로 모으고 옛 스킬을 지운다

## 작업

- `tdd: false` 사유: 이 레포는 새 테스트를 쓰지 않는다(ADR-072(훅 · 규칙 재설계 때까지 테스트를 걷어 낸다)). 장면 실행은 step 8이 한다
- `plugins/claude-harness/skills/sdd/references/review.md`: 절을 「규칙 판정」 · 「변경 종류」 · 「체크리스트」 · 「결과」 · 「회차 기록」 · 「새 세션 리뷰」 · 「회차」로 둔다. 옮기는 줄은 줄 지도를 따르고 뜻을 바꾸지 않는다
- 「새 세션 리뷰」: `review_call.py`를 돌리고, 나온 글 뒤에 `INTENT` · `CHECKED` · `DECIDED`를 붙여 그 에이전트에 준다. 나온 값 줄은 고치지 않는다. 첫 리뷰가 끝나면 스크립트를 다시 돌린다. 「부르지 않는다」가 나올 때까지 되풀이한다. 종료 2면 부르지 않고 오류를 보고에 적는다
- 두 모드(나눔 · 하나)가 같은 규칙을 쓴다. 부를 때 fork하지 않는다. 머지 조건이 걸린 마지막 리뷰는 push 뒤 PR 머리에서 부른다
- 「회차」: 첫 리뷰와 검증을 따로 세고 각각 3회까지다. 고친 커밋 뒤에 무엇이 도는지는 PRD 「상황별 동작」을 따른다. 바뀐 파일이 0개라 안 센 실행은 그 횟수를 PR 본문 「리뷰 결과」에 적는다
- 「회차」에 `--human-ok`의 조건을 쓴다: 사용자가 한 번 더 보라고 답한 때만 붙인다. 에이전트가 스스로 붙이지 않는다. 쓴 횟수와 까닭을 PR 본문 「리뷰 결과」에 적는다
- 「새 세션 리뷰」에 둘을 더한다. 끝 훅이 체크를 올리지 못했다고 알리면 push한 뒤 스크립트를 한 번 더 돌린다. 또 못 올리면 다시 부르지 않고 오류를 보고에 적는다. `--verify`는 사용자가 검증을 시킨 때만 붙인다
- `plugins/claude-harness/skills/sdd-review/`를 지운다
- 옛 이름을 부르는 글을 모두 고친다. 줄 지도의 두 표에 더해 이 파일들이 있다: `skills/sdd/SKILL.md` 16 · 61, `skills/sdd/references/design.md` 169 · 205 · 221, `flow.md`, `reflect.md` 26, `ship.md` 9, `skills/sdd-plan/SKILL.md` 96, `skills/pr-write/references/body-template.md` 125, `docs/principles/write-for-agents.md` 21, `templates/.claude/references/track-brief.md`, `tracks.md`, `README.md`, `evals/trigger/README.md`. 고치기 전에 `git grep -n sdd-review`로 다시 센다
- `README.md`와 `evals/`는 옛 이름을 부르는 줄만 고친다. 루트 `CLAUDE.md` 11은 남긴다
- 머지 조건을 적은 글을 새 조건에 맞춘다: 「새 맥락 `code-reviewer` 실행」 → 「변경 종류에 맞는 새 세션 리뷰 실행」. 고친 뒤 `grep -rnE '규칙 파일 변경 0|규칙 diff 없음|CI 통과' plugins/claude-harness/`로 줄마다 본다
- `pr-write` 68의 「세션 하나 작업」 줄은 새 규칙에서 조건이 같아지니 종류에 맞는 리뷰로 고친다
- `comment-hunter` · `test-writer` · `feature-builder`의 이름은 지킨다
- 원문을 옮길 자리와 다른 글이 이 파일의 절 이름을 부르는 자리를 같이 맞춘다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. `verify.typecheck`와 `verify.build`는 비어 있다)
- `git grep -n sdd-review -- ':!docs/absorb-log.md' ':!.claude/observations.md' ':!docs/plans' ':!phases' ':!CLAUDE.md'`가 0줄이다
- `git grep -nE "references/review\.md|review-criteria\.md" plugins/claude-harness`가 부르는 절 이름이 실제로 있다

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
