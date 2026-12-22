# Step 2: move-stage-skills

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/wf-2026-12-22/PRD.md: 「무엇을」 · 「수용 조건」의 AC-2 · AC-16
- docs/plans/wf-2026-12-22/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-5 · R-3 · 「코드 지도」의 `skills/sdd-plan` · `skills/design-*` → `skills/sdd/references/` 줄 · `skills/sdd/SKILL.md` 줄 · `templates/.claude/README.md` · 레포 `README.md` · renames.tsv 줄
- docs/plans/wf-2026-12-22/ARCHITECTURE.md: 「상세 설계」 · 「요청 하나 따라가기」
- docs/plans/wf-2026-12-22/ADR.md: ADR-089 단계 스킬을 sdd 안으로
- plugins/claude-harness/skills/harness-init/references/renames.tsv (이름표 꼴)
- .claude/rules/non-obvious-patterns.md (이 레포의 함정 목록)

## 의도

- 채우는 수용 조건: AC-2(옛 이름 0) · AC-16(단계로 바로 들어가기) — 단계 스킬 넷을 sdd 안으로 옮기고 부르던 곳을 한 단계에서 다 고친다

## 작업

- tdd: false — 이 레포에는 테스트가 없다(ADR-072)
- `git mv`로 옮긴다(이력 보존):
  - `plugins/claude-harness/skills/sdd-plan/SKILL.md` → `plugins/claude-harness/skills/sdd/references/plan.md`
  - `plugins/claude-harness/skills/design-brief/SKILL.md` → `plugins/claude-harness/skills/sdd/references/design-brief.md`
  - `plugins/claude-harness/skills/design-critique/SKILL.md` → `plugins/claude-harness/skills/sdd/references/design-critique.md`
  - `plugins/claude-harness/skills/design-critique/references/nielsen-heuristics.md` → `plugins/claude-harness/skills/sdd/references/nielsen-heuristics.md`
  - `plugins/claude-harness/skills/design-reconcile/SKILL.md` → `plugins/claude-harness/skills/sdd/references/design-reconcile.md`
  - 빈 폴더 넷은 지운다
- 옮긴 글 넷의 frontmatter(`---` 사이)를 지우고, 맨 위에 `# <단계 이름>` 제목과 「`sdd`가 <단계>에 들어갈 때 Read로 읽는다」 한 줄을 둔다. 단계 이름은 계획 · 시안 그리기 · 시안 평가 · 화면 대조다. 본문의 「이 스킬」은 「이 글」로 바꾼다
- 옛 경로 `${CLAUDE_PLUGIN_ROOT}/skills/<옛 스킬>/SKILL.md` · `skills/design-critique/references/nielsen-heuristics.md`는 새 경로로, 글 안의 옛 이름(`sdd-plan` · `design-brief` · `design-critique` · `design-reconcile`)은 읽히는 말(「계획 글」 · 「시안 그리기 글」 · 「시안 평가 글」 · 「화면 대조 글」)과 새 경로로 고친다. `§N` 절 번호는 그대로 둔다
- 고칠 곳을 먼저 다 찾는다: `git grep -nE 'sdd-plan|design-brief|design-critique|design-reconcile' -- ':!docs/plans' ':!evals/results' ':!phases' ':!docs/absorb-log.md'`. 설계 때 본 곳: `plugins/claude-harness/skills/sdd/SKILL.md` · `plugins/claude-harness/skills/sdd/references/` 안 design · flow · interview · review · implement · ship · `plugins/claude-harness/skills/conductor/references/why.md:11` · `plugins/claude-harness/templates/.claude/README.md:9-11` · 레포 `README.md:21 · 75-78` · `.gitignore:15` · `dotfiles/.gitignore:27` · `plugins/claude-harness/templates/.gitignore.append:5` · `docs/design-notes.md:50 · 55` · renames.tsv. 이 밖에 더 나오면 고치기 전에 blocked로 멈추고 목록을 보낸다
- `plugins/claude-harness/skills/sdd/SKILL.md`:
  - 「단계 → 스킬 · 체크포인트」 위 문단의 「단계 스킬은 …SKILL.md를 읽고 그대로 따른다 — 사람만 부르게 닫혀 있어(frontmatter `disable-model-invocation`) Skill 도구로 부르면 오류가 난다」를 「단계 글은 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/`에 있고 Read로 읽어 그대로 따른다」로 바꾼다. `CLAUDE_PLUGIN_ROOT` 치환 안내 문장은 남긴다
  - 표 · 한 줄 흐름 · 맨 위 「(개별 단계는 `/sdd-plan` 등으로 직접 호출도 가능.)」의 옛 경로 · 슬래시를 고친다. 맨 위 괄호는 「(단계 하나만 하려면 「단계로 바로 들어가기」.)」로
  - 「## 재개」 앞에 새 절을 둔다. 새 글자:

```
## 단계로 바로 들어가기

사람이 단계 하나만 하자고 하면(계획 · 시안 그리기 · 시안 평가 · 화면 대조) 처음부터 돌지 않고 그 단계 글부터 Read로 읽는다.

