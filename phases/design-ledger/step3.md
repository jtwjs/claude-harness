# Step 3: install-ledger

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-tmp-design-led-2026-12-25/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-1, AC-2
- docs/plans/plugin-tmp-design-led-2026-12-25/ARCHITECTURE.md: 「상세 설계」의 화면이 있나 · 묻는 것 · 「불변 규칙」의 R-3 · R-8
- docs/plans/plugin-tmp-design-led-2026-12-25/ADR.md: 디자인 장부의 자리와 이름
- plugins/claude-harness/skills/harness-init/SKILL.md: 「장부」 절과 §0 업그레이드 표
- plugins/claude-harness/templates/stacks/README.md: 「팩 구성」 · 「장부」

## 의도

- 채우는 수용 조건: AC-1, AC-2. 화면이 있는 레포만 장부를 받는다

## 작업

- `plugins/claude-harness/templates/stacks/README.md`: 「팩 구성」 나무에 `design/` 층(장부 틀 · 채점 기준만, 팩 없음)을 더한다. 「장부」 목록에 한 줄을 더한다: `- 디자인: 레포 `.claude/rules/design.md`. 틀은 `design/ledger/design.md`, 채점 기준은 `design/ledger/checkpoints.md`다. 팩과 상관없이 화면이 있는 레포에만 깐다. 화면을 넘는 디자인 결정만 적는다(하네스 레포 ADR-126)`
- `plugins/claude-harness/skills/harness-init/SKILL.md`
  - 층 표에 `| 디자인 | `design/ledger/design.md` | `design.md` |`
  - 「장부」 절에 「화면이 있나」 묶음: `package.json`에 화면 프레임워크(react · next · vue · svelte · angular 같은 것)가 있는 앱 폴더가 있으면 있다. 없으면 깔지도 묻지도 않는다. 애매하면 한 번 묻고, 답이 없으면 깔지 않는다
  - 처음 갈래: 「누가 쓰는 화면인가(나만 · 다른 사람도)」 하나만 묻는다. 「나만」이면 접근성 · 말투 · 피할 말 칸을 「해당 없음: 혼자 쓰는 도구」로 적고 나머지는 「미정」이다. 답이 없으면 모두 「미정」이다. 문서가 있으면 문서의 결정을 먼저 적는다
  - 기존 갈래: 지금 4번 그대로다. 이 물음을 쓰지 않는다
  - 같은 이름 파일이 있고 제목이 `# 디자인 장부`가 아니면, 덮지 않고 그 파일이 장부로 읽혀 규칙 검사에서 빠진다고 알린다. 이름을 바꿀지는 사용자가 정한다
  - `paths:`를 채울 때 `.claude/design/**`에는 root를 붙이지 않는다
  - AGENTS.md 줄: 「화면을 고치기 전에 `.claude/rules/design.md`를 읽는다」
  - 업그레이드 표의 장부 행: 화면이 있고 장부가 없으면 한 번 묻는다. 거절하면 `rules.declined`에 `"design.md": "<이번 하네스 버전>"`을 적고 그 버전에서 다시 묻지 않는다. 있으면 틀에 새로 생긴 항목만 승인 뒤 「미정」으로 더한다
  - 마지막 「비어 있는 칸」: 화면이 있는데 장부가 없으면 「장부 없음(디자인)」, 화면이 없으면 「디자인 장부 없음: 화면이 없다」

- `tdd: false`: 이 레포에는 테스트가 없다(ADR-072)
- 기다림: doctor 트랙의 셋째 PR 머지. 검증 세션이 넘기기 전에는 시작하지 않는다. 줄 번호를 믿지 말고 글자로 찾는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0(이 레포의 `verify.test`)
- 화면이 있는 임시 레포와 없는 임시 레포에서 새 맥락 에이전트가 글을 따라간 결과가 AC-1 · AC-2와 같다(step 5)

## 검증 절차

1. 검증 세션이 위 명령을 돌린다. 구현 세션은 돌리지 않는다
2. ARCHITECTURE의 불변 규칙과 맞대 본다
3. 결과는 검증 세션이 `phases/design-ledger/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- 쌓기만 하는 기록(`docs/plans/` · `phases/`)은 이름을 일괄 바꿀 때도 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서는 예외다
- 공개 레포다. 사람 이름 · 홈 경로 · 지휘 자리의 기록을 쓰지 않는다
- 장부 크기 숫자 · 「2초」 · 기획 장부의 자리를 쓰지 않는다
