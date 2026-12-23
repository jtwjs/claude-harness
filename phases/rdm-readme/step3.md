# Step 3: check-links-and-counts

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/rdm-readme-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-4 · AC-5 · AC-6 · AC-7 · AC-9
- docs/plans/rdm-readme-2026-12-23/ARCHITECTURE.md: 「테스트 전략」
- README.md · docs/after-install.md

## 의도

- 채우는 수용 조건: AC-4 · AC-5 · AC-6 · AC-7 · AC-9 — 실제 파일에 명령을 돌려 출력으로 본다
- tdd: false, kind: measure — 바꿀 파일이 없는 실제 환경 step이다. 깨진 것을 찾으면 수정 step을 만든다

## 작업

- 임시 폴더에 링크 검사 스크립트를 쓴다(레포에 넣지 않는다). `README.md`와 `docs/after-install.md`의 마크다운 링크마다: 상대 경로면 파일이나 폴더가 있는지, `#앵커`가 있으면 가리키는 글에 그 제목이 있는지 본다. 본 링크 수 · 없는 파일 수 · 없는 앵커 수를 낸다. 바깥 주소(http)는 세기만 하고 열지 않는다
- 레포 전체에서 `README.md#`를 가리키는 줄을 찾아, 루트 README를 가리키는 앵커마다 그 제목이 있는지 본다. 찾은 줄 수를 같이 낸다(`kits/` 안의 kit README끼리 가리키는 줄은 루트가 아니라 뺀다고 적는다)
- AC-4 · AC-7 · AC-9의 명령을 돌린다
- 실행한 명령과 출력 끝을 `summary`에 남긴다. PR 본문에 그대로 옮긴다
- 화면으로 볼 동작은 없다(글만 바뀐다). README가 GitHub에서 그려진 모습은 PR의 「사람이 볼 것」으로 사용자가 본다

## Acceptance Criteria

- 링크 검사 출력: 없는 파일 0 · 없는 앵커 0 · 본 링크 수 1 이상
- 루트 README 앵커 검사 출력: 없는 앵커 0 · 찾은 줄 수 2 이상
- `bash scripts/syntax-check.sh` 종료 0

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. 타입 검사 · 린트 · 빌드는 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/plans/rdm-readme-2026-12-23/ARCHITECTURE.md`의 「불변 규칙」.
3. 결과는 검증 세션이 `phases/rdm-readme/index.json`의 해당 step에 적는다: 성공 → `status:"completed"` + `summary` / 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message` / 판단 불가 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
