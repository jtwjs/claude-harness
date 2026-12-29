# Step 5: fact-use-text

`tdd: false`(사유: 하네스 레포 ADR-072. 이 레포는 새 테스트 파일을 쓰지 않는다. 동작은 장면 모음으로 본다).

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-observe-2026-12-29/PRD.md: 「무엇을」 · 「상황별 동작」의 받은 사실이 든 행
- docs/plans/plugin-observe-2026-12-29/ARCHITECTURE.md: 「코드 지도」의 `reflect.md` · `dispatch.md` 행
- plugins/claude-harness/skills/sdd/references/reflect.md 「1. 회고 1장」
- plugins/claude-harness/docs/track-common.md 「끝나면 지휘에 보고」
- plugins/claude-harness/skills/conductor/references/dispatch.md 「보내기 전과 보낸 뒤」
- plugins/claude-harness/skills/sdd/references/flow.md 「회고」 행

## 의도

- 채우는 수용 조건: AC-39의 부르는 쪽. 스크립트를 부르는 글이 없으면 줄이 안 생긴다
- 글로만 부르는 줄이라 안 불릴 수 있다. 4주 뒤 줄 수로 본다(PRD 「가정」)

## 작업

- 더하기만 한다. 있던 줄은 고치지 않는다. 아래 글자를 그대로 넣는다
- `reflect.md`: `넘겨받은 사실(지시문의 「개인 기록 관련 사실」)이 있으면`으로 시작하는 문단 다음에 빈 줄 하나를 두고 아래를 더한다

  ````text
  지휘가 맡긴 일이면 고른 번호를 기록으로도 남긴다. 끝 보고를 쓰는 회고에서 한 번 돌린다: `python3 "$(claude-harness root)/skills/sdd/scripts/fact_use.py" <지시문 경로> --unused <안 쓴 번호> --wrong <틀린 번호>`. 번호가 여럿이면 쉼표로 잇고, 없는 쪽은 뺀다. 받은 사실이 0개여도 돌린다. PR 보고만 내는 회고와 지시문 없이 한 일에서는 돌리지 않는다. 종료 코드가 2면 줄이 안 남은 것이다. 나온 까닭대로 한다.

  - 같은 번호를 두 쪽에 넘겼으면 하나로 고쳐 다시 돌린다.
  - 넘긴 번호가 지시문에 없으면 그 번호를 지휘에 알린다. 기다리지 않고 회고를 이어 가고, 지휘가 지시문에 덧붙였다고 하면 다시 돌린다.
  - 끝 보고를 보낼 때까지 남기지 못했으면 끝 보고의 「실은 사실」 줄 끝에 ` · 받은 사실 기록 못 씀`을 붙인다. 회고를 멈추지 않는다.
  ````

- `track-common.md`: `  - 작업 전체를 두고 적는다. 끝 보고를 여러 번 보냈으면` 줄 다음에 아래 한 줄을 더한다

  ````text
  - 받은 사실 기록: 끝 보고를 쓰는 회고에서 스크립트로 번호만 남긴다. 부르는 법은 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/reflect.md` 「1. 회고 1장」에 있다. 못 남겼으면 이 줄 끝에 ` · 받은 사실 기록 못 씀`을 붙인다
  ````

- `dispatch.md`: `지시문을 보낸 뒤 트랙이 더 청하거나`로 시작하는 문단 다음에 빈 줄 하나를 두고 아래 문단을 더한다

  ````text
  **나중에 넘긴 사실은 지시문 파일에도 덧붙인다.** 메시지로 넘긴 것과 같은 번호와 글을 그 지시문의 「개인 기록 관련 사실」 절에 `<번호>. <사실>` 꼴로, 들여 쓰지 않고 적는다. 트랙이 끝날 때 받은 번호를 세는 스크립트(`fact_use.py`)는 지시문 파일만 읽는다. 안 덧붙이면 받은 수가 실제보다 적게 남거나, 트랙이 그 번호를 적지 못한다.
  ````

- `flow.md`: 「회고」 단계의 `실은 사실 가운데 안 쓴 것과 틀린 것` 행 다음에 아래 행을 더한다

  ````text
  | 회고 | 받은 사실을 쓴 기록 한 줄(번호만) | 검증 세션(스크립트) | 관측 도구 |
  ````

- 찾은 글자와 자리: `git grep -n '실은 사실' -- plugins`. 같은 말을 하는 다른 줄(`doorbell.md` · `session-end.md` · `terms.md`)은 끝 보고의 뜻과 자리를 말하고 이 변경으로 틀려지지 않아 두었다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `git diff --numstat`의 지운 줄이 네 파일 모두 0이다
- 더한 줄이 위 글자와 같다(검증 세션이 견준다. 코드 블록의 들여쓰기는 뺀다. `track-common.md`의 줄만 앞 빈칸 둘을 남긴다)
- 검증 세션이 새 맥락 에이전트 하나에 `reflect.md`를 주고 지어낸 지시문으로 돌려 보게 해, 추측한 곳을 적게 한다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `scripts/hook-scenes.py`를 돌리지 않는다.
2. 단언이 수용 조건의 Then 문장을 그대로 보는지 읽고, `docs/plans/plugin-observe-2026-12-29/ARCHITECTURE.md`의 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/record-contract/index.json`의 이 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정**(`dotfiles/tests/` · `kits/`) 금지. 새 테스트 파일을 만들지 않는다. `scripts/hook-scenes.py`와 `scripts/records-check.py`는 검증 세션이 쓴다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)와 `~/.config/claude-harness`(실제 기록)를 읽거나 쓰지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 설치된 플러그인 사본은 고치지 않는다. 손으로 돌려 볼 때는 `CLAUDE_HARNESS_HOOK_LOG`를 임시 폴더의 파일로 준다.
- 이미 있는 칸과 키를 빼거나 뜻을 바꾸지 않는다(R-1). 그래야 풀리면 `blocked`로 알린다.
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 경로 · 지휘 자리의 내용을 쓰지 않는다.
