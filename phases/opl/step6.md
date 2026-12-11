# Step 6: doctor-sdd

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/opl-2026-12-11/{DESIGN-DOC,PRD,ARCHITECTURE,ADR}.md`(설계서 「8. 상황별 동작」 「하네스 점검」 · 「sdd 설계」 두 행)
- 고칠 파일: `plugins/claude-harness/skills/harness-doctor/SKILL.md` 7-a 장부 두 줄 · `plugins/claude-harness/skills/sdd/references/design.md` 「설계서 순서」 4 「AI 재검토」 · `plugins/claude-harness/skills/sdd/references/interview.md` 3번 장부 줄
- step 4 산출물 `plugins/claude-harness/agents/ledger-reviewer.md`(입력 이름)
- 이 파일들을 읽는 기존 테스트(고치지 않는다, 계속 통과해야 한다): `hooks/tests/sdd-entry-size.sh`(첫 진입 묶음 글자 수 합 상한 13000, 14094ac 기준 12202 — 남은 칸 798자) · `hooks/tests/design-doc-check.sh`(`design.md`의 설계서 틀 울타리를 읽는다)

## 의도

- 채우는 수용 조건: AC-5(운영 장부 없음 ⚠️ · 「미정: 배포 전」 빼고 세기), AC-6의 sdd 몫(설계서 AI 재검토에서 층마다 나란히)
- 이유: 점검이 「배포 전」 칸을 미정으로 세면 배포 안 하는 레포가 늘 경고를 받는다(하네스 레포 ADR-055 D6). 장부 ❌가 구현 전에 사람 결정으로 올라가게 한다(D10)
- tdd: false — 스킬 글 변경이다

## 작업

1. `harness-doctor/SKILL.md` 7-a
   - 「장부 없음」 줄에 한 문장: 팩과 상관없이 `.claude/rules/operations.md`가 없으면 ⚠️ 「장부 없음」(운영)
   - 「미정」 개수 줄: 층에 운영(`operations.md`)을 더한다. 「미정: 배포 전」은 「미정」 수에 넣지 않고 「배포 전」 수로 따로 적는다
2. `sdd/references/design.md` 「설계서 순서」 4 「AI 재검토」 끝에 한 문장: 레포에 장부가 있고 이번 변경이 닿는 층이 있으면 층마다 `ledger-reviewer`를 나란히 부르고(범위는 큰 틀 체크리스트로 고른 묶음), ❌는 「9. 열린 질문」 번호 질문으로 올린다. 장부가 없으면 부르지 않는다
3. `sdd/references/interview.md` 3번 첫 하위 줄: 「프론트 · 백엔드 과제이고 레포에 장부(`.claude/rules/frontend*.md` · `backend*.md`)가 있으면」을 운영 장부까지 넓힌다(배포 · 운영에 닿는 과제 · `operations.md`). 더하는 글자는 100자 이하로 한다(첫 진입 묶음 상한)

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다(`sdd-entry-size.sh` · `design-doc-check.sh` 포함)
- 검증 세션 대조: AC-5 두 요소 · design.md 재검토 문장(층마다 나란히 · 범위 · ❌ → 열린 질문 · 장부 없으면 안 부름) · interview.md 운영 장부

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트를 돌리지 않는다.
2. 결과는 검증 세션이 판정 스크립트 뒤 `phases/opl/index.json`의 이 step에 적는다.

## 금지사항

- 플러그인 글에서 ADR을 가리킬 때는 「하네스 레포 ADR-055 Dn」처럼 앞에 「하네스 레포」를 붙인다(`hooks/tests/adr-prefix.sh`).
- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지. `sdd-review` 체크리스트는 고치지 않는다(하네스 레포 ADR-055 D8).
- 쌓기만 하는 기록은 고치지 않는다. `~/.claude` 아래를 읽지 않는다.
- 장부 틀 · 에이전트 · harness-init 글은 고치지 않는다. `.claude/rules/` · `CLAUDE.md`는 고치지 않는다.
