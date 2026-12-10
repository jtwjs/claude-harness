# Step 6: review-fix

## 읽어야 할 파일

- CLAUDE.md, `docs/efg-2026-12-10/ADR.md`(ADR-054 결정 1 · 4)
- 고칠 파일: `plugins/claude-harness/skills/explain/scripts/learn_check.py` · `plugins/claude-harness/skills/explain/references/figure-kinds.md` 「띠」 절
- 테스트: `hooks/tests/explain-learn-check.sh`의 `learn_check_stack_unit_fails`

## 의도

- 새 맥락 리뷰(1회차) 🟡 하나를 닫는다. 틀 CSS는 `width: calc(var(--w, 0) * 1%)`라 `--w`에 단위가 붙으면(`60%`) 칸이 접힌다. 지금 검사는 숫자 뒤 단위를 무시해서, 깨진 띠가 「학습용 검사 통과」로 나간다(실제 설정에서 안 되는 것).
- tdd: true

## 작업

1. `learn_check.py`의 `--w` 읽기에서 숫자 바로 뒤에 공백 · `;` · 끝 말고 다른 글자(단위 등)가 오면 `stack:` 줄로 건다. 줄에는 「단위」라는 글자를 넣는다(예: `stack: <id> · k번째 칸 --w 60% · 단위 없이 숫자만`).
2. figure-kinds 「띠」 절에 「`--w`에는 단위 없이 숫자만 쓴다(`--w: 60`)」 한 줄을 더한다. 칸 글의 「70%」 같은 표시는 칸 안 글이라 그대로 둔다.

## Acceptance Criteria

- `learn_check_stack_unit_fails` 통과, 기존 17개 그대로 통과
- 플러그인 글의 ADR 번호 앞에는 늘 「하네스 레포」

## 금지사항

- 테스트 파일 · `hooks/test-map.tsv`는 고치지 않는다. 다른 리뷰 지적(파서 예외 종료 코드 등)은 알려진 한계라 고치지 않는다.
