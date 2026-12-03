# Step 7: doctor-sdd-readme

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/ledger-2026-12-03/{DESIGN-DOC,PRD,ARCHITECTURE,ADR}.md`. 설계서 「8. 상황별 동작」의 `harness-doctor` 7-a · 「린트가 막는다」 · `sdd` 행과 ADR-032 D2 · D3이 이 step의 정본이다
- `plugins/claude-harness/skills/harness-doctor/SKILL.md` 64줄 (고칠 곳: 7-a)
- `plugins/claude-harness/skills/sdd/references/design.md` 「순서」 3 (고칠 곳)
- 루트 `README.md` 「설치하면 생기는 것」 표 (고칠 곳)
- `plugins/claude-harness/templates/stacks/README.md` (판정표 · 옮김표 · 장부 절. 읽기만)

## 의도

- 채우는 수용 조건: AC-8(7-a) · AC-11(`sdd` 장부 연결) · AC-13(README 장부 행)
- 이유: 깐 레포가 옛 팩 id · 빠진 공통 규칙 · 장부 없음 · 빠진 린트를 모르고 지나가지 않게 하고, 설계 때 장부를 읽는 길을 연다.
- tdd: false — 스킬 · README 글 변경이라 문구 테스트를 두지 않는다. README 목차는 기존 `readme-index` 테스트가 본다

## 작업

1. `harness-doctor` 7-a에 다섯 가지를 더한다. 이 스킬은 쓰지 않는다(보고만)
   - `stacks.packs`에 옮김표의 옛 팩 id가 있으면 ⚠️ — `harness-init` 업그레이드 모드로 옮긴다고 적는다
   - 프론트 팩(`fe/…`)인데 공통 층 `fe/rules/` 규칙이 `.claude/rules/`에 없으면 ⚠️(파일 이름 목록). `fsd.md`는 FSD 레포만, `e2e.md`는 Playwright가 있을 때만 센다
   - 프론트 팩인데 `.claude/rules/frontend.md`(나눈 파일 포함)가 없으면 ⚠️
   - 장부 「미정」 개수를 수치로 적는다(⚠️ 아님)
   - 레포 `.claude/rules/`의 「린트가 막는 것 · 못 막는 것」 절에서 「막는다」로 적힌 규칙 이름이 레포 `eslint.config.*`에 없으면 ⚠️ 목록으로 낸다. 설정 파일은 쓰지 않는다. `eslint.config.*`가 없으면 「린트 설정 없음 — 막는다고 적힌 줄은 리뷰로 본다」 한 줄
2. `sdd/references/design.md` 「순서」 3 아래 불렛 하나(ADR-032 D2): 프론트 과제이고 레포에 `.claude/rules/frontend.md`가 있으면 설계를 시작할 때 그 파일을 직접 읽고, 이번 변경이 건드리는 항목만 확인한다. 항목이 「미정」이면 설계서 「9. 열린 질문」으로 정한다. 결정을 바꿔야 하면 ADR과 장부를 같은 PR에서 고친다. 과제마다 장부를 만들지 않는다. 장부가 없으면 지금처럼 진행한다(만드는 자리는 `harness-init`)
3. 루트 `README.md` 「설치하면 생기는 것」 표에 행 하나: `.claude/rules/frontend.md` · 프론트 팩 레포만. 이 레포의 프론트 구현 방법 결정 장부 — 프론트 파일을 만질 때 실린다

강조어 대신 평범한 문장으로 쓴다. 플러그인 글에서 하네스 레포 개발 쪽 파일을 가리키지 않는다.

## Acceptance Criteria

- `bash hooks/test.sh --since $(git merge-base HEAD origin/main)` 통과(`readme-index` 포함). 이 레포에는 typecheck · build가 없다
- `grep -n 'frontend.md' plugins/claude-harness/skills/harness-doctor/SKILL.md plugins/claude-harness/skills/sdd/references/design.md README.md` 파일마다 1건 이상
- `grep -n '미정' plugins/claude-harness/skills/harness-doctor/SKILL.md` 1건 이상
- `python3 plugins/claude-harness/skills/sdd/scripts/design_doc_check.py docs/ledger-2026-12-03/DESIGN-DOC.md` → `칸 순서 통과: 19칸`

## 검증 절차

1. 위 AC 명령을 실제 실행한다.
2. 설계서 「8. 상황별 동작」의 해당 행과 대조한다. `harness-doctor`에 Write가 생기지 않았는지 본다.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/ledger-fe/index.json`에 적는다. 구현 세션은 적지 않는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다.
- `design.md`의 「설계서 틀」 블록은 이 step에서 고치지 않는다(step 8, 별도 커밋). `harness-doctor`의 `allowed-tools`는 바꾸지 않는다.
- 레포에 사람 이름 · 실제 홈 경로 · 지휘 자리 내용을 쓰지 않는다.
- 멈춤 조건: 문서에 없는 설계 결정이 필요하면 멈추고 이유를 검증 세션에 보낸다.
