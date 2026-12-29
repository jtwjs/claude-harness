# Step 10: text-trial-fixes

`tdd: false`(사유: 하네스 레포 ADR-072. 이 레포는 새 테스트 파일을 쓰지 않는다. 동작은 장면 모음으로 본다).

## 읽어야 할 파일

- CLAUDE.md
- 아래 네 파일에서 고치는 줄

## 의도

- 올리기 전 글 시험에서 새 에이전트가 추측한 곳을 메운다. 이 PR이 더한 줄만 고친다

## 작업

글자를 그대로 바꾼다.

- `plugins/claude-harness/skills/conductor/references/dispatch.md`의 `**나중에 넘긴 사실은`으로 시작하는 문단을 아래로 바꾼다

  ````text
  **나중에 넘기는 사실은 지시문 파일에 먼저 덧붙이고, 같은 번호와 글을 메시지로 보낸다.** 지휘가 스스로 알게 된 사실도 같다. 자리는 그 지시문의 「개인 기록 관련 사실」 절의 맨 끝이고, 꼴은 `<번호>. <사실>`이다. 들여 쓰지 않는다. 트랙이 끝날 때 받은 번호를 세는 스크립트(`fact_use.py`)는 지시문 파일만 읽는다. 안 덧붙이면 받은 수가 실제보다 적게 남거나, 트랙이 그 번호를 적지 못한다.
  ````

- `plugins/claude-harness/skills/sdd/references/reflect.md`: 「모자라면 지시문에 빠진 번호를 지휘에 알린다. 지휘가 지시문에 덧붙였다고 하면 다시 돌린다.」를 「모자라면 지시문에 빠진 번호를 바로 메시지로 지휘에 알린다. 지휘가 지시문에 덧붙였다고 하면 끝 보고를 보낸 뒤라도 다시 돌린다.」로 바꾼다
- `plugins/claude-harness/docs/track-common.md`: 「못 남겼으면 「실은 사실」 줄 끝에」를 「줄을 하나도 못 남겼으면 「실은 사실」 줄 끝에」로 바꾼다
- `plugins/claude-harness/skills/sdd/references/flow.md`: `| 회고 | 받은 사실을 쓴 기록 한 줄(번호만) |`로 시작하는 행을 아래로 바꾼다

  ````text
  | 회고 | 받은 사실을 쓴 기록 한 줄(번호만. 키의 정본은 플러그인 폴더의 `records.json`) | 검증 세션(`fact_use.py`. 지휘가 맡긴 일일 때만) | harness-studio |
  ````

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `git diff --numstat origin/main`에서 네 파일의 지운 줄이 0이다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `scripts/hook-scenes.py`를 돌리지 않는다(`--records`도 같다).
2. 단언이 수용 조건의 Then 문장을 그대로 보는지 읽고, `docs/plans/plugin-observe-2026-12-29/ARCHITECTURE.md`의 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/record-contract/index.json`의 이 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정**(`dotfiles/tests/` · `kits/`) 금지. 새 테스트 파일을 만들지 않는다. `scripts/hook-scenes.py`는 검증 세션이 쓴다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)와 `~/.config/claude-harness`(실제 기록)를 읽거나 쓰지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 설치된 플러그인 사본은 고치지 않는다. 손으로 돌려 볼 때는 `CLAUDE_HARNESS_HOOK_LOG`를 임시 폴더의 파일로 준다.
- 이미 있는 칸과 키를 빼거나 뜻을 바꾸지 않는다(R-1). 그래야 풀리면 `blocked`로 알린다.
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 경로 · 지휘 자리의 내용을 쓰지 않는다.
- 새 main을 받다가 이 파일들이 충돌하면 풀지 않고 알린다. 다른 트랙도 고칠 수 있다.
