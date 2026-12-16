# Step 3: real-env-hook

## 읽어야 할 파일

- docs/idc-2026-12-16/{PRD,ARCHITECTURE,ADR}.md
- `plugins/claude-harness/hooks/identifier-check.sh` · `plugins/claude-harness/hooks/lib/identifier_check.py`

## 의도

- 채우는 수용 조건: AC-1 · AC-4 · AC-7을 실제 훅 경로 · 실제 git으로 한 번 더 본다. 비기능 수치(우리 칸)를 잰다

## 작업

검증 세션이 돈다(구현 세션에 넘기지 않는다). 바꿀 파일 없음.

1. 스크래치 폴더에 임시 git 레포와 bare 원격을 만든다. 지어낸 낱말 하나로 가짜 목록 파일을 만들고 `CLAUDE_PRIVATE_WORDS`로 가리킨다. 실제 목록 파일 · 실제 HOME 기록은 쓰지 않는다
2. 이 worktree의 훅 파일(설치본과 같은 상대 경로)에 가린 샘플 꼴 입력을 흘린다: 걸리는 push · 걸리지 않는 push · 걸리는 `gh pr create` heredoc 본문 · 목록 파일 없음. 종료 코드와 stderr를 `summary`에 남긴다
3. 걸리지 않는 push 입력 뒤, 그 레포에서 실제 `git push`가 bare 원격으로 나가는지 본다(훅이 명령을 바꾸지 않는다)
4. 시간: 목록 파일 없음 · 나가지 않는 명령(`ls`) · 커밋 30개 push를 각각 `time`으로 5번 재고 중앙값을 적는다. 기준은 우리 칸 비기능 수치(50ms · 200ms · 2초)
5. 실제 목록 파일로 걸리는지는 사람이 본다(PRD AC-1 👤). 이 step은 미확인으로 적는다

## Acceptance Criteria

- `summary`에 실행한 명령(백틱)과 종료 코드 · 시간 중앙값
- 기준을 넘는 수치나 기대와 다른 종료 코드가 나오면 수정 step을 만든다

## 검증 절차

1. 검증 세션이 위 작업을 돌리고 `phases/idc/index.json` step 3에 `summary`를 적는다.

## 금지사항

- 실제 `~/.claude/private-words.txt`를 읽거나 만들지 않는다.
- 실제 원격(GitHub)으로 push하지 않는다. bare 원격만 쓴다.
- 실제 사람 이름 · 회사 이름 · 홈 경로를 `summary`에 쓰지 않는다.
