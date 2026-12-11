# Step 4: agents

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/opl-2026-12-11/{DESIGN-DOC,PRD,ARCHITECTURE,ADR}.md`(설계서 「10. 상세 설계」의 「장부 검토 에이전트 계약」 · 「코드 리뷰 멈춤 절 줄」이 이 step의 정본이다)
- 따를 꼴: `plugins/claude-harness/agents/root-cause-debugger.md`(읽기 전용 에이전트 frontmatter · 절 구성)
- 고칠 파일: `plugins/claude-harness/templates/stacks/README.md` 「장부」 절(작업 5) · `plugins/claude-harness/agents/code-reviewer.md`(절차 3 「컨텍스트」 · 「🔴 등급 재조정」) · 하네스 레포 `README.md`(「무엇이 들었나」 개수 줄 · 에이전트 표)
- step 2 · 3이 만든 채점 기준 `plugins/claude-harness/templates/stacks/{fe,be,ops}/ledger/checkpoints.md`(입력 꼴)
- `hooks/tests/readme-index.sh`(README 에이전트 목록 = `ls agents`. 고치지 않는다)
- `plugins/claude-harness/docs/principles/write-for-agents.md`

## 의도

- 채우는 수용 조건: AC-6의 에이전트 몫(읽기 도구뿐 · 입력 · 출력), AC-7(코드 리뷰 멈춤 절 줄), AC-11(README)
- 이유: 장부를 쓴 쪽이 아닌 에이전트가 채점하고(하네스 레포 ADR-055 D3), 멈춤에 걸린 변경이 머지 전에 🔴로 막히게 한다(D2 · D8)
- tdd: false — 에이전트 글 변경이다. README 목록은 이미 있는 `readme-index.sh`가 본다

## 작업

1. `plugins/claude-harness/agents/ledger-reviewer.md`를 새로 만든다.
   - frontmatter: `name: "ledger-reviewer"` · `model: sonnet` · `tools: Read, Grep, Glob` · `color` 하나. `description`은 영어 한 문장 꼴로 다른 에이전트처럼 쓰고 250바이트 이하다(세션마다 실린다). 담을 뜻: 언제 부르나(초기 설정 마무리 확인 · sdd 설계 AI 재검토, 층마다 나란히) · 무엇을 하나(채운 장부를 그 층 채점 기준으로 채점) · 읽기만 한다
   - 본문: 입력 다섯(`LAYER` · `LEDGER` · `CRITERIA` · `TEMPLATE` · `SCOPE`, 뜻은 설계서 계약 그대로) · 절차(기준마다 장부 칸을 찾아 판정, 공통 기준은 범위 안 칸마다, 「미정: 배포 전」 칸은 판정하지 않고 센다, 근거를 못 찾으면 ❌가 아니라 「해당 없음」인지 먼저 본다) · 출력(`기준 | 판정 | 근거` 표 · ❌ 수 = 공통 기준에서 ❌인 칸 수 + 다른 기준 ❌ 수 · 「배포 전」 수) · 하지 않는 것(파일을 쓰지 않는다 · 장부를 고치자고 diff를 내지 않는다 · 결정을 새로 만들지 않는다)
   - 입력이 빠지면 무엇이 없는지 보고하고 멈춘다
2. `plugins/claude-harness/agents/code-reviewer.md`를 고친다.
   - 절차 3 「컨텍스트」 아래에 장부 멈춤 절 줄을 넣는다. 설계서 「코드 리뷰 멈춤 절 줄」 1~4를 그대로 따른다: 레포 `.claude/rules/` 장부(`frontend*.md` · `backend*.md` · `operations.md`)의 `paths:`와 diff 파일을 맞춰 닿은 장부를 고른다 · 닿은 장부의 「멈춤」 절만 읽고 결정표는 읽지 않는다 · 걸리면 🔴, 증명 규칙대로 `grep` 출력을 붙인다 · 장부가 없으면 건너뛴다
   - 「🔴 등급 재조정」에 한 줄: 멈춤 절에 걸린 🔴는 내리지 않고, 「3개를 넘으면 다시 고른다」에서도 빼고 센다
   - 다른 절(증명 규칙 · 출력 형식 · 결과 줄)은 고치지 않는다
3. 하네스 레포 `README.md`: 「무엇이 들었나」의 「에이전트 5개」를 6개로, 에이전트 표에 `ledger-reviewer` 행(언제: 초기 설정 마무리 확인 · sdd 설계 재검토 때 층마다 장부를 채점할 때)을 더한다
4. 세션마다 실리는 설명 바이트를 잰다. 전과 같은 재는 법이다: `awk -F'description: ' '/^description:/{s+=length($2)} END{print s}' plugins/claude-harness/agents/*.md`. 끝 메시지에 합을 적는다(이전 1015)
5. (step 3 판정에서 더함) `plugins/claude-harness/templates/stacks/README.md` 「장부」 절: 첫 문장 「프론트 · 백엔드 구현 방법 결정」에 운영(배포 · 운영)을 더하고, 프론트 · 백엔드 줄의 「확인 포인트」를 「채점 기준」으로 바꾼다(step 3에서 checkpoints.md가 채점 기준 표가 됐다). 다른 줄은 고치지 않는다

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다(`readme-index.sh` 포함)
- 검증 세션 대조: `ledger-reviewer` 도구에 Write · Edit · Bash 없음 · 입력 다섯 · 출력 표 · 「배포 전」 수 · description ≤250바이트 · 코드 리뷰 멈춤 줄 넷 · 재조정 줄 · 다른 절 diff 0
- 설명 합 바이트(전 1015 → 후)를 `summary`에 적는다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트를 돌리지 않는다.
2. 결과는 검증 세션이 판정 스크립트 뒤 `phases/opl/index.json`의 이 step에 적는다.

## 금지사항

- 플러그인 글에서 ADR을 가리킬 때는 「하네스 레포 ADR-055 Dn」처럼 앞에 「하네스 레포」를 붙인다(`hooks/tests/adr-prefix.sh`).
- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지. 다른 에이전트 파일은 고치지 않는다.
- 쌓기만 하는 기록은 고치지 않는다. `~/.claude` 아래를 읽지 않는다.
- 장부 틀 · 스킬 글은 고치지 않는다(step 5 · 6). `.claude/rules/` · `CLAUDE.md`는 고치지 않는다.
