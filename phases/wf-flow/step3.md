# Step 3: shared-procedures

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/wf-2026-12-22/PRD.md: 「무엇을」 · 「수용 조건」의 AC-12
- docs/plans/wf-2026-12-22/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-5 · 「코드 지도」의 `docs/procedures.md`(플러그인) · `skills/how · request-map · tutorial · ledger-audit` 줄
- .claude/rules/non-obvious-patterns.md (이 레포의 함정 목록)

## 의도

- 채우는 수용 조건: AC-12 — 「안 읽은 곳」 · 「어디에 두나」 쓰는 법을 한 글에 두고 스킬은 그 절을 가리킨다

## 작업

- tdd: false — 이 레포에는 테스트가 없다(ADR-072)
- 새 파일 `plugins/claude-harness/docs/procedures.md`:
  - 제목 `# 공용 절차`와 「둘 이상의 스킬이 읽는 절차를 둔다. 스킬은 절 이름으로 가리킨다」 한 줄
  - `## 안 읽은 곳 적기`: `plugins/claude-harness/skills/how/SKILL.md` 「## 안 읽은 곳」 절의 목록 다섯 줄(무엇을 적나 · 한 줄 꼴 · `[추정]` · 5줄까지 · 다 읽었으면)을 글자 그대로 옮긴다. 이유 문장 「읽지 않은 곳을 밝히지 않으면 사람은 설명이 전체를 덮는다고 읽는다」도 옮긴다. 「답 끝, … 앞에 이 칸을 둔다」 자리 문장은 옮기지 않는다(자리는 스킬마다 다르다)
  - `## 둘 자리 찾기`: how 「## 어디에 두나」 절의 문단을 글자 그대로 옮긴다
- `plugins/claude-harness/skills/how/SKILL.md`: 「## 안 읽은 곳」 절은 제목과 자리 문장만 남긴다. 자리 문장 새 글자: 「답 끝, 「`sdd`로 이어갈까요?」 줄이 있으면 그 줄 바로 앞에 이 칸을 같은 제목으로 둔다. 두 갈래 모두 같다. 쓰는 법은 `${CLAUDE_PLUGIN_ROOT}/docs/procedures.md` 「안 읽은 곳 적기」다.」 「## 어디에 두나」 절 본문은 「`${CLAUDE_PLUGIN_ROOT}/docs/procedures.md` 「둘 자리 찾기」대로 답한다.」 한 줄로 줄인다
- `plugins/claude-harness/skills/request-map/SKILL.md:66 · 68`: `skills/how/SKILL.md` 「어디에 두나」 → `docs/procedures.md` 「둘 자리 찾기」, 「안 읽은 곳」 규칙 → `docs/procedures.md` 「안 읽은 곳 적기」. 66행의 how 「어떻게 도나」 가리킴은 그대로
- `plugins/claude-harness/skills/tutorial/SKILL.md:95`와 `plugins/claude-harness/skills/tutorial/assets/tutorial-template.html:624` 주석: 같은 식으로 `docs/procedures.md` 「안 읽은 곳 적기」를 가리킨다. 32행의 how 「어떻게 도나」 가리킴은 그대로
- `plugins/claude-harness/skills/ledger-audit/SKILL.md`: 결과 틀 설명의 「검토 전에 머리 · as-is · 멈춤 위반 · 다른 레포에서 볼 것 · 안 읽은 곳을 한 번 쓴다.」 줄 끝에 「안 읽은 곳 쓰는 법은 `${CLAUDE_PLUGIN_ROOT}/docs/procedures.md` 「안 읽은 곳 적기」다.」를 붙인다. 97 · 164행의 `## 안 읽은 곳`은 결과 틀 제목이라 그대로 둔다
- how 30행 자리 문장은 위 새 글자로 바꾸며, 그 안의 「`쓴 원칙:` 줄」 가리킴도 같이 빠진다. how 40행 「끝」 절의 「쓴 원칙」 문장은 step 4가 지운다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(이 레포 `verify`. 테스트는 없다, ADR-072)
- `grep -rln '무엇을 적나: 검색 결과에 걸렸거나' plugins/claude-harness` 결과가 `plugins/claude-harness/docs/procedures.md` 하나
- `grep -rln 'docs/procedures.md' plugins/claude-harness/skills`에 how · request-map · tutorial(SKILL.md · tutorial-template.html) · ledger-audit 다섯 파일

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
