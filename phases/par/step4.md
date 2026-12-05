# Step 4: glossary

## 읽어야 할 파일

- CLAUDE.md, docs/par-2026-12-06/{PRD,ARCHITECTURE,ADR}.md (ADR-038 결정 9 · 10), DESIGN-DOC.md 「10. 상세 설계」 용어집 틀 줄
- `plugins/claude-harness/skills/harness-init/SKILL.md` — §4 「기본 7」(:146-153) · §0 업그레이드 모드 표(:64-77)
- `plugins/claude-harness/skills/harness-doctor/SKILL.md` — §3 빈 축적소(:31-35)
- `plugins/claude-harness/skills/sdd/references/design.md` — :30(흐린 말 · PRD 키워드 표) · :185(PRD 키워드 칸 「레포에 따로 용어집 파일은 두지 않는다」)
- `docs/design-tools-2026-11-25/ADR.md` — ADR-017 머리 줄들 · D2a(:20)
- 따를 꼴: `plugins/claude-harness/templates/.claude/rules/non-obvious-patterns.md`(템플릿 머리 설명 꼴)

## 의도

- 채우는 수용 조건: AC-9 — 대상 레포 용어 정본을 `docs/glossary.md` 한 장으로 두고 설치 · 점검 · 설계 절차가 그것을 쓰게

## 작업

- 새 파일 `plugins/claude-harness/templates/docs/glossary.md`: 제목 · 한 줄 설명(이 레포의 용어 정본. 기능 PRD 키워드 표는 용어를 다시 정의하지 않고 여기 항목을 가리킨다. 새 용어는 그 기능 PR에서 더한다) · 표 머리 `| 용어 | 뜻 | 처음 쓴 기능 |` · 빈 행 없음
- `harness-init` §4: 「기본 7」을 「기본 8」로 하고 `docs/glossary.md`(템플릿 틀, 이미 있으면 덮지 않는다) 줄을 더한다. §0 업그레이드 모드 표에 행 하나: `docs/glossary.md`가 없으면 깔지 묻는다(🙋), 있으면 고치지 않는다
- `harness-doctor` §3: `docs/glossary.md`가 없거나 표에 항목이 0이면 ⚠️(고칠 길: `harness-init` 업그레이드 모드). 읽기만 한다
- `design.md` :185 PRD 키워드 칸: 「레포에 따로 용어집 파일은 두지 않는다 — …」를 「용어 정본은 레포 `docs/glossary.md`다. 키워드 표는 용어를 다시 정의하지 않고 용어집 항목을 가리킨다. 새 용어는 이 기능 PR에서 검증 세션이 용어집에 더한다(하네스 레포 ADR-038)」로. :30의 「정해진 이름은 PRD 키워드 표에 적는다」도 같은 뜻으로 맞춘다
- ADR-017 머리에 갱신 줄 하나: 「갱신: ADR-038(…, 2026-12-06, 사용자)이 D2a를 뒤집는다. 대상 레포 `docs/glossary.md` 한 장이 용어 정본이고, PRD 키워드 표는 그 항목을 가리킨다. 근거 `docs/par-2026-12-06/ADR.md`」. 본문 표는 고치지 않는다
- 새 파일 `docs/glossary.md`(이 하네스 레포): 템플릿 꼴로, 하네스 글이 쓰는 핵심 용어를 뜻 한 줄씩 — 나눔 모드 · 하나 모드 · 검증 세션 · 구현 세션 · 창구 세션 · 지휘 · 트랙 · phase · step · 설계서 · 세 장 · 판정 스크립트 · 실제 환경 step · 트랙 worktree · phase worktree. 뜻은 `sdd` · `conductor` 글의 정의를 옮기고 지어내지 않는다. 「처음 쓴 기능」 칸은 모르면 「—」
- (step 3에서 넘어옴) 구현 세션 이름 규칙 맞추기: `templates/.claude/references/track-brief.md:18` 「구현 `-impl`」과 `templates/.claude/references/tracks.md:23` `<레포>-<층>-<기능>-impl`에 「동시에 더 열면 `-impl2`(하네스 레포 ADR-038)」를 덧붙인다
- 고친 뒤 이 grep 출력을 끝 메시지에 붙인다: `grep -rn "용어집 파일은 두지 않는다\|용어집 파일을 두지 않는다" plugins/claude-harness`

## Acceptance Criteria

- `verify.test` 통과 — 검증 세션이 판정한다(`$step.test`)
- `tdd: false` 이유: 스킬 · 템플릿 글과 새 문서 파일뿐이다. 판정은 grep 출력과 사람이 읽기

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조 — `docs/par-2026-12-06/ARCHITECTURE.md` 불변 규칙.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/par/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다. ADR-017은 머리 갱신 줄 하나만 더한다.
- 공개 레포다. 사람 이름 · 개인 경로를 쓰지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