| 단계 | 읽을 글 | 그 단계가 읽는 앞 결과 |
|---|---|---|
| 계획 | `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/plan.md` | 세 장(PRD · ARCHITECTURE · ADR) |
| 시안 그리기 | `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/design-brief.md` | 세 장 |
| 시안 평가 | `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/design-critique.md` | 시안(레포 캔버스) |
| 화면 대조 | `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/design-reconcile.md` | 승인된 시안과 구현 화면 |

- 앞 결과가 없으면 무엇이 없는지 한 줄로 알리고 앞 단계로 간다. 관문(설계 확정 · 계획 승인)은 건너뛰지 않는다
- 단계가 애매하면 묻는다
```
- `plugins/claude-harness/templates/.claude/README.md` 9-11행: 「단계 스킬 `sdd-plan`은 `sdd`가 경로로 읽는다. 사람은 `/sdd-plan`」은 「계획 글은 `sdd`가 읽는다. 계획만 하려면 `sdd`에 「계획」이라고 말한다」로, 10행의 `sdd-plan` §2는 「계획 글 §2」로, 디자인 행은 「`sdd`가 시안 그리기 → 시안 평가(DESIGN) → 화면 대조(REVIEW) 글을 읽는다. 단계 하나만 하려면 `sdd`에 그 단계를 말한다」로 고친다
- 레포 `README.md` 75-78행 표의 네 행은 한 행 「단계 글 | `sdd` references의 계획 · 시안 그리기 · 시안 평가 · 화면 대조 | 설계 · 시안 · 화면 대조 단계 | `sdd`가 Read로 · 단계 하나는 `sdd`에 그 단계를 말한다」로 합친다(표 칸 수는 머리에 맞춘다). 21행 그림의 `sdd-plan`은 「계획 글」로. 65행 「스킬 26개」는 「스킬 23개」로
- `plugins/claude-harness/skills/harness-init/references/renames.tsv` 끝에 네 줄을 더한다(탭으로 나눈다, 「언제」 칸 `2026-12-22 sdd 안으로`):
  - `sdd-plan` → 「`sdd` ① 계획 PLAN(`sdd/references/plan.md`). 계획만 하려면 `sdd`에 「계획」이라고 말한다」
  - `design-brief` → 「`sdd` 디자인 트랙 시안 그리기(`sdd/references/design-brief.md`)」
  - `design-critique` → 「`sdd` 디자인 트랙 시안 평가(`sdd/references/design-critique.md`)」
  - `design-reconcile` → 「`sdd` 디자인 트랙 화면 대조(`sdd/references/design-reconcile.md`)」
  - 이미 있는 5줄(`design-plan`)과 15줄(`harness`)의 「지금」 칸에 든 `sdd-plan` · `design-*`도 같은 새 글로 고친다
- `.gitignore` · `dotfiles/.gitignore` · `plugins/claude-harness/templates/.gitignore.append`의 「(design-brief §0.5)」는 「(`sdd` 시안 그리기 글 §0.5)」로

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(이 레포 `verify`. 테스트는 없다, ADR-072)
- `git grep -nE 'sdd-plan|design-brief|design-critique|design-reconcile' -- ':!docs/plans' ':!evals/results' ':!phases' ':!docs/absorb-log.md' ':!plugins/claude-harness/skills/harness-init/references/renames.tsv' | sed -E 's#references/design-(brief|critique|reconcile)\.md##g' | grep -E 'sdd-plan|design-brief|design-critique|design-reconcile'` 1줄(닐슨 글 출처 줄의 바깥 패키지 이름). 새 경로 글자는 옛 이름이 아니라 지우고 센다(AC-2 · R-3은 옛 이름과 옛 경로를 센다). renames.tsv에는 옛 이름 칸(첫 칸)에만 남는다
- `ls plugins/claude-harness/skills/`에 `sdd-plan` · `design-brief` · `design-critique` · `design-reconcile` 없음
- `grep -c '## 단계로 바로 들어가기' plugins/claude-harness/skills/sdd/SKILL.md` 1

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 문법 검사만 돌려도 된다.
2. 아키텍처 체크리스트 대조 — docs/plans/wf-2026-12-22/ARCHITECTURE.md 「불변 규칙」.
3. 결과는 검증 세션이 `phases/wf-flow/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/` · `docs/plans/wf-2026-12-22/` · `evals/results/` · `docs/absorb-log.md`의 옛 이름)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 훅 · 스크립트(`*.py` · `*.sh`) · 에이전트 글(`plugins/claude-harness/agents/*.md`) · 이 레포 자신의 `CLAUDE.md` · `.claude/rules/`는 고치지 않는다(R-1 · R-2). 예외는 step 8의 `evals/trigger/run_trigger.py` 하나다. 고쳐야 하면 blocked로 멈춘다.
- 커밋에 사람 이름 · 개인 컴퓨터 실제 경로를 쓰지 않는다. 지시문이 고른 두 낱말(step 4가 빼는 낱말과 그 짝)도 쓰지 않는다(R-5).
