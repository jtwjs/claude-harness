# Step 5: stack-rule-marks

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/smell-2026-12-21/PRD.md: 「무엇을」 · 「수용 조건」의 AC-7
- docs/plans/smell-2026-12-21/ARCHITECTURE.md: 「불변 규칙」의 R-3 · 「코드 지도」의 스택 규칙 파일들 · 「상세 설계」의 「스택판 표시」 · 「냄새 예외 표시」
- docs/plans/smell-2026-12-21/ADR.md: ADR-086 스택판 잇기
- 「스택판 표시」 · 「냄새 예외 표시」 표에 나온 `plugins/claude-harness/templates/stacks/**/rules/*.md` 파일들(be/rules · be/kotlin-spring/rules · be/nestjs/rules · fe/rules · fe/nextjs/rules)
- `plugins/claude-harness/templates/.claude/rules/rule-writing.md` 「쓰는 것」 마지막 줄(표시 꼴)
- `plugins/claude-harness/templates/.claude/rules/code-smells.md`(냄새 id 목록)

## 의도

- 채우는 수용 조건: AC-7(스택 규칙 몫) — 스택판 · 냄새 예외 표시

## 작업

- tdd: false — 이 레포에는 테스트가 없다(ADR-072, CLAUDE.md 「검증」). AC는 grep · 명령으로 검증 세션이 본다
- 두 표에서 `stacks/` 파일에 있는 규칙 id마다 표시를 단다. 줄은 `**[id]**`로 찾는다. 장치 칸 `(장치: …)`이 있으면 그 바로 앞, 없으면 줄 끝.
- id 없이 글로 가리킨 줄: be/kotlin-spring `spring-domain.md`의 「도메인 모델은 `val`만 있는 `data class`」 · 「엔티티는 JPA 사정대로 가변」 목록 줄, fe `fsd.md`의 「위 레이어는 아래 레이어를 건너뛰어 써도 된다」 줄 — 줄 끝에 단다. be/nestjs의 `decide` 코드 블록에는 달지 않고 nest-domain-pure 줄에 단다.
- 한 줄에 여럿이면 `(냄새 \`a\` · \`b\`)`, 다른 냄새 예외도 있으면 `(냄새 \`a\` · 예외 \`b\`)`. 같은 냄새가 짝이자 예외면 예외만.
- 글자는 표시 말고 바꾸지 않는다. 「애매」 짝은 달지 않는다(표에 없다).

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `python3 plugins/claude-harness/scripts/rule_index.py --template --root . --rules <폴더> check` 가 be/rules · be/kotlin-spring/rules · be/nestjs/rules · fe/rules · fe/nextjs/rules 폴더마다 오류 0
- `git diff --numstat -- plugins/claude-harness/templates/stacks` 의 지운 줄 수 = 더한 줄 수(표시만 붙여 줄이 바뀐다)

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
