# Step 12: stage-line-fix

`tdd: false`(사유: 하네스 레포 ADR-072. 글만 바꾼다). 회고의 규칙 감사가 찾은 어긋남 둘을 고치는 수정 step이다. 고칠 글자는 지휘가 정했다(2026-12-30).

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/skills/sdd/references/ship.md
- plugins/claude-harness/skills/sdd/SKILL.md 「단계의 시작과 끝」
- plugins/claude-harness/docs/terms.md

## 의도

- 채우는 수용 조건: AC-24를 실제 흐름에서 채운다. 마무리에서 리뷰로 돌아가면 대화의 단계 줄도 `리뷰`가 되어, 요약 뒤 다시 읽기 훅이 리뷰의 글을 요구한다
- 「어긋나 보임」의 풀이를 실제로 남는 자리에 맞춘다. 표시는 훅 기록과 거절 줄에 남는다

## 작업

1. `plugins/claude-harness/skills/sdd/references/ship.md`의 `- **마무리에서 리뷰 지적을 고칠 때**`로 시작하는 줄에서 `단계 줄은 다시 쓰지 않는다. `(뒤의 빈칸까지)를 뺀다. 그 줄의 다른 글자는 안 바꾼다.
2. `plugins/claude-harness/docs/terms.md`의 「어긋나 보임」 줄에서 `했다는 훅 기록의 표시(`를 `했다는 훅 기록과 거절 줄의 표시(`로 바꾼다. 그 줄의 다른 글자는 안 바꾼다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 이 step의 커밋에서 바뀐 것이 두 파일의 한 줄씩뿐이다(`git show --numstat`에서 둘 다 1 · 1)
- `git grep -c '단계 줄은 다시 쓰지 않는다' -- plugins`가 아무것도 내지 않는다
- 글 시험은 다시 하지 않는다. 새 세션 리뷰를 한 번 받는다(지휘가 정함)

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
