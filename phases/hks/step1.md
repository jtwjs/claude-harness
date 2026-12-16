# step 1 — hook-standard-doc

- 의도: AC-1 ~ AC-5
- 작업: `docs/hook-authoring.md`(새) · `CLAUDE.md` 「구조」 한 줄 · `docs/hks-2026-12-17/hook-audit.md`(새)
- tdd: false — 문서만 바뀐다. 기준 검사 테스트는 비목표(설계서 6칸)
- 판정: `git diff main --stat -- plugins/claude-harness/hooks` 0줄 · `bash scripts/local-verify.sh` 실패 0
