# Step 5: install-flow

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/opl-2026-12-11/{DESIGN-DOC,PRD,ARCHITECTURE,ADR}.md`(설계서 「8. 상황별 동작」 · 「10. 상세 설계」의 「초기 설정 운영 장부 절차」가 이 step의 정본이다)
- 고칠 파일: `plugins/claude-harness/skills/harness-init/SKILL.md` — frontmatter `allowed-tools` · §0 업그레이드 표 「장부」 행 · §2-c 확인받기 후보(배포 잡 찾기, 고치지 않고 가리키기만) · §4 「장부」 절(층 표 · 1~10번) · §7 「비어 있는 칸」
- step 2~4 산출물: `plugins/claude-harness/templates/stacks/ops/ledger/operations.md`(`paths:` 주석) · `ops/ledger/checkpoints.md` · `plugins/claude-harness/agents/ledger-reviewer.md`(입력 이름)
- 이 파일을 읽는 기존 테스트(고치지 않는다, 계속 통과해야 한다): `hooks/tests/secret-scan.sh`(§0 업그레이드 표의 CI 행 · `.gitignore` 행 · 「CI는 다시 하지 않는다」 글자) · `hooks/tests/fill-ci.sh`(fill_ci.py 부르는 줄)

## 의도

- 채우는 수용 조건: AC-4(팩과 상관없는 깔기 · 배포 흔적 판정 · 「미정: 배포 전」 · 갈래 · 업그레이드 · 「장부 없음」), AC-6의 초기 설정 몫(마무리 확인에서 층마다 나란히 부른다)
- 이유: 팩이 없는 레포도 운영 장부를 받게 하고(하네스 레포 ADR-055 D6), 장부를 쓴 메인 세션이 아닌 에이전트가 채점하게 한다(D3)
- tdd: false — 스킬 글 변경이다

## 작업

1. frontmatter `allowed-tools`에 `Agent`를 더한다(마무리 확인에서 검토 에이전트를 부른다)
2. §4 「장부」 절
   - 첫 문단: 프론트 · 백엔드 장부는 팩이 판정된 뒤 쓰고, 운영 장부는 팩과 상관없이 모든 레포에 쓴다. 정본 가리킴에 하네스 레포 ADR-055를 더한다
   - 층 표에 운영 행: 틀 `ops/ledger/operations.md` · 레포 사본 `operations.md`
   - 1번 앞에 「0. 배포 흔적」 한 줄을 둔다: 설계서 「8. 상황별 동작」 「배포 흔적 판정」 목록으로 찾는다(워크플로 배포 잡은 §2-c와 같은 찾기). 흔적이 없으면 운영 장부는 틀을 깔고 결정 칸을 전부 「미정: 배포 전」으로 둔다. 갈래 질문에 넣지 않는다. 흔적이 있으면 운영 장부도 1번 갈래 질문(레포마다 한 번)의 답으로 쓴다
   - 4번(기존)에 운영 한 줄: 배포 파일에서 결정과 근거 경로를 적는다
   - 7번(쓰기)에 운영 한 줄: `paths:`는 틀 주석의 기본값에서 시작해 레포에서 찾은 배포 파일이 걸리는지 보고 고친다
   - 8번(확인)을 바꾼다: 깐 층마다 `ledger-reviewer` 에이전트를 나란히 부른다. 입력은 층 · 레포 사본 경로 · 그 층 `checkpoints.md` · 그 층 틀 · 범위 「전체」. 결과(기준마다 ✅ · ❌ · 「배포 전」 수)를 쓰기 승인 diff와 같이 보인다. ❌는 고치거나 「미정」으로 남긴 이유를 적는다. `ledger-lenses.md` 한 번 보기와 「🙋 승인 뒤에만 쓴다」는 그대로 둔다
   - 9번(크기)에 운영 한 줄: ≈4KB를 넘어도 나누지 않고 끝 보고에 바이트를 적는다
   - 10번(AGENTS.md)에 운영 한 줄: 「배포 파일을 고치기 전에 `.claude/rules/operations.md`를 읽는다」
3. §0 업그레이드 표 「장부」 행: 첫 칸에 `operations.md`를 더한다. 운영 장부가 없으면 깔지 묻는다(§4 갈래). 거절하면 끝 보고에 「장부 없음」. 레포 BE · FE 장부에 옮긴 칸(하네스 레포 ADR-055 D1의 6곳)이 채워져 있으면 그 값을 운영 장부 칸으로 옮기고 원래 행을 「규칙 따름」 한 줄로 바꾸자고 보인다. 🙋 승인 뒤에만 쓰고, 거절하면 두 곳에 그대로 둔다. 다른 행 글자는 바꾸지 않는다
4. §7 「비어 있는 칸」의 장부 없음 괄호에 「운영 장부 `.claude/rules/operations.md` 없음」을 더한다

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다(`secret-scan.sh` · `fill-ci.sh` 포함)
- 검증 세션 대조: AC-4 여섯 요소 · 8번의 에이전트 부르기와 입력 넷 · `allowed-tools`에 `Agent` · 업그레이드 옮긴 칸 승인 뒤 쓰기

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트를 돌리지 않는다.
2. 결과는 검증 세션이 판정 스크립트 뒤 `phases/opl/index.json`의 이 step에 적는다.

## 금지사항

- 플러그인 글에서 ADR을 가리킬 때는 「하네스 레포 ADR-055」처럼 앞에 「하네스 레포」를 붙인다(`hooks/tests/adr-prefix.sh`).
- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지. §2-c 확인받기 후보 절은 고치지 않는다(가리키기만).
- 쌓기만 하는 기록은 고치지 않는다. `~/.claude` 아래를 읽지 않는다.
- 장부 틀 · 에이전트 · harness-doctor · sdd 글은 고치지 않는다. `.claude/rules/` · `CLAUDE.md`는 고치지 않는다.
