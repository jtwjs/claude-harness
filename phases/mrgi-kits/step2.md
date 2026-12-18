# Step 2: contract-switch

## 읽어야 할 파일

- CLAUDE.md, docs/mrg-2026-12-18/{PRD,ADR}.md(결정 3 · 4), docs/mrg-2026-12-18/DESIGN-DOC.md 「10. 상세 설계」 `paths.json` 꼴, docs/mrg-2026-12-18/INVENTORY.md B3
- `plugins/claude-harness/paths.json` — 고칠 파일(`kits` 한 줄)
- 플러그인 템플릿 속 `stack-kits` 글자 16줄(아래 표)
- `README.md:155` · `docs/design-notes.md:64` — 옛 kit 레포를 가리키는 줄
- `hooks/tests/paths-contract.sh` `paths-get-real-contract` — 이 step의 테스트(검증 세션이 커밋한다, 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-4의 플러그인 쪽(project-new가 `kits/` 아래 kit 4개와 `kits-v` 접두 태그만 고른다). 계약 값 한 줄로 kit 주소가 바뀐다(ADR-071 결정 3)
- B3(kit 버전 인용 9줄)을 버전 없는 `kits/` 경로 인용으로 바꾼다. 같은 낡음이 생기는 자리 인용 4줄 · 실측 출처 3줄도 같이 바꾼다

## 작업

1. `plugins/claude-harness/paths.json`: `"kits": { "repoPath": "jtwjs/claude-harness/kits", "tagPrefix": "kits-v" }`. 다른 키는 그대로 둔다
2. 템플릿 16줄(모두 `plugins/claude-harness/templates/stacks/` 아래). 플러그인 글에서 개발 쪽 파일을 가리키므로 「하네스 레포」를 앞에 붙인다(레포 `CLAUDE.md` 「구조」)

   | 줄 | 지금 | 바꾼 꼴 |
   |---|---|---|
   | `fe/rules/e2e.md:61` · `fe/rules/fsd.md:65` · `fe/rules/hooks.md:65` · `fe/rules/react-components.md:72` · `fe/rules/testing-fe.md:81` | `기준: stack-kits v0.5.0 \`react-vite/eslint.config.js\`` | `기준: 하네스 레포 \`kits/react-vite/eslint.config.js\`` |
   | `fe/nextjs/rules/nextjs.md:62` | `기준: stack-kits v0.5.0 \`nextjs/eslint.config.mjs\`` | `기준: 하네스 레포 \`kits/nextjs/eslint.config.mjs\`` |
   | `fe/nextjs/rules/nextjs.md:12` | `(stack-kits v0.5.0 \`nextjs/instrumentation.ts\`)` | `(하네스 레포 \`kits/nextjs/instrumentation.ts\`)` |
   | `fe/react-vite/pack.md:13` | `(stack-kits v0.5.0 실측:` | `(하네스 레포 \`kits/react-vite\` 실측:` |
   | `be/kotlin-spring/rules/spring-api.md:15` | `(stack-kits v0.2.0 kotlin-spring · fullstack/apps/api 실측` | `(하네스 레포 \`kits/kotlin-spring\` · \`kits/fullstack/apps/api\` 실측` |
   | `be/kotlin-spring/rules/spring-api.md:20` | `(stack-kits \`kotlin-spring\`의` | `(하네스 레포 \`kits/kotlin-spring\`의` |
   | `README.md:18` · `fe/rules/fsd.md:7` | `stack-kits \`fullstack\` kit의 \`apps/web/eslint.config.*\`` (fsd.md는 「kit」 뒤 「의」 없음) | `하네스 레포 \`kits/fullstack/apps/web/eslint.config.*\`` |
   | `be/kotlin-spring/pack.md:10` | `(stack-kits README)` | `(하네스 레포 \`kits/README.md\`)` |
   | `be/kotlin-spring/rules/kotlin.md:16` · `:17` · `fe/nextjs/pack.md:11` | `stack-kits 실측` | `kit 실측(하네스 레포 \`kits/<그 kit>\`)` — 날짜는 그대로 둔다 |

   - 문장의 나머지는 고치지 않는다. 표의 「지금」 글자가 그 줄에 없으면 멈추고 검증 세션에 알린다
3. `README.md:155` 「함께 쓰는 레포」: stack-kits 링크를 빼고 「코드 뼈대는 이 레포 `kits/`(`/project-new`가 쓴다)」로 바꾼다. claude-dotfiles 부분은 그대로 둔다(home PR 몫)
4. `docs/design-notes.md:64`: 「별도 공개 레포 `jtwjs/stack-kits`」를 「이 레포 `kits/`(2026-12 stack-kits에서 옮김, ADR-071)」로 바꾼다. 문장의 나머지(kit CI 이유)는 그대로 둔다
- CRITICAL: 플러그인 글에서 이 레포 ADR을 가리키면 「하네스 레포 ADR-071」 꼴로 쓴다(`hooks/tests/adr-prefix.sh` AC-1)
- CRITICAL: 플러그인 파일이 개발 쪽 파일을 불러오지 않는다. 이 step은 글자 인용만 바꾼다

## Acceptance Criteria

- `verify."$step".test` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: 해당 없음: 값 한 줄 교체 — 빈 값 · 키 없음 갈래는 mrgi-paths step 5 · 6 테스트가 본다
  - 비정상 입력: 해당 없음: 같은 이유
  - 실패 경로: 해당 없음: 태그가 0개일 때 멈추는 갈래는 `kit-source-tags-none-exit1`(mrgi-paths)이 본다
  - 상태 전이: `paths-get-real-contract`(계약 kit 주소가 stack-kits → `jtwjs/claude-harness/kits` · 접두 `kits-v`)
  - 동시성: 해당 없음: 읽기만 한다
- 본 동작: `paths-get-real-contract`
- 설계서 「테스트 표 줄」의 `kits-layout.sh` 계약 확인은 `paths-get-real-contract`와 같은 값을 다시 보므로 한 곳(이 테스트)에만 둔다

## 검증 절차

1. 검증 세션이 판정 스크립트 둘을 돈다. 구현 세션은 테스트를 돌리지 않는다.
2. 아키텍처 대조 — 플러그인 안 `stack-kits` 글자 0줄(`paths.json` 포함), kit 버전 인용(`v0.[0-9].[0-9]` 앞에 kit 이름) 0줄. 검증 세션이 grep으로 잰다.
3. 결과는 검증 세션이 `phases/mrgi-kits/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/` · `docs/changes/`)은 고치지 않는다. `docs/bek-2026-12-10/`의 stack-kits 글자도 그대로 둔다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다.
- `kits/` 아래 파일은 이 step에서 고치지 않는다.
