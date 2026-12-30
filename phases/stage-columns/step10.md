# Step 10: ship-stage-return

`tdd: false`(사유: 하네스 레포 ADR-072. 글만 바꾼다). step 9의 글 시험에서 같은 빈칸이 다시 나와, 지휘가 한 번 더 고치기로 정한 수정 step이다.

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/skills/sdd/references/ship.md
- plugins/claude-harness/skills/sdd/references/review.md 「다시 부르는 때」

## 의도

- 채우는 수용 조건: AC-5를 실제 흐름에서 채운다. 마무리 중의 고침이 끝나면 단계가 「마무리」로 돌아온다. 새 재시도 규칙은 만들지 않고 리뷰 글의 절차를 가리킨다

## 작업

`plugins/claude-harness/skills/sdd/references/ship.md`에서 `- **마무리에서 리뷰 지적을 고칠 때**`로 시작하는 줄을 아래 글자로 통째로 바꾼다. 다른 줄은 안 바꾼다.

   ```
   - **마무리에서 리뷰 지적을 고칠 때** — 고치기 시작할 때 단계를 적는 명령(`sdd` 「단계의 시작과 끝」)을 `리뷰`로 부르고, 고친 커밋의 리뷰가 다 끝나고 더 고칠 지적이 없으면 `마무리`로 부른다. 리뷰를 부르는 스크립트가 처음부터 「부르지 않는다」를 내면 바로 부른다. 리뷰가 결과 없이 끝나면 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/review.md` 「다시 부르는 때」를 따르고, 그래도 결과가 없으면 그때 부른다. 이미 `끝`을 부른 뒤에 고쳤으면 `마무리` 대신 `끝`을 부른다. 단계 줄은 다시 쓰지 않는다. 리뷰 지적을 고치는 일은 PR을 만든 뒤에도 리뷰로 센다.
   ```

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 이 step의 커밋에서 바뀐 것이 이 파일의 한 줄뿐이다(`git show --numstat`에서 1 · 1)
- 위 새 글자가 파일에 글자 그대로 있다
- 글 시험을 이 글로 한 번 다시 부른다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `scripts/hook-scenes.py`와 판정 스크립트를 돌리지 않는다. `bash scripts/syntax-check.sh`는 돌려도 된다.
2. 단언이 수용 조건의 Then 문장을 그대로 보는지 읽고, `docs/plans/plugin-stage-log-2026-12-30/ARCHITECTURE.md`의 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/stage-columns/index.json`의 이 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정**(`dotfiles/tests/` · `kits/`) 금지. 새 테스트 파일을 만들지 않는다. `scripts/hook-scenes.py`는 검증 세션이 쓴다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)와 `~/.config/claude-harness`(실제 기록)를 읽거나 쓰지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 설치된 플러그인 사본은 고치지 않는다. 손으로 돌려 볼 때는 `CLAUDE_HARNESS_HOOK_LOG`를 임시 폴더의 파일로 준다.
- 단계를 못 적거나 못 읽거나 틀려도 훅 · 스크립트 · 게이트의 판정과 종료 코드를 바꾸지 않는다(R-1). 이미 있는 칸과 키를 빼거나 뜻을 바꾸지 않는다(R-2). 그래야 풀리면 `blocked`로 알린다.
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 경로 · 지휘 자리의 내용을 쓰지 않는다.
