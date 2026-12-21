# Step 7: reviewer-structure

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/smell-2026-12-21/PRD.md: 「무엇을」 · 「수용 조건」의 AC-5 · AC-6
- docs/plans/smell-2026-12-21/ARCHITECTURE.md: 「불변 규칙」의 R-5 · 「코드 지도」의 `review-criteria.md` · `code-reviewer.md` · 「상세 설계」의 「review-criteria.md 「구조와 성능」」 · 「code-reviewer.md」
- docs/plans/smell-2026-12-21/ADR.md: ADR-087 리뷰어 구조 기준
- `plugins/claude-harness/skills/sdd/references/review-criteria.md` 34~42줄(「구조와 성능」) · 49줄(「테스트의 뜻」의 「구조와 성능」 가리킴)
- `plugins/claude-harness/agents/code-reviewer.md` 17줄 · 56줄 · 62~70줄(「2회차부터」 · 「바뀐 파일이 없을 때」) · 72~85줄(「검증 역할」) · 88~106줄(「출력 형식」)
- `plugins/claude-harness/skills/sdd/references/review.md` 137 · 143 · 161줄(읽기만. 고치지 않는다)
- `plugins/claude-harness/hooks/lib/review_status.py` 94줄(읽기만)

## 의도

- 채우는 수용 조건: AC-5 · AC-6 — 리뷰어가 구조를 냄새 목록으로 보고, 고치기는 한 번까지다

## 작업

- tdd: false — 이 레포에는 테스트가 없다(ADR-072, CLAUDE.md 「검증」). AC는 grep · 명령으로 검증 세션이 본다
- `review-criteria.md` 「구조와 성능」: 구조 쪽 네 줄(책임 분리 · 중복·결합·복잡도 · 추상화 수준 혼재 · 모듈 깊이)을 지우고 ARCHITECTURE 「review-criteria.md 「구조와 성능」」의 다섯 줄 뜻으로 바꾼다. 절 머리 문장 · 「표면 지적 + 안전한 방향 · 안전망 테스트 유무」 줄 · 성능 원칙 줄은 둔다.
- `code-reviewer.md`: ARCHITECTURE 「code-reviewer.md」의 다섯 항목대로 고친다. 결과 줄 `resolved` 정의 줄(104줄 근처)은 고치지 않는다. review.md는 고치지 않는다.
- 냄새 지적은 🟡까지(🔴 아님). 첫 리뷰 1회차만 번호 단 🟡, 2회차부터 · 검증 역할 · 바뀐 파일 없음은 번호 없는 🟢.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `grep -c '책임 분리\|추상화 수준 혼재\|모듈 깊이' plugins/claude-harness/skills/sdd/references/review-criteria.md` 가 0(AC-5)
- `grep -c 'code-smells.md' plugins/claude-harness/skills/sdd/references/review-criteria.md plugins/claude-harness/agents/code-reviewer.md` 둘 다 ≥ 1
- `grep -n '성능 원칙' plugins/claude-harness/skills/sdd/references/review-criteria.md` 가 그대로 있다
- 검증 세션이 code-reviewer 「2회차부터」 · 「검증 역할」 · 「바뀐 파일이 없을 때」 세 곳을 읽고 AC-6을 대조한다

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
