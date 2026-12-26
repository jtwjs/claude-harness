# Step 5: real-run

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/plugin-check-fix-2026-12-26/PRD.md: 「무엇을」 · 「수용 조건」 전부
- docs/plans/plugin-check-fix-2026-12-26/ARCHITECTURE.md: 「테스트 전략」 · 「공통 관심사」

## 의도

- 채우는 수용 조건: AC-1 ~ AC-11을 실제 입력 꼴로 한 번 더 본다. 구현 세션에 넘기지 않고 검증 세션이 돈다
- `tdd: false` 이유: 플러그인에는 테스트를 새로 쓰지 않는다(하네스 레포 ADR-072). 확인은 장면 모음과 직접 돌린 출력으로 한다

## 작업

- 설치본과 같은 폴더 꼴로 복사한 플러그인의 훅에 가린 셸 입력을 흘린다. 임시 레포에서 AC-1 다섯 꼴과 AC-2 · AC-3의 커밋을 실제 git으로 이어서 하고, 훅의 판정과 실제로 커밋된 파일을 견준다
- 가린 샘플: `{"session_id":"s-0001","transcript_path":"/tmp/t.jsonl","cwd":"<임시 레포>","hook_event_name":"PreToolUse","tool_name":"Bash","tool_input":{"command":"git add src/a.ts && git commit -m x"}}`
- 부분 지우기: 예외 줄(옮기는 커밋 · 지운 파일 · 이름 바꾸기 · 선언)을 하나씩 뺀 사본에서 그 장면이 실패하는지 본다
- 시간: `commit` 글자가 없는 명령과 커밋 명령에서 고치기 전과 후의 훅 시간을 각 20번 잰다. 중앙값과 잰 날을 적는다
- 막 깐 프론트 임시 레포에서 점검을 돌려 경고 개수를 고치기 전과 견준다
- 모델을 부르는 유료 실측은 하지 않는다

## Acceptance Criteria

- 위 명령과 결과를 `summary`에 남긴다. 못 돌린 것은 「못 봄: 이유」로 적는다

## 검증 절차

1. 검증 세션이 위 명령을 실행한다. 구현 세션은 `python3 scripts/hook-scenes.py`와 판정 스크립트를 돌리지 않는다. `bash scripts/syntax-check.sh`는 돌려도 된다.
2. ARCHITECTURE의 「경계 · 의존 방향」과 「불변 규칙」에 대조한다.
3. 결과는 검증 세션이 `phases/plugin-check-fix/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 의존 방향 위반 · 요청 범위 밖 수정 · `scripts/hook-scenes.py`와 `dotfiles/tests/` 수정 금지. 장면이 틀렸다고 보면 고치지 않고 이유를 검증 세션에 보낸다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정 · 깔린 플러그인 폴더의 훅)를 고치지 않는다. 읽는 것은 스킬이 시키는 플러그인 문서만이다.
- 훅이 놓치는 꼴을 찾으면 코드 주석 · 커밋 · 문서에 내용을 쓰지 않는다. 개수만 쓰고 내용은 검증 세션에 메시지로 보낸다.
- 커밋에 사람 이름 · 개인 컴퓨터의 실제 경로를 넣지 않는다.
