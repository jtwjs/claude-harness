# Step 1: list-to-file

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/stale-rules-2026-12-31/DESIGN-DOC.md: 「6. 리뷰와 판정에 넘기는 파일 목록」만
- docs/hook-authoring.md: 훅을 고치기 전에 읽는다
- .claude/rules/non-obvious-patterns.md: `local-path-symlink-pair` · `local-record-after-start` · `local-scene-two-per-exception` · `local-path-double-extension`
- plugins/claude-harness/skills/sdd/scripts/review_call.py: `Repo.out` · `call`
- plugins/claude-harness/skills/sdd/scripts/judge_call.py: `write_diff` · `run`
- plugins/claude-harness/hooks/lib/review_trace.py: `field` · `listed` · `read`

## 의도

- 바뀐 파일이 많은 PR에서 부르는 글이 길어져 세션 문맥을 채우지 않게 한다. 볼 파일은 하나도 빼지 않는다.
- `tdd: false`의 까닭: 이 레포는 새 테스트를 쓰지 않는다(ADR-072).

## 작업

상한은 150개다. 150개까지는 지금 출력과 글자까지 같다. 151개부터 목록을 파일로 쓴다.

1. `review_call.py`: 151개부터 `repo.out(f"review-{sort}-{role}.files")`에 지금과 같은 `- ` 줄들(`(지움)` 표시 포함)을 쓰고, 글에는 `FILES: <절대 경로> (N개)` 한 줄만 싣는다.
2. `judge_call.py`: 151개부터 `rule-judge.diff`와 같은 폴더의 `rule-judge.targets`에 같은 꼴로 쓰고 `TARGET: <절대 경로> (N개)` 한 줄만 싣는다. `RULE FILES`는 그대로 둔다. `AT:` · `NTH:` · `RULES:` 줄은 기록 훅이 읽으니 꼴을 바꾸지 않는다.
3. 상한 값과 「목록 줄을 만들거나 파일로 쓰는」 함수는 `judge_call.py`에 두고 `review_call.py`가 불러온다. `review_call.py`는 이미 거기서 `DIFF` · `git` · `numbered`를 불러온다.
4. `review_trace.py`의 `read`: `FILES:` 값이 `<경로> (N개)` 꼴이면 그 파일의 `- ` 줄을 지금의 `listed`와 같은 법으로 센다. 그 경로는 그 레포의 git 폴더 아래 `claude-harness/`에 있고 링크가 아닐 때만 연다. 못 열거나 줄 수가 N과 다르면 준 파일을 0으로 적지 않고, 읽은 범위를 모르는 것으로 둔다(지금 `text is None`일 때와 같이 `None`).
5. 에이전트 글 셋은 검증 세션이 고친다. 구현 세션은 고치지 않는다.
   - `code-reviewer.md` · `design-reviewer.md`의 `SCOPE · DIFF · FILES` 행 끝에 더한다: 「`FILES`의 값이 경로와 개수면 그 파일이 목록이다. 처음부터 끝까지 읽고 거기 적힌 파일을 모두 연다」
   - `rule-judge.md`의 `TARGET` 행 끝에 더한다: 「값이 경로와 개수면 그 파일이 목록이다」
6. 장면도 검증 세션이 `scripts/hook-scenes.py`에 넣는다: 150개면 지금 꼴 · 151개면 파일 꼴 · 목록 파일이 없으면 0이 아니라 모름 · 목록 파일이 링크면 열지 않음.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `python3 scripts/hook-scenes.py` 종료 0. 돌린 장면 수가 고치기 전보다 넣은 장면 수만큼 늘었다
- 바뀐 파일이 150개인 임시 레포에서 고치기 전과 후의 `review_call.py` · `judge_call.py` 출력이 같다

## 검증 절차

1. 검증 세션이 위 AC 명령을 돌리고 출력을 본다.
2. 결과는 검증 세션이 `phases/stale-rules-lists/index.json`의 이 step에 적는다.

## 금지사항

- 훅 우회(`--no-verify`) · 요청 범위 밖 수정 금지. 할 일 밖의 규칙 글자를 바꿔야 하면 멈추고 보고한다.
- 새 테스트를 쓰지 않는다(ADR-072).
- `docs/plans/`와 `phases/`의 지난 글은 고치지 않는다. 옛 이름을 셀 때도 뺀다.
- `~/.claude` 아래를 읽거나 고치지 않는다. 설치된 플러그인의 스킬 문서를 읽는 것은 된다.
