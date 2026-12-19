# Step 2: ledger-in-flow

## 읽어야 할 파일

- `CLAUDE.md`, `.claude/rules/non-obvious-patterns.md`
- `docs/plans/flw-2026-12-19/ARCHITECTURE.md`의 「불변 규칙」과 「코드 지도: 묶음 5」
- `docs/plans/flw-2026-12-19/DESIGN-DOC.md`의 「규칙과 장부」 절
- 본보기 줄: `plugins/claude-harness/templates/stacks/ops/ledger/operations.md:13`
- 고칠 파일(`plugins/claude-harness/` 아래): `skills/sdd/references/interview.md` · `implement.md` · `reflect.md`, `skills/sdd-plan/SKILL.md`, `templates/stacks/fe/ledger/frontend.md`, `templates/stacks/be/ledger/` 세 장, `skills/pr-write/references/body-template.md`

## 의도

- 채우는 수용 조건: AC-12. 장부의 결정이 계획 · 구현 · 회고에 닿는다.
- tdd가 false인 이유: ADR-072.

## 작업

1. `interview.md` 장부 줄: 고른 묶음을 설계서 「맥락」에 한 줄로 남긴다: `- 장부 묶음: <파일> 「<묶음>」 · …`. 장부가 있는데 걸리는 것이 없으면 `없음`이다
2. `sdd-plan/SKILL.md`
   - §1: 장부가 있으면 설계서의 「장부 묶음」 줄과 장부의 `paths:`로 step이 만지는 파일에 걸리는 묶음을 찾는다
   - step 틀 「읽어야 할 파일」: `<장부 파일>: 「<묶음>」(장부가 걸릴 때만)`. 첫 파일을 쓰기 전에 읽는다고 적는다
   - step 틀 「작업」: 걸리는 「멈춤」 줄을 글자 그대로 옮긴다. 결정 표의 값은 옮기지 않고 묶음 이름으로 가리킨다
3. `implement.md` 「② IMPLEMENT」 4번: step에 장부 묶음이 있으면 첫 파일을 쓰기 전에 읽는다. 새 파일은 쓴 뒤에야 장부가 자동으로 실리기 때문이다
4. `reflect.md`의 종류별 종착지: 「미정」 칸을 정했거나 장부의 결정이 바뀌었으면 같은 PR에서 장부를 고친다. 규칙 후보로 모으지 않는다. 그 PR은 사람이 머지한다
5. 프론트 장부 틀과 백엔드 장부 틀 셋의 머리 글에 본보기 줄을 그대로 더한다
6. `body-template.md` 「배포 뒤 볼 것」: 배포에 닿는 변경이면 설계서 「배포와 롤백」에서 뽑고, 운영 장부가 있으면 되돌리는 기준과 알림을 줄마다 가리킨다고 주석에 적는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 「방금 쓴 파일이」 줄이 장부 틀 다섯 장에 하나씩 있다
- step 틀에 장부 묶음과 「멈춤」 자리가 있다

## 검증 절차

1. 검증 세션이 위 명령과 글 대조를 한다. 구현 세션은 문법 검사만 돌린다.
2. 결과는 검증 세션이 `phases/flw-fresh-eyes/index.json`에 적는다.

## 금지사항

- 묶음 6(카탈로그)과 5단계(`harness-doctor` · 「남은 지적 파일」 이름 · 리뷰어 재설계)의 몫을 고치지 않는다.
- 새 훅과 테스트를 만들지 않는다. 규칙 파일, `docs/plans/`, `phases/`, 소유 경로 밖을 고치지 않는다. hook 우회 금지. `~/.claude` 아래를 읽지 않는다.
