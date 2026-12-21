# step 17: drop-hook-effect (hook-effect-in-hook 지움)

tdd: false (사유: ADR-072). 근거: 사용자 결정(지휘 경유, 2026-12-22). 서버 데이터는 effect가 아니라 서버 상태 도구로 부른다(장부 frontend 서버 상태 줄). 아래 말고 다른 글자는 바꾸지 않는다. `P/` = `plugins/claude-harness/`.

## 고칠 것

1. `P/templates/stacks/fe/rules/hooks.md`의 `- **[hook-effect-in-hook]** …` 줄 하나를 지운다. `[hook-extract-when]` 줄은 그대로 둔다.
2. `P/templates/.claude/rules/code-smells.md` 머리 `retired:` 목록 끝 `"dep-compose-not-inherit"` 뒤에 `, "hook-effect-in-hook"`을 더한다.

## 수용 조건

- `grep -rn 'hook-effect-in-hook' plugins/` = code-smells.md 머리 1줄뿐
- `diff <(tail -n +7 code-smells.md) smell-body.md` 0
- `rule_index.py --template ... check` 폴더 .claude/rules · fe/rules 오류 0 · `bash scripts/syntax-check.sh` 종료 0
