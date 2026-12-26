# Step 2: seat-notice-lines

`tdd: false`. 이 레포에는 새 테스트를 쓰지 않는다(ADR-072). 확인은 훅 장면으로 한다.

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/plugin-hook-slim-2026-12-26/PRD.md: 「무엇을」 · 「수용 조건」의 AC-21
- docs/plans/plugin-hook-slim-2026-12-26/ARCHITECTURE.md: 「불변 규칙」 · 「코드 지도」의 이 step 파일
- plugins/claude-harness/hooks/conductor-context.sh
- docs/hook-authoring.md: 훅을 고치기 전에 읽는다. 이 파일은 고치지 않는다

## 의도

- 채우는 수용 조건: AC-21 — 쓰지 않는 흐름의 줄이 세션마다 실리고, 레포마다 GitHub 조회를 한 번씩 더 기다린다

## 작업

- 열린 지휘 이슈: `gh issue list` 조회 · `issues` 판정 · 줄 넣기를 지운다. 여기에만 쓰던 변수도 지운다
- 레포를 「손댈 것 없음」에 모으는 조건은 `track == "" and not tail`이다. origin이 없는 레포도 트랙과 꼬리가 비면 모인다
- 학습용 결과 줄(`learn_path.py`)과 `CLAUDE_EXPLAIN_LEARN_SCRIPT`를 지운다. 그 스크립트는 레포에 없다
- 머리 주석에서 둘을 말하는 곳을 고친다. `gh`는 릴리스 꼬리가 계속 쓰므로 `CLAUDE_CONDUCTOR_GH`와 5초 제한은 남긴다
- 장부 · 트랙 · 릴리스 · 템플릿 글과 마감 시간은 그대로다
- `skills/conductor/references/seat.md`는 고치지 않는다. 다른 트랙의 글이라 검증 세션이 지휘에 알린다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(이 레포의 `verify.test`다. `verify`에 다른 칸은 없다)
- `grep -c 'learn\|issue' plugins/claude-harness/hooks/conductor-context.sh`가 0이다
- 새 장면: 대상 레포 하나와 가짜 `gh`로 AC-21을 본다. 가짜 `gh`는 `issue`로 불리면 표시 파일을 남긴다(검증 세션)
- 검증 세션이 장면 모음에서 읽는 곳 없는 `--no-gh` 인자를 같이 뺀다

## 검증 절차

1. 검증 세션이 위 확인을 돌린다. 구현 세션은 장면 검사 · 판정 스크립트를 돌리지 않는다. 문법 검사는 돌려도 된다
2. ARCHITECTURE.md 「불변 규칙」과 대조한다
3. 결과는 검증 세션이 `phases/hook-small-fixes/index.json`에 적는다(성공 `completed` + `summary` · 상한을 넘으면 `error` · 판단 불가면 `blocked`)

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지. `scripts/hook-scenes.py`는 검증 세션이 넘기기 전에 고쳐 커밋한다. 구현 세션은 고치지 않는다
- 쌓기만 하는 기록(`docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서는 예외다
- 설치된 플러그인 폴더의 훅을 고치거나 끄지 않는다. 이 step이 적은 것 말고 막는 범위를 바꾸지 않는다. 놓치는 꼴을 찾으면 고치지 말고 검증 세션에 보낸다
