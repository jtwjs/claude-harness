# Step 3: move-writing-skills

`tdd: false` 사유: ADR-072. 글을 옮기고 지운다.

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/skills/slack-writing/SKILL.md
- plugins/claude-harness/docs/principles/write-for-readers.md(고치지 않는다)
- evals/README.md · evals/trigger/README.md · evals/trigger/evals.json

## 의도

- 슬랙 글쓰기는 개인 글쓰기 취향이라 플러그인에서 개인 설정(`dotfiles/claude/skills`)으로 옮긴다. 노션 글쓰기는 지운다(사용자, 2026-12-26).

## 작업

아래 새 글자 속의 `\``는 백틱 하나다. 역슬래시는 파일에 쓰지 않는다.

1. `git mv plugins/claude-harness/skills/slack-writing dotfiles/claude/skills/slack-writing`
2. 옮긴 `SKILL.md`에서 플러그인 변수를 쓰는 두 줄만 고친다. 개인 스킬에서는 그 변수가 풀리지 않는다. 다른 줄은 그대로다.
   - `**원칙**: 판단 전에 …INDEX.md…` 줄과 그 뒤 빈 줄을 지운다.
   - `**공용 글 규칙**: \`${CLAUDE_PLUGIN_ROOT}/docs/principles/write-for-readers.md\`를`을 `**공용 글 규칙**: 이 스킬 폴더의 \`write-for-readers.md\`를`로 바꾼다. 그 줄의 나머지는 그대로다.
3. `dotfiles/claude/skills/slack-writing/write-for-readers.md`를 만든다. 플러그인 `write-for-readers.md`의 규칙 1~12를 번호와 글자 그대로 옮긴다. 머리의 두 문단은 이것으로 바꾼다: `슬랙 글을 쓰거나 다듬을 때 따른다. 하네스 플러그인의 같은 이름 글에서 옮겨 적었다(2026-12-26). 이 스킬은 플러그인 없이도 돌아야 해서 사본을 둔다.` 와 `번호는 \`SKILL.md\`가 인용한다. 지우거나 순서를 바꾸지 않는다.`
4. `git rm -r plugins/claude-harness/skills/notion-writing evals/slack-writing-fire-notice evals/slack-writing-quiet-oauth evals/notion-writing-fire-proposal evals/notion-writing-quiet-export`
5. 가리키던 줄
   - `plugins/claude-harness/skills/why/SKILL.md`: `| 보낼 답·문서 | \`slack-writing\` / \`notion-writing\`에 넘긴다 |` → `| 보낼 답·문서 | 글 쓰는 스킬이 있으면 넘긴다. 없으면 \`${CLAUDE_PLUGIN_ROOT}/docs/principles/write-for-readers.md\`를 읽고 여기서 쓴다 |`
   - `plugins/claude-harness/skills/sdd/references/interview.md`: `보내는 일은 \`slack-writing\` · \`notion-writing\`에 넘기고 사람 승인 뒤에 보낸다` → `보내는 글은 글 쓰는 스킬이 있으면 넘기고, 없으면 \`${CLAUDE_PLUGIN_ROOT}/docs/principles/write-for-readers.md\`를 읽고 쓴다. 사람 승인 뒤에 보낸다`
6. `evals/trigger/evals.json`: `slack-writing`과 `notion-writing` 묶음을 지운다. 다른 묶음의 문항은 그대로 둔다.
7. `evals/README.md`: 두 스킬의 과제 행 넷을 지운다. 5행의 「6개가 된다」 뒤에 `. 슬랙 · 노션 글쓰기 스킬을 뺀 뒤(2026-12-26)에는 4개다`를 잇는다. `, notion#6에 항목 3개`를 뺀다. 「떠야 할 과제 9개 · 안 떠야 할 과제 8개」는 「7개 · 6개」로, 취향 스킬 「4개(…)의 8개」는 「2개(`commit` · `pr-write`)의 4개」로 고친다. 지난 점검의 비용 숫자는 그때 값이라 고치지 않는다.
8. `evals/trigger/README.md`: 「스킬 8개 × 20문항」을 「스킬 6개 × 20문항」으로 고치고, `notion-writing · 13` 행을 지운다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `git grep -nE "notion-writing" -- . ':!phases'` 0줄 · `git grep -n "slack-writing" -- plugins evals` 0줄
- `git grep -n "CLAUDE_PLUGIN_ROOT" -- dotfiles/claude/skills` 0줄
- 검증 세션: 새 `write-for-readers.md`의 규칙 12줄이 플러그인 글과 글자까지 같다

## 검증 절차

1. 구현 세션은 `bash scripts/syntax-check.sh`만 돌린다. `dotfiles/tests/`와 판정 스크립트는 검증 세션이 돌린다.
2. 결과는 검증 세션이 `index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일(`dotfiles/tests/**`) 수정 금지. 테스트가 틀렸다고 보면 이유를 보내고 멈춘다.
- `dotfiles/sync.sh`를 실제 홈에서 돌리지 않는다. `~/.claude` · `~/.agents` · `~/.config` 아래를 고치지 않는다.
- 새 테스트를 쓰지 않는다(ADR-072). 버전 파일 셋은 고치지 않는다(검증 세션이 PR 직전에 한다).
- 공개 레포다. 사람 이름 · 홈 절대 경로 · 지휘 자리의 내용을 쓰지 않는다.
- 쌓기만 하는 기록(`dotfiles/docs/retro/` · `dotfiles/docs/observations.md` · 지난 ADR)은 고치지 않는다.
