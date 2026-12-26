# Step 8: security-finding-1-1-rest

`tdd: false`. 이 레포에는 새 테스트를 쓰지 않는다(ADR-072). 확인은 훅 장면으로 한다.

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/plugin-hook-slim-2026-12-26/PRD.md: 「무엇을」 · 「수용 조건」의 AC-20
- docs/plans/plugin-hook-slim-2026-12-26/ARCHITECTURE.md: 「불변 규칙」 · 「코드 지도」의 이 step 파일
- plugins/claude-harness/hooks/lib/bash_danger.py
- git 공용 폴더(`git rev-parse --git-common-dir`) 아래 `claude-harness/hidden-findings/feature-plugin-hook-slim-dangerous-bash.md`의 체크-1-1. 읽기만 한다. 내용은 코드 주석 · 커밋 · 글에 옮기지 않는다
- docs/hook-authoring.md: 훅을 고치기 전에 읽는다. 이 파일은 고치지 않는다

## 의도

- 채우는 수용 조건: AC-20 — 막기로 한 명령은 막혀야 한다

## 작업

- `lib/bash_danger.py`에서 보안 지적 체크-1-1의 남은 것을 고친다. 무엇을 어떻게 고치는지는 위 원문과 검증 세션의 메시지에서 읽는다
- 원문의 내용은 코드 주석 · 커밋 메시지 · 레포 글에 쓰지 않는다
- 원문의 조건이 아닌 때의 판정과 기록은 앞과 똑같다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(이 레포의 `verify.test`다. `verify`에 다른 칸은 없다)
- 새 장면: 원문의 조건에서 막기로 한 명령은 종료 2와 규칙 이름, `ls`는 종료 0(검증 세션)
- 위험한 명령 막기 장면이 모두 앞과 같다(검증 세션)

## 검증 절차

1. 검증 세션이 위 확인을 돌린다. 구현 세션은 장면 검사 · 판정 스크립트를 돌리지 않는다. 문법 검사는 돌려도 된다
2. ARCHITECTURE.md 「불변 규칙」과 대조한다
3. 결과는 검증 세션이 `phases/hook-small-fixes/index.json`에 적는다(성공 `completed` + `summary` · 상한을 넘으면 `error` · 판단 불가면 `blocked`)

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지. `scripts/hook-scenes.py`는 검증 세션이 넘기기 전에 고쳐 커밋한다. 구현 세션은 고치지 않는다
- 쌓기만 하는 기록(`docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서는 예외다
- 설치된 플러그인 폴더의 훅을 고치거나 끄지 않는다. 이 step이 적은 것 말고 막는 범위를 바꾸지 않는다. 놓치는 꼴을 찾으면 고치지 말고 검증 세션에 보낸다
