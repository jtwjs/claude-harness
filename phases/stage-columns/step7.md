# Step 7: flow-docs

`tdd: false`(사유: 하네스 레포 ADR-072. 이 레포는 새 테스트 파일을 쓰지 않는다. 동작은 장면 모음 `scripts/hook-scenes.py`로 본다. 장면은 검증 세션이 넘기기 전에 커밋한다).

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-stage-log-2026-12-30/PRD.md: 「무엇을」 · 「수용 조건」의 AC-5 · AC-27
- docs/plans/plugin-stage-log-2026-12-30/PRD.md: 「상황별 동작」에서 「명령」이 든 줄
- plugins/claude-harness/skills/sdd/SKILL.md (통째로)
- plugins/claude-harness/skills/sdd/references/interview.md · split-mode.md · ship.md · flow.md (저마다 통째로)
- plugins/claude-harness/docs/terms.md (통째로)

## 의도

- 채우는 수용 조건: AC-5 · AC-27을 실제 흐름에서 채운다. 명령이 있어도 흐름 글이 안 부르면 단계는 「모름」으로 남는다

## 작업

더하는 줄뿐이다. 있는 줄을 지우거나 고치지 않는다(아래 작은 일의 길 첫 줄에 문장을 잇는 것은 빼고). 새 글자는 그대로 넣는다.

1. `plugins/claude-harness/skills/sdd/SKILL.md` 「단계의 시작과 끝」: `- 세션이 바뀌거나 대화가 요약된 뒤`로 시작하는 줄 바로 뒤에 두 줄을 더한다

   ```
   - 시작 줄을 쓸 때 같은 단계를 명령으로도 적는다. `python3 "$(claude-harness root)/skills/sdd/scripts/stage.py" <단계>`를 부른다. 훅과 게이트의 기록에 그 단계가 남는다. 이어 갈 때와 앞 단계로 돌아갈 때도 부른다. 새 브랜치를 만들면 바로 뒤에 지금 단계로 다시 부른다. 단계는 브랜치마다 따로 적힌다. 마무리의 끝 줄을 쓰고 나면 `<단계>` 자리에 `끝`을 넣어 지운다
   - 이 명령은 기록만 남긴다. 실패하거나 잊어도 하던 일을 이어 간다. 다시 부르려고 멈추지 않는다
   ```

2. `plugins/claude-harness/skills/sdd/references/interview.md` 「작은 일의 길」: 첫 문단 끝(`단계 줄은 1을 마쳤을 때 `단계 끝: 설계`까지만 쓴다.`) 뒤에 잇는다

   ```
    단계를 적는 명령(`sdd` 「단계의 시작과 끝」)은 단계 줄을 안 쓰는 때에도 부른다. 1을 시작할 때 `설계`, 2에서 브랜치를 정한 바로 뒤에 `구현`, 4를 시작할 때 `회고`, 회고 글을 다 쓰고 커밋하거나 PR을 올리기 바로 앞에 `마무리`, 마지막 보고를 낸 뒤에 `끝`이다. 3의 리뷰는 스크립트가 적는다.
   ```

3. `plugins/claude-harness/skills/sdd/references/split-mode.md` 「병렬 갈래」 2번 끝에 잇는다

   ```
    worktree를 만든 바로 뒤에 그 worktree에서 단계를 적는 명령(`sdd` 「단계의 시작과 끝」)을 `구현`으로 부른다. 단계는 작업 폴더마다 따로 적힌다.
   ```

4. `plugins/claude-harness/skills/sdd/references/ship.md` 「⑤ 마무리(SHIP)」: `- **머지하라는 말을 받은 때**`로 시작하는 줄 바로 앞에 한 줄을 더한다

   ```
   - **마무리에서 리뷰 지적을 고칠 때** — 고치기 시작할 때 단계를 적는 명령(`sdd` 「단계의 시작과 끝」)을 `리뷰`로 부르고, 고친 커밋의 리뷰가 끝나면 `마무리`로 부른다. 단계 줄은 다시 쓰지 않는다. 리뷰 지적을 고치는 일은 PR을 만든 뒤에도 리뷰로 센다.
   ```

5. `plugins/claude-harness/skills/sdd/references/flow.md` 표: `| 모든 단계 | 규칙 기록`으로 시작하는 줄 바로 앞에 한 줄을 더한다

   ```
   | 모든 단계 | 단계 파일(git 폴더의 `claude-harness/stage`. 커밋되지 않는다) | 이끄는 세션(`stage.py`) · 흐름의 스크립트 다섯 · 성공 뒤에 도는 훅(`stage-follow`) | 훅과 게이트의 줄을 쓰는 함수(`hook-log.sh`). 그 줄의 단계 칸은 harness-studio가 읽는다 |
   ```

6. `plugins/claude-harness/docs/terms.md`: `| 훅 기록 |`으로 시작하는 줄 바로 뒤에 두 줄을 더한다

   ```
   | 단계 파일 | 지금 브랜치가 어느 단계인지를 적은 한 줄 파일. 작업 폴더의 git 폴더에 있고 커밋되지 않는다. 훅과 게이트가 줄을 쓸 때 읽는다. 막는 판정에는 쓰지 않는다 |
   | 어긋나 보임 | 적힌 단계에서 보통 하지 않는 일을 했다는 훅 기록의 표시(`conflict`). 단계를 고치지 않고, 막거나 알리지도 않는다 |
   ```

7. `docs/after-install.md` 「훅이 도는 곳」: `- `whole-read`(설치된 이 플러그인의 글을`로 시작하는 줄 바로 앞에 한 줄을 더한다

   ```
   - `stage-follow`(파일 수정 도구와 `git` · `gh` 명령이 성공한 뒤에만. 단계가 적힌 작업 폴더의 단계 파일을 고친다. 막지 않는다)
   ```

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `git diff --numstat`에서 지운 줄이 `interview.md` 1 · `split-mode.md` 1이고 나머지는 0이다(문장을 이은 두 줄)
- 위 새 글자가 파일에 글자 그대로 있다. 검증 세션이 이 step 글에서 뽑아 견준다
- 올리기 전 글 시험은 리뷰 단계에서 돈다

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
