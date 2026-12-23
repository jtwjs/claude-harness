# Step 2: rewrite-readme

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/rdm-readme-2026-12-23/PRD.md: 「무엇을」 · 「결정」 · 「수용 조건」의 AC-1 · AC-2 · AC-3 · AC-4 · AC-7
- docs/plans/rdm-readme-2026-12-23/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-3 · R-5 · R-6 · 「코드 지도」의 `README.md` · 「상세 설계」의 「README의 차례」와 「「더 보기」 표의 줄」
- docs/plans/rdm-readme-2026-12-23/DESIGN-DOC.md: 「10. 상세 설계」의 「첫 화면 초안 A」 · 「새 맥에서 세우는 법 초안」(사용자가 고른 글자)
- README.md(지금 글)
- docs/after-install.md(step 1이 쓴 글. 「더 보기」가 가리킨다)

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-3 · AC-4 · AC-7 — README 본문이 이 다섯을 정한다
- tdd: false — 이 레포에는 테스트가 없다(ADR-072). 글만 바뀐다

## 작업

- `README.md`를 ARCHITECTURE 「README의 차례」 일곱 묶음대로 다시 쓴다
- 첫 화면은 설계서 「첫 화면 초안 A」의 글자를 쓴다. 배지 둘과 설치 명령 둘은 지금 README의 것을 그대로 쓴다
- `## 폴더 셋의 관계` 제목 글자를 바꾸지 않는다(R-2). 그 절의 흐름 · 표 · 경계 · 내력은 그대로 두고 설계서 「새 맥에서 세우는 법 초안」의 한 문단을 더한다
- 단계 흐름도 · 「왜 만들었나」 표 · 「무엇이 들었나」의 표 셋 · 「설치하면 생기는 것」 · 「원칙」 · 「업데이트 · 끄기」 · 「관리자용」은 README에서 뺀다
- 개수와 버전 숫자를 쓰지 않는다(R-3). 효과를 단정하지 않는다(R-6)
- 80줄 이하로 쓴다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0(`verify.test`. typecheck · build는 비어 있다)
- `grep -c '^## 폴더 셋의 관계$' README.md` 가 1
- `grep -nE '[0-9]+개|[0-9]+\.[0-9]+\.[0-9]+' README.md` 가 0줄
- `wc -l < README.md` 가 80 이하
- `git diff --name-only origin/main...HEAD` 에 `plugins/` · `dotfiles/` · `kits/` · `scripts/` · `CLAUDE.md` 가 없다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. 타입 검사 · 린트 · 빌드는 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/plans/rdm-readme-2026-12-23/ARCHITECTURE.md`의 「불변 규칙」.
3. 결과는 검증 세션이 `phases/rdm-readme/index.json`의 해당 step에 적는다: 성공 → `status:"completed"` + `summary` / 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message` / 판단 불가 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
