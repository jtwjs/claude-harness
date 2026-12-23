# Step 1: write-after-install-doc

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/rdm-readme-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-5
- docs/plans/rdm-readme-2026-12-23/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-4 · R-5 · 「코드 지도」의 `docs/after-install.md` · 「상세 설계」의 「`docs/after-install.md`의 차례」
- README.md: 「설치하면 생기는 것」 · 「업데이트 · 끄기」 절과 첫 화면의 「필요한 것」 문단(옮길 원문)
- plugins/claude-harness/hooks/hooks.json 과 훅 파일의 머리 주석(훅 이름 · 도는 조건 · python3이 없을 때를 견줄 실물)
- docs/design-notes.md(같은 폴더 글의 말투)

## 의도

- 채우는 수용 조건: AC-5 — 옮긴 글의 링크가 열려야 README가 이 글을 가리킬 수 있다
- tdd: false — 이 레포에는 테스트가 없다(ADR-072). 글만 바뀐다

## 작업

- `docs/after-install.md`를 새로 쓴다. 차례는 ARCHITECTURE 「상세 설계」의 여섯 묶음이다
- README의 표와 문장은 뜻을 바꾸지 않고 옮긴다. 링크는 `docs/` 기준 상대 경로로 고친다(`../plugins/...`)
- 훅 이름은 `hooks.json`과 훅 폴더에 지금 있는 것만 적는다. 개수는 적지 않는다
- python3이 없을 때의 문장은 훅 파일에서 확인한 것만 적는다. 확인 못 한 문장은 옮기지 않고 step `summary`에 「못 옮김: <문장>」으로 남긴다
- 사람 이름 · 개인 컴퓨터의 경로를 쓰지 않는다(R-5)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0(`.claude/harness.json`의 `verify.test`. typecheck · build는 비어 있다)
- `test -f docs/after-install.md`
- `grep -cE '[0-9]+개' docs/after-install.md` 가 0

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. 타입 검사 · 린트 · 빌드는 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/plans/rdm-readme-2026-12-23/ARCHITECTURE.md`의 「불변 규칙」.
3. 결과는 검증 세션이 `phases/rdm-readme/index.json`의 해당 step에 적는다: 성공 → `status:"completed"` + `summary` / 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message` / 판단 불가 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
