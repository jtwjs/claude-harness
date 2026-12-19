# Step 1: copy-home

## 읽어야 할 파일

- CLAUDE.md, docs/mrg-2026-12-18/ADR.md(ADR-071 결정 1 · 6), DESIGN-DOC.md 「10. 상세 설계」 PR-4 줄 · INVENTORY.md B7 · B10 · B13 · B14

## 의도

- claude-dotfiles main 646a65b의 트리를 `dotfiles/`으로 들인다(히스토리 없음). 동작은 아직 바꾸지 않는다 — 그대로 옮기고, 한 레포에 들어오며 생기는 자리 충돌만 푼다

## 작업

1. `git -C ~/repos/claude-dotfiles archive 646a65b | tar -x -C home` (먼저 `mkdir home`). 81파일
2. 그대로 두는 것: `dotfiles/.gitignore`(허용 목록, B7 — git이 폴더 단위로 읽어 루트 `.gitignore`와 안 부딪친다) · `dotfiles/docs/`(B14 — 루트 `docs/glossary.md`와 안 부딪친다) · `dotfiles/CLAUDE.md`(dotfiles 프로젝트 지침. `dotfiles/` 아래 파일을 읽을 때 실린다) · `dotfiles/tests/`
3. `dotfiles/.claude/` 정리(B10: 하위 폴더 `.claude/`는 프로젝트 설정으로 읽히지 않는다):
   - `rules/non-obvious-patterns.md` → 루트 `.claude/rules/dotfiles-non-obvious-patterns.md`, `rules/testing.md` → 루트 `.claude/rules/dotfiles-testing.md`(결정 6). 각 파일 맨 위 frontmatter `paths:`를 `dotfiles/**`로 단다(testing.md는 이미 있는 패턴 앞에 `dotfiles/`을 붙인 꼴로: `"dotfiles/**/*.test.*"` …). non-obvious-patterns.md 머리의 「`paths:` 없이 항상 로드」 문장은 「`dotfiles/**`를 만질 때 실린다(2026-12 하네스 레포로 옮김)」로 바꾼다
   - `observations.md` → `dotfiles/docs/observations.md`, `references/implementation-patterns.md` → `dotfiles/docs/implementation-patterns.md`
   - `harness.json` · `settings.json` · `README.md`는 지운다(하위 폴더라 읽히지 않는다. 검증 명령은 루트 harness.json, 권한은 루트 설정이 정본)
   - 뒤에 `dotfiles/.claude/`가 비어 사라진다
4. `dotfiles/CLAUDE.md`의 「검증」 칸: `.claude/harness.json` 정본 문장을 「dotfiles 검증: `python3 -m unittest discover -s dotfiles/tests -p 'test_*.py'`(sync.sh 테스트 5개) · 문법은 루트 `bash scripts/syntax-check.sh`가 같이 본다」로 바꾼다
5. 루트 `bash scripts/syntax-check.sh` 종료 0

## 금지

- `dotfiles/` 안 파일 내용은 위 3 · 4 밖으로 바꾸지 않는다(다음 step 몫)
- 테스트 파일을 새로 만들지 않는다
- 루트 `.claude/rules/` 두 파일은 규칙 diff다. 지휘 승인(2026-12-19 PR-4 계획)이 있고, 네 규칙대로 사용자 확인을 받고 커밋한다
