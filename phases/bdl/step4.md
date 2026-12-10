# Step 4: ledger-lenses

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/bdl-2026-12-10/{DESIGN-DOC,PRD,ARCHITECTURE,ADR}.md` (설계서 「질문 재료 3」의 큰 틀 체크리스트 초안 표와 「최종 장부 구성(답 반영)」이 정본이다)
- step 2 · 3이 만든 장부 틀: `plugins/claude-harness/templates/stacks/be/ledger/backend*.md` · `fe/ledger/frontend.md` (묶음 이름을 그대로 옮길 곳)
- `plugins/claude-harness/templates/stacks/README.md` (한 줄 더할 곳)

## 의도

- 채우는 수용 조건: AC-12(관점마다 맡는 장부 · 묶음, 없는 묶음을 가리키지 않음)
- 이유: 과제마다 볼 관점을 고르는 지도다. 확인 포인트(장부를 다 쓴 뒤 한 번)와 쓰는 때가 달라 따로 둔다(ADR-052 D5).
- tdd: false — 글 한 장이고 「필요한 테스트」 (가)~(바)에 걸리는 동작이 없다. 묶음 이름 대조는 검증 세션이 한다.

## 작업

1. `plugins/claude-harness/templates/stacks/ledger-lenses.md`를 새로 만든다. `rules/` 밖이고 `paths:`가 없다(레포에 복사하지 않는다).
   - 머리 단락: 무엇인지(관점 → 장부 묶음 지도) · 언제 쓰나(`sdd` 설계를 시작할 때 훑어 이번 변경이 건드리는 관점을 고르고, 그 묶음만 장부에서 읽는다 · `harness-init`이 장부를 다 쓴 뒤 빠진 관점이 없는지 한 번) · 확인 포인트와 다른 점 한 줄 · 레포에 복사하지 않는다
   - 표 `| 관점 | 묻는 것 | 프론트 장부 묶음 | 백엔드 장부 묶음 |`. 관점: 사용자 행동 분석 · 보안 · 성능 · 데이터 정합성 · 오류와 실패 · 외부 연동 · 테스트 · 배포와 되돌리기 · 관측 · 비용과 복구. 묶음 칸은 `<파일> 「<묶음>」` 꼴로 실제 틀의 묶음 제목 글자 그대로 쓴다(예: `backend-ops.md 「조용한 장애」`). 그 층에 맡는 묶음이 없으면 「없음」
   - 「묻는 것」은 질문 문장 하나다. 사례 · 이름을 쓰지 않는다
2. `stacks/README.md` 「장부」 절 끝에 한 줄: 큰 틀 체크리스트는 `ledger-lenses.md`, 레포에 복사하지 않는다(ADR-052 D5)

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다
- 검증 세션 대조: 표의 묶음 칸마다 그 파일에 같은 제목의 묶음이 있다(AC-12). 관점 열이 설계서 질문 재료 3 표의 여덟 관점을 다 덮는다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트를 돌리지 않는다.
2. 결과는 검증 세션이 `phases/bdl/index.json`의 이 step에 적는다.

## 금지사항

- 플러그인 글(`plugins/claude-harness/**`)에서 ADR을 가리킬 때는 「하네스 레포 ADR-052 Dn」처럼 앞에 「하네스 레포」를 붙인다(`hooks/tests/adr-prefix.sh`가 막는다). step 파일의 「ADR-052 Dn」은 줄인 표기다.
- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(`docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서는 예외다.
- 장부 틀은 이 step에서 고치지 않는다. 묶음 이름이 안 맞으면 체크리스트 쪽을 맞춘다.
