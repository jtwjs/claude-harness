# Step 9: doc-trial-gaps

`tdd: false`(사유: 하네스 레포 ADR-072. 글만 바꾼다). 리뷰의 글 시험에서 step 7이 더한 줄의 빈칸 다섯이 나와 더한 수정 step이다.

## 읽어야 할 파일

- CLAUDE.md
- phases/stage-columns/step7.md
- 아래 「작업」에 적힌 글 셋
- plugins/claude-harness/hooks/lib/stage_file.py

## 의도

- 채우는 수용 조건: AC-5 · AC-27을 실제 흐름에서 채운다. 글이 안 정해 추측해야 했던 곳을 메운다: 명령을 부르는 폴더 · 단계 하나만 하고 멈출 때 · 디자인 글의 단계 이름 · 리뷰가 안 돌거나 이미 지운 뒤의 고침 · 단계 파일을 읽는 다른 쪽

## 작업

있는 줄 셋을 아래 글자로 통째로 바꾼다. 새 글자는 그대로 넣는다. 다른 줄은 안 바꾼다.

1. `plugins/claude-harness/skills/sdd/SKILL.md`: `- 시작 줄을 쓸 때 같은 단계를 명령으로도 적는다.`로 시작하는 줄

   ```
   - 시작 줄을 쓸 때 같은 단계를 명령으로도 적는다. 이 일의 작업 폴더에서 `python3 "$(claude-harness root)/skills/sdd/scripts/stage.py" <단계>`를 부른다. 훅과 게이트의 기록에 그 단계가 남는다. 이어 갈 때와 앞 단계로 돌아갈 때도 부른다. 새 브랜치나 워크트리를 만들면 바로 뒤에 그 폴더에서 지금 단계로 다시 부른다. 단계는 작업 폴더마다 하나이고, 그 폴더의 브랜치가 바뀌면 모르는 것이 된다. 시안 그리기 · 시안 평가는 `설계`, 화면 대조는 `리뷰`로 적는다. 마무리의 끝 줄을 쓰고 나거나 단계 하나만 하고 멈추면 `<단계>` 자리에 `끝`을 넣어 지운다
   ```

2. `plugins/claude-harness/skills/sdd/references/ship.md`: `- **마무리에서 리뷰 지적을 고칠 때**`로 시작하는 줄

   ```
   - **마무리에서 리뷰 지적을 고칠 때** — 고치기 시작할 때 단계를 적는 명령(`sdd` 「단계의 시작과 끝」)을 `리뷰`로 부르고, 고친 커밋의 리뷰가 끝나면 `마무리`로 부른다. 리뷰를 안 부르거나 결과 없이 끝나면 고친 커밋을 push한 뒤에 부른다. 이미 `끝`을 부른 뒤에 고쳤으면 `마무리` 대신 `끝`을 부른다. 단계 줄은 다시 쓰지 않는다. 리뷰 지적을 고치는 일은 PR을 만든 뒤에도 리뷰로 센다.
   ```

3. `plugins/claude-harness/skills/sdd/references/flow.md`: `| 모든 단계 | 단계 파일`로 시작하는 줄

   ```
   | 모든 단계 | 단계 파일(git 폴더의 `claude-harness/stage`. 커밋되지 않는다) | 이끄는 세션(`stage.py`) · 흐름의 스크립트(`stage_file.by_script`를 부르는 것) · 성공 뒤에 도는 훅(`stage-follow`) | 훅과 게이트의 줄을 쓰는 함수(`hook-log.sh`)와, 덮어도 되는지 보는 `stage_file.py`. 파일의 꼴을 바꾸면 둘을 같이 고친다. 훅 기록의 단계 칸은 harness-studio가 읽는다 |
   ```

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 이 step의 커밋에서 바뀐 것이 세 파일의 한 줄씩이다(`git show --numstat`에서 저마다 1 · 1)
- 위 새 글자가 파일에 글자 그대로 있다
- 글 시험을 세 글로 다시 부른다. 앞의 빈칸이 다시 안 나온다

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
