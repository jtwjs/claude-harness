# Step 6: real-env-weekly

## 읽어야 할 파일

- CLAUDE.md, docs/wrv-2026-12-14/{PRD,ARCHITECTURE,ADR}.md
- `plugins/claude-harness/skills/explain/SKILL.md` 「주간 복습」 절(step 5 결과)
- 설계서 `docs/wrv-2026-12-14/DESIGN-DOC.md` 「맥락」의 W50 주제 목록 · 주제별 비포

## 의도

- 채우는 수용 조건: AC-10 — 새 꼴로 실제 주간 복습 HTML 한 장을 만들어 검사를 통과시키고, 렌더 화면을 Aside로 한 번 연다. 비포와 같은 잣대(자기 카드가 있는 주제 수 · 문항이 2개 이상인 주제 수)로 센다
- kind: measure · tdd: false — 검증 세션이 돈다. 구현 세션에 넘기지 않는다

## 작업

1. 스크래치 폴더에 W50 주제 17개 목록 파일을 ADR-058 결정 1 꼴로 쓴다. 후 줄 · 헷갈린 곳 · 틀린 기록은 노트 저장소를 읽지 않고 빈 값으로 둔다(트랙은 볼트를 읽지 않는다). 그래서 후 줄 원문 대조는 이 실측에서 안 잰다고 summary에 적는다
2. 이 레포의 플러그인 글(`plugins/claude-harness/skills/explain/SKILL.md` 「주간 복습」 절)대로 HTML 한 장을 만든다. 저장 경로는 `learn_path.py new weekly-review-2026-w50-check`(실측용 이름)
3. `python3 plugins/claude-harness/skills/explain/scripts/learn_check.py <경로> --topics <목록 파일>` 출력과 종료 코드를 summary에 남긴다
4. 자기 카드가 있는 주제 수 · 문항이 2개 이상인 주제 수 · 장 수 · 그림 수 · 문항 수를 세어 비포(설계서 「맥락」)와 나란히 적는다. 장 수가 비기능 가정(60장 이하)을 넘는지도 적는다
5. `aside guide`를 읽은 뒤 Aside로 그 HTML을 한 번 열어 표 · 카드 한 장 · 퀴즈 한 장을 찍는다. 문항 하나를 풀고 결과 줄이 `explain 학습용 결과 · <파일> · …`이고 꼬리가 없는지 본다. Aside가 안 되면 다른 브라우저로 넘어가지 않고 「렌더 못 함: 이유」를 적는다
6. 저장 폴더의 실측 HTML은 지우지 않는다(만든 지 14일 안 된 파일은 지우지 않는다는 지시문 줄)

## Acceptance Criteria

- 검사 종료 0
- 자기 카드가 있는 주제 17/17 · 문항이 2개 이상인 주제 17/17
- Aside 화면에서 표 · 카드 · 퀴즈가 보이고, 결과 줄에 꼬리가 없다 👤 그 주 주제가 빠짐없이 나오나 · 훑기 쉬운가 · 퀴즈가 충분한가 — 사람 판정은 지휘가 받는다

## 검증 절차

1. 검증 세션이 위 작업을 돌리고 실행한 명령 · 출력을 `phases/wrv/index.json` step 6 `summary`에 남긴다.
2. 실패를 찾으면 수정 step을 더한다.

## 금지사항

- 노트 저장소(볼트)를 읽거나 쓰지 않는다.
- Chrome 확장 · 헤드리스 Chrome을 쓰지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
