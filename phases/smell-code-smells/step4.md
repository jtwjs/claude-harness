# Step 4: common-rule-marks

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/smell-2026-12-21/PRD.md: 「무엇을」 · 「수용 조건」의 AC-7
- docs/plans/smell-2026-12-21/ARCHITECTURE.md: 「불변 규칙」의 R-3 · R-4 · 「코드 지도」의 `functional-programming.md` · 공용 규칙 · 「상세 설계」의 「공용 함수형 규칙 3줄」 · 「스택판 표시」 · 「냄새 예외 표시」
- docs/plans/smell-2026-12-21/ADR.md: ADR-086 스택판 잇기
- `plugins/claude-harness/templates/.claude/rules/functional-programming.md`(전체)
- `plugins/claude-harness/templates/.claude/rules/every-change.md` · `typescript.md`
- `plugins/claude-harness/templates/.claude/rules/rule-writing.md` 「쓰는 것」 마지막 줄(step 1이 넣은 표시 꼴)
- `plugins/claude-harness/templates/.claude/rules/code-smells.md`(냄새 id 목록)

## 의도

- 채우는 수용 조건: AC-7(공용 규칙 몫) — 공용 규칙의 스택판 · 냄새 예외 표시와 3줄 줄임

## 작업

- tdd: false — 이 레포에는 테스트가 없다(ADR-072, CLAUDE.md 「검증」). AC는 grep · 명령으로 검증 세션이 본다
- 대상은 `templates/.claude/rules/` 아래 파일만이다(공용 규칙). `stacks/`는 다음 step.
- `functional-programming.md`:
  - calc-no-side-effect · calc-read-or-write · calc-no-mutation 세 줄을 ARCHITECTURE 「공용 함수형 규칙 3줄」 표의 「남길 뜻」만 남기고 줄인다. id는 바꾸지 않는다. 글 머리에 냄새 이름을 쓰지 않는다. 냄새는 줄 끝 표시 하나로만 가리킨다(두 번 쓰지 않는다). 규칙 꼴(`rule-writing.md` 「쓰는 것」 첫 줄: 지킬 것 한 문장 + 이유 한 문장)은 지킨다. 옛 줄의 이유 문장(「안 그러면 …」 · 「직접 바꾸면 …」 · 「한 곳이라도 섞이면 …」)을 남긴다. 옛 글의 백틱(`Clock` 등)은 그대로 둔다. 줄 끝 표시: calc-no-side-effect는 `(냄새 \`side_effects_in_calculation\` · \`referential_opacity\`)`, calc-no-mutation은 `(냄새 \`mutable_data\`)`, calc-read-or-write는 `(냄새 예외 \`query_with_mutation\`)` 하나만 단다
  - 나머지 9줄은 글을 바꾸지 않고, 「스택판 표시」 · 「냄새 예외 표시」 표에서 이 파일 줄만 골라 줄 끝에 표시를 단다(이 파일 줄에는 장치 칸이 없다)
  - 머리말 「목표는 바깥일을 … 떼어 놓는 것이다」 줄 끝에 `(냄새 예외 \`data_class\` · \`feature_envy\` · \`referential_opacity\`)`
- `every-change.md` comment-hidden-only · `typescript.md` contract-validate-at-edge: 「스택판 표시」 표대로 단다. 장치 칸이 있으면 그 앞.
- 표시 안 id는 `code-smells.md`의 36개 id 중 하나만 쓴다(R-3). 줄이는 것은 세 줄뿐이다(R-4).
- 끝나면 `rule_index.py --template ... check`의 본문 크기를 보고에 적는다(4096을 넘어도 고치지 않는다. 알림 감수로 정했다).

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `grep -c '(냄새' plugins/claude-harness/templates/.claude/rules/functional-programming.md` ≥ 8
- `python3 plugins/claude-harness/scripts/rule_index.py --template --root . --rules plugins/claude-harness/templates/.claude/rules check` 오류 0
- `grep -o '냄새[^)]*' plugins/claude-harness/templates/.claude/rules/*.md` 안의 백틱 id가 모두 `code-smells.md` id 목록에 있다(검증 세션이 스크립트로 대조)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. `bash scripts/syntax-check.sh`는 문법 검사라 구현 세션도 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/plans/smell-2026-12-21/ARCHITECTURE.md`의 「불변 규칙」 · 「경계 · 의존 방향」.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/smell-code-smells/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 훅 · 머지 가드 · 버전 파일 · sdd 계획 글 · CI 설정 · kit 린트 설정은 고치지 않는다(R-5). 고쳐야 하면 멈추고 검증 세션에 알린다.
- 공개 레포다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 개인 기록 글을 쓰지 않는다.
