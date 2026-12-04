# Step 2: apply-rules-diff

브랜치 `jtwjs/kit-rules`.

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `.claude/rules/non-obvious-patterns.md`, `docs/kit-rules-2026-12-04/{PRD,ARCHITECTURE,ADR}.md`
- `docs/kit-rules-2026-12-04/RULES-DIFF.md` — 사용자가 승인한 규칙 diff. 이 step의 정본이다
- `docs/design-notes.md` §3 「상시 비용」 표

## 의도

- 채우는 수용 조건: AC-4 · AC-5 · AC-6 · AC-8 · AC-9 · AC-10 · AC-11 · AC-12 · AC-13
- 이유: 규칙 글은 사용자가 diff로 승인했다. 글자 그대로 옮기고, 검증 세션이 실물과 대조한다
- `tdd: false`인 이유: 규칙 글 변경은 테스트가 읽지 않는 글이다(설계서 테스트 계획). 검증 세션이 대조로 확인한다

## 작업

1. `RULES-DIFF.md`의 diff 블록(백틱 네 개로 연 `diff` 블록) 안 글을 그대로 적용한다. 뽑는 법 예: `sed -n '/^````diff$/,/^````$/p' docs/kit-rules-2026-12-04/RULES-DIFF.md | sed '1d;$d' > <임시 파일>` → `git -C <작업 폴더> apply --check <임시 파일>` → `git -C <작업 폴더> apply <임시 파일>`. 적용이 실패하면 손으로 맞추지 말고 멈추고 검증 세션에 알린다
   - 바뀌는 파일은 `plugins/claude-harness/templates/stacks/fe/` 아래 8개뿐이다: `rules/fsd.md` · `rules/react-components.md` · `rules/hooks.md` · `rules/testing-fe.md` · `rules/e2e.md` · `nextjs/rules/nextjs.md` · `react-vite/pack.md` · `ledger/frontend.md`
2. `docs/design-notes.md` §3 표에서 0.53.0 줄 바로 아래에 `| 0.54.0 | 25 + 5 | 4,301 | 143.4 |` 한 줄을 더한다(AC-8). 다른 줄은 고치지 않는다
3. 규칙 글은 diff 밖에서 고치지 않는다. 오타 · 어색한 문장을 봐도 고치지 않고 끝 메시지에 적는다(AC-11)
4. 커밋 둘: 규칙 diff 적용 하나, `design-notes.md` 하나. 커밋 메시지는 파일로 써서 `git commit -F`로 쓴다

## Acceptance Criteria

- `git diff <step 시작 sha> -- plugins/claude-harness/templates/stacks/fe/`가 `RULES-DIFF.md`의 diff와 같다(검증 세션이 대조)
- 구현 세션은 커밋 전에 `bash hooks/test.sh --since HEAD`(`verify.$step.test`)를 돌린다. 템플릿이 바뀌면 표가 `@docs` 묶음을 고른다
- `verify.typecheck` · `verify.build`는 설정에 없다

## 검증 절차

1. 검증 세션이 `tests_unchanged.py <step 시작 sha>`와 `tests_pass.py`를 차례로 돌린다
2. 검증 세션이 규칙 8파일 diff를 `RULES-DIFF.md`와 바이트로 비교한다(AC-11)
3. 검증 세션이 AC-4(kit v0.4.0 `eslint.config.js` · `eslint-rules/`와 규칙 이름 대조) · AC-5(「kit에 아직 없음」 세 줄) · AC-6(`-screen` 0건) · AC-9(`routes/router.tsx` · `shared/config/routes.ts` · `ensureQueryData` 0건) · AC-10 · AC-12 · AC-13(공식 문서 확인 목록 대조) · AC-8을 실물로 확인한다
4. 결과는 검증 세션이 `phases/kit-rules/index.json`에 적는다. 구현 세션은 적지 않는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정(`hooks/tests/**` · `hooks/test.sh` · `hooks/test-map.tsv`) 금지
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다. `docs/kit-rules-2026-12-04/`도 구현 세션은 고치지 않는다
- stack-kits 레포를 읽기만 한다. 쓰지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다
- 공개 레포이므로 커밋하기 전에 더한 줄에서 사람 이름 · 실제 경로 · 비공개 폴더의 내용을 찾아서 뺀다
