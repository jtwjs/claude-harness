# Step 2: link-same-skills

`tdd: false` 사유: ADR-072. 검증 세션이 step 6에서 임시 홈으로 돌려 본다.

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md · .claude/rules/dotfiles-non-obvious-patterns.md
- dotfiles/sync.sh 전체 · dotfiles/tests/test_sync_skill.py(이 파일이 찾는 줄의 글자를 바꾸지 않는다)

## 의도

- 두 폴더에 같은 내용으로 든 스킬(`diagram` · `plannotator`)은 `dotfiles/agents/skills`에만 두고 `~/.claude/skills`에는 링크로 잇는다.
- 내용이 다른 넷(`plannotator-annotate` · `-inbox` · `-last` · `-review`)은 두 벌을 그대로 둔다(지휘, 2026-12-26). plannotator 설치기가 Claude용과 공용을 일부러 다르게 깐다.
- 이미 깔린 컴퓨터에는 `~/.claude/skills/diagram`이 실폴더로 있다. 레포에서만 지우면 다음 export가 그 실폴더를 레포에 다시 넣어 자동 받기가 멈춘다. 그래서 sync.sh도 같이 고친다.

## 작업

아래 새 글자 속의 `\``는 백틱 하나다. 역슬래시는 파일에 쓰지 않는다.

1. `git rm -r dotfiles/claude/skills/diagram dotfiles/claude/skills/plannotator`. `dotfiles/agents/skills`의 것은 건드리지 않는다.
2. `dotfiles/sync.sh`에 판정 함수 `same_skill <폴더 a> <폴더 b>`를 둔다. 0은 아래를 다 채울 때만이다.
   - a와 b가 둘 다 폴더이고, 어느 쪽도 링크가 아니고, 같은 폴더가 아니다(`-ef`)
   - `diff -rq -x .DS_Store`가 종료 0이다. 다르거나 못 읽으면 1이다
3. export의 `"$C"/skills/*/` 고리: `same_skill "${d%/}" "$A/skills/$n"`이면 레포 `claude/skills`에 넣지 않는다. `agents/` 쪽이 옮긴다. 까닭을 주석 한 줄로 적는다.
4. import의 `"$REPO"/agents/skills/*/` 고리. 순서가 중요하다.
   - `$A/skills/$n`을 지우기 전에 판정한다: 레포에 `claude/skills/$n`이 없고, `$C/skills/$n`이 지금 `$A/skills/$n`이나 레포의 `agents/skills/$n` 가운데 하나와 `same_skill`이면 「링크로 바꿀 것」이다. 받기 전 짝과도 견주는 것은, 레포에 새 판이 온 때 옛 판끼리 같은 사본이 남지 않게 하려는 것이다.
   - `$A/skills/$n`을 지금처럼 새로 깐다.
   - 「링크로 바꿀 것」이면 `$C/skills/$n`을 지우지 않고 `$BK/skills/$n`으로 옮긴다(`mv`). 그다음 지금 있는 `ln -s` 줄이 링크를 만든다. 바꾼 이름을 한 줄 알린다.
   - 「링크로 바꿀 것」이 아닌데 `$C/skills/$n`이 링크 아닌 폴더이고 레포에 `claude/skills/$n`이 없으면, 바꾸지 않고 한 줄 알린다: `⚠️  스킬 <이름>: ~/.claude/skills와 ~/.agents/skills의 내용이 달라 그대로 둡니다`
   - 레포에 `claude/skills/$n`이 있으면(일부러 둔 두 벌) 알리지 않는다.
   - 이미 링크면 아무것도 하지 않는다.
   - `for d in "$REPO"/agents/skills/*/; do` 줄과 `herdr_skill`을 부르는 줄은 글자를 바꾸지 않는다.
5. `dotfiles/README.md`: 표의 `npx skills`로 받은 스킬 행 바로 아래에 이 행을 더한다: `| 두 폴더에 다 있는 스킬: 내용이 같으면 \`agents/skills/\`에만 두고 \`~/.claude/skills\`에는 링크로 잇는다. \`plannotator-annotate\` · \`-inbox\` · \`-last\` · \`-review\`는 사본이 아니다. plannotator 설치기가 Claude용과 공용을 다르게 깔아서 두 벌을 둔다 | \`agents/skills/\`, \`claude/skills/\` |`

이 맥의 `/bin/bash`는 3.2다. `set -euo pipefail` 아래에서 판정 함수의 실패가 스크립트를 끝내지 않게 `if`나 `||`에 건다. `$(...)` 안에 `case`를 쓰지 않는다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 검증 세션: `dotfiles/tests/` 통과, step 6의 장면 통과

## 검증 절차

1. 구현 세션은 `bash scripts/syntax-check.sh`만 돌린다. `dotfiles/tests/`와 판정 스크립트는 검증 세션이 돌린다.
2. 결과는 검증 세션이 `index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일(`dotfiles/tests/**`) 수정 금지. 테스트가 틀렸다고 보면 이유를 보내고 멈춘다.
- `dotfiles/sync.sh`를 실제 홈에서 돌리지 않는다. `~/.claude` · `~/.agents` · `~/.config` 아래를 고치지 않는다.
- 새 테스트를 쓰지 않는다(ADR-072). 버전 파일 셋은 고치지 않는다(검증 세션이 PR 직전에 한다).
- 공개 레포다. 사람 이름 · 홈 절대 경로 · 지휘 자리의 내용을 쓰지 않는다.
- 쌓기만 하는 기록(`dotfiles/docs/retro/` · `dotfiles/docs/observations.md` · 지난 ADR)은 고치지 않는다.
