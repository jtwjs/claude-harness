# Step 7: smell-always

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/wf-2026-12-22/PRD.md: 「무엇을」 · 「수용 조건」의 AC-3 · AC-15
- docs/plans/wf-2026-12-22/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-5 · R-4 · 「코드 지도」의 `templates/.claude/rules/code-smells.md` · `templates/CLAUDE.md.tmpl` · `skills/harness-init/SKILL.md` · `skills/harness-doctor/SKILL.md` 줄
- docs/plans/wf-2026-12-22/ADR.md: ADR-088 냄새 목록을 늘 싣는다
- .claude/rules/non-obvious-patterns.md (이 레포의 함정 목록)

## 의도

- 채우는 수용 조건: AC-3의 바뀐 틀 · AC-15 — 냄새 파일 머리에서 경로 조건을 빼고, 그 파일을 설명 · 검사하는 네 줄을 맞춘다

## 작업

- tdd: false — 이 레포에는 테스트가 없다(ADR-072)
- 규칙 파일을 고치는 step이다. 아래 다섯 곳만, 새 글자 그대로 바꾼다
- 「늘 싣는다」의 뜻: 머리에 `paths:`가 없어 세션 시작과 압축 뒤에 실린다
- `plugins/claude-harness/templates/.claude/rules/code-smells.md` 2행 `paths: ["**/*.ts", "**/*.tsx", "**/*.js", "**/*.jsx", "**/*.mjs", "**/*.kt", "**/*.py"]` 한 줄을 지운다. `checked:` · `retired:`와 본문은 그대로
- `plugins/claude-harness/templates/CLAUDE.md.tmpl` 35행

```
지금:   - `.claude/rules/` — **자동 로드.** `paths:`에 걸리는 파일을 만질 때 들어온다
새 글자: - `.claude/rules/` — **자동 로드.** `paths:`가 없는 파일은 늘 실린다. `paths:`가 있는 파일은 거기 걸리는 파일을 만질 때 들어온다
```
- `plugins/claude-harness/skills/harness-init/SKILL.md` 211행 안의 한 구절

```
지금:   `code-smells.md`(구조 냄새 목록. 코드 파일을 만질 때 실린다)
새 글자: `code-smells.md`(구조 냄새 목록. 늘 실린다)
```
- `plugins/claude-harness/skills/harness-init/SKILL.md` 289행 안의 한 구절

```
지금:   (`non-obvious-patterns.md` · `every-change.md`만 예외 — 상시)
새 글자: (`non-obvious-patterns.md` · `every-change.md` · `code-smells.md`만 예외 — 상시)
```
- `plugins/claude-harness/skills/harness-doctor/SKILL.md` 49행 표(「상시 로드량」 행) 바로 아래, 「장부(…)는 이 권고에서 빼고」 줄 앞에 한 줄. 새 글자:

```
상시 로드량 합에서 `code-smells.md`는 뺀다. 꼴을 바꾸지 않고 통째로 늘 싣기로 정한 냄새 목록이라 `paths:`를 붙이라고 지목하지 않는다(규칙 목록 스크립트가 냄새 파일을 크기 상한에서 빼는 것과 같은 이유).
```
- 냄새 목록을 CLAUDE.md 틀에 옮겨 적지 않는다(R-4)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(이 레포 `verify`. 테스트는 없다, ADR-072)
- `head -3 plugins/claude-harness/templates/.claude/rules/code-smells.md | grep -c '^paths:'` 0
- `grep -c '가 없는 파일은 늘 실린다' plugins/claude-harness/templates/CLAUDE.md.tmpl` 1 · `grep -c '구조 냄새 목록. 늘 실린다' plugins/claude-harness/skills/harness-init/SKILL.md` 1 · `grep -c 'every-change.md. · .code-smells.md.만 예외' plugins/claude-harness/skills/harness-init/SKILL.md` 1 · `grep -c '상시 로드량 합에서 .code-smells.md.는 뺀다' plugins/claude-harness/skills/harness-doctor/SKILL.md` 1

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
