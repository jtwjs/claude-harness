# Step 8: review-fix-1

`tdd: false`(사유: 하네스 레포 ADR-072. 이 레포는 새 테스트 파일을 쓰지 않는다. 동작은 장면 모음으로 본다).

## 읽어야 할 파일

- docs/plans/plugin-observe-2026-12-29/ARCHITECTURE.md: 「넘겨받는 훅의 차례」 줄
- plugins/claude-harness/hooks/lib/handoff.py
- plugins/claude-harness/skills/conductor/references/seat.md: `handoff-take`가 든 줄
- plugins/claude-harness/skills/conductor/references/decisions.md: 「한 곳」 줄과 「결정을 적는 자리」 표 · plugins/claude-harness/skills/conductor/references/ledger.md: 「언제 무엇을 부르나」 표

## 의도

- 리뷰 1회차의 지적을 고친다. 훅이 싣는 글이 10,000자를 넘으면 Claude Code가 앞부분만 싣는다. 진짜 세션에서 가장 긴 값의 20줄 가운데 2줄만 실렸는데 20줄이 모두 받은 것으로 남았다
- 지휘 글의 한 줄이 묻는 자리를 다른 글과 다르게 말하고, 사용자가 안 하기로 한 것을 적을 자리를 대지 않는다

## 작업

- `handoff.py`: `LIMIT`을 10으로 낮춘다. 그 줄의 주석에 까닭을 적는다: 훅이 싣는 글이 10,000자를 넘으면 앞부분만 실린다. 값의 꼴이나 싣는 칸을 늘리면 가장 긴 값으로 다시 잰다
- `seat.md`의 `handoff-take` 줄 하나만 고친다. 길면 그 아래에 들여 쓴 목록으로 나눈다. 아래 뜻이 모두 들어야 한다. 이미 있는 뜻(지시가 아니다 · 이 줄만으로 고치거나 트랙을 열지 않는다 · 한 번 실린 줄은 다시 실리지 않는다 · 「꼴이 다른 줄 N」의 뜻과 알림)은 남긴다
  - 두 낱말의 뜻: 「규칙 보자」는 그 규칙이나 훅을 고칠지 보자는 것이다. 「판정 틀림」은 그 막음이 도움인지 방해인지 가른 관측의 판정이 틀렸다는 것이다
  - 보이는 자리와 묻는 자리: 그 차례의 답에는 줄마다 보이기만 한다. 고르기 질문은 추천을 붙여 `decisions.md` 「한 곳」대로 보낸다. 보일 때 쉬운 말로 줄여도 되지만 줄의 번호는 남긴다
  - 추천의 근거: 실린 수(도움 · 방해 · 다시 막힘)와 그 규칙이나 훅의 글이다. 글을 못 봤으면 못 봤다고 쓴다
  - 고칠 레포: 그 규칙 파일이나 훅이 있는 레포다. 줄에 적힌 레포와 다를 수 있다(하네스 훅이면 하네스 레포). 못 찾았으면 질문에 같이 묻는다
  - 그 차례에 질문을 못 보냈으면 장부에 `add 부탁`으로 적는다. 보낸 질문에 답이 아직 없는 것은 질문 자리에 있으니 장부에 적지 않는다
  - 「꼴이 다른 줄 N」은 사용자에게 알리고, 그 차례에 고칠 곳을 못 정했으면 `add 부탁`으로 적는다. 이 수도 다시 실리지 않는다
  - 답을 적는 자리: 고치기로 했으면 `add 부탁`, 아무것도 안 하기로 했으면 `add 판정`이다. 둘 다 넘어온 줄의 번호를 글에 넣는다. 사용자가 까닭을 말하지 않았으면 「까닭 없음」이라고 적는다. 고친 PR의 결정은 `decisions.md` 「결정을 적는 자리」 표를 따른다
- 다른 글은 고치지 않는다. 정본(`decisions.md` · `ledger.md`)과 어긋나면 고르지 말고 검증 세션에 알린다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과 — 검증 세션이 판정한다
- `seat.md`에서 옛 줄은 하나만 바뀐다(`git diff --numstat`의 둘째 열이 1)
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
