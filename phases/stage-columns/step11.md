# Step 11: review-fixes

`tdd: false`(사유: 하네스 레포 ADR-072. 장면은 검증 세션이 먼저 썼다). 새 세션 리뷰 1회차의 지적을 고치는 수정 step이다.

## 읽어야 할 파일

- CLAUDE.md
- docs/hook-authoring.md
- plugins/claude-harness/hooks/lib/hook-stage.sh
- plugins/claude-harness/skills/sdd/SKILL.md 「단계의 시작과 끝」

## 의도

- 채우는 수용 조건: AC-13. 리뷰 지적을 고치는 동안의 줄은 「리뷰」다(PRD 「결정」의 「단계의 뜻」)
- 아주 긴 셸 명령에서도 단계 읽기 때문에 하던 일이 기다리지 않는다. 앞 16KB만 본다. 그 뒤에 있는 커밋과 PR 만들기는 놓친다. 재 본 값: 900KB 명령에서 훅 하나가 9초쯤 늘고, 자르면 늘지 않는다. 짧은 명령의 시간은 그대로다

## 작업

1. `plugins/claude-harness/hooks/lib/hook-stage.sh`의 `hook_command`에서 `rest="$HOOK_INPUT"`을 `rest="${HOOK_INPUT:0:16384}"`로 바꾼다. 파일 끝의 설명 `# hook_command` 아래에 한 줄을 더한다:

   ```
   # 앞 16KB 만 본다. 따옴표에서 자르는 일이 길이의 제곱에 가깝게 느려진다. 그 뒤에 있는 커밋과 PR 만들기는 놓치고, 단계는 적힌 그대로 남는다
   ```

2. `plugins/claude-harness/skills/sdd/SKILL.md`에서 `- 시작 줄을 쓸 때 같은 단계를 명령으로도 적는다.`로 시작하는 줄을 아래 글자로 통째로 바꾼다. 다른 줄은 안 바꾼다.

   ```
   - 시작 줄을 쓸 때 같은 단계를 명령으로도 적는다. 이 일의 작업 폴더에서 `python3 "$(claude-harness root)/skills/sdd/scripts/stage.py" <단계>`를 부른다. 훅과 게이트의 기록에 그 단계가 남는다. 이어 갈 때와 앞 단계로 돌아갈 때도 부른다. 리뷰 지적을 고치는 동안은 수정 step을 돌아도 `구현`이 아니라 `리뷰`다. 새 브랜치나 워크트리를 만들면 바로 뒤에 그 폴더에서 지금 단계로 다시 부른다. 단계는 작업 폴더마다 하나이고, 그 폴더의 브랜치가 바뀌면 모르는 것이 된다. 시안 그리기 · 시안 평가는 `설계`, 화면 대조는 `리뷰`로 적는다. 마무리의 끝 줄을 쓰고 나거나 단계 하나만 하고 멈추면 `<단계>` 자리에 `끝`을 넣어 지운다
   ```

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 장면 `plc-long-command`가 통과한다(검증 세션이 돌린다)
- `git show --numstat`에서 hook-stage.sh는 2 · 1, SKILL.md는 1 · 1이고 다른 파일은 없다
- 위 새 글자가 파일에 글자 그대로 있다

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
