# Step 9: review-fix-2

`tdd: false`(사유: 하네스 레포 ADR-072. 이 레포는 새 테스트 파일을 쓰지 않는다. 동작은 장면 모음으로 본다).

## 읽어야 할 파일

- plugins/claude-harness/skills/conductor/references/seat.md: `handoff-take`가 든 줄과 그 아래 들여 쓴 목록
- plugins/claude-harness/docs/principles/ask-questions.md: 이유가 없을 때 적는 말

## 의도

- 글 시험 2회차에 다시 나온 빈칸 셋과 새로 나온 어긋남 하나를 고친다. 고치기로 한 것은 지휘다(2026-12-30). 글로 고치는 것은 이번이 마지막이다

## 작업

`seat.md`의 그 묶음 안에서만 고친다. 새 줄을 늘리기보다 있는 줄에 넣는다.

- 「판정 틀림」에서 고칠 것은 훅이 아니라 관측의 판정이다. 선택지는 「관측 에이전트의 글을 고친다(하네스 레포)」와 「그냥 둔다」다
- 고칠 레포를 모르면 `add 부탁`에 `--seat`를 붙인다
- 「꼴이 다른 줄 N」은 도구와 하네스 가운데 어느 쪽이 틀렸는지 모르면 `add 부탁 --seat`로 적는다
- 사용자가 추천대로 고르고 까닭을 말하지 않았으면 「AI 추천 수용」이라고 적는다. 추천과 다르게 고르고 까닭을 말하지 않았을 때만 「까닭 없음」이다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과 — 검증 세션이 판정한다
- `seat.md`에서 `handoff-take` 묶음 밖의 줄은 바뀌지 않는다
- id가 `hnd-`로 시작하는 장면이 모두 맞는다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다.
2. 단언이 수용 조건의 Then 문장을 그대로 보는지 읽고, `docs/plans/plugin-observe-2026-12-29/ARCHITECTURE.md`의 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/handoff-take/index.json`의 이 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정**(`dotfiles/tests/` · `kits/`) 금지. 새 테스트 파일을 만들지 않는다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)와 `~/.config/claude-harness`(실제 기록)를 읽거나 쓰지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 설치된 플러그인 사본은 고치지 않는다.
- 셋째 PR의 일(훅 기록의 여덟째 · 아홉째 칸 · 게이트 줄 · `records.json` · 받은 사실을 쓴 기록)은 하지 않는다.
