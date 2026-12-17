# Step 4: real-env-event-loop-html

## 읽어야 할 파일

- docs/efg-2026-12-17/{PRD,ARCHITECTURE}.md · step 1 · 2가 고친 `plugins/claude-harness/skills/explain/` 파일

## 의도

- 채우는 수용 조건: AC-5(와 AC-6의 실제 HTML 확인) — 고친 글만 읽은 에이전트가 정석 배치와 루프 한 바퀴를 그리는지 화면으로 본다

## 작업

- 검증 세션이 맡는다. 바꿀 레포 파일이 없다
- 새 맥락 에이전트 하나에 이 worktree의 고친 `SKILL.md`를 읽고 「자바스크립트 이벤트 루프」 학습용 HTML 한 장을 만들게 한다. 정석 배치 · 상자 이름 · 순서 줄을 프롬프트로 알려 주지 않는다. 알려 주면 글이 일하는지 볼 수 없다
- 저장 경로는 이 worktree의 `learn_path.py new <slug>`가 낸 경로에만 쓴다
- 검증 세션이 `learn_check.py` · `learn_shot.py`를 다시 돌리고 그림을 읽는다. Aside로 HTML을 넓은 창에서 열어 큰 그림 실물 장을 마지막 단계까지 넘겨 찍는다
- summary에 남길 것: 명령과 종료 코드 · 큰 그림 상자 이름 · 마지막 코드 줄 뒤 단계 수(비포 0) · 큐를 비우는 단계와 다시 도는 단계의 글 · 스크린샷 파일 이름 · 본 것

## Acceptance Criteria

- `learn_check.py` 종료 0 · `learn_shot.py` 종료 0(3이면 Aside 화면으로 대신)
- 큰 그림에 Call Stack · Web API · Task Queue · Microtask Queue 상자가 있고, 큐를 비우는 단계와 다시 도는 단계가 화면에 보인다
- tdd: false — 이유: 측정 전용 실제 환경 step이다

## 검증 절차

1. 검증 세션이 위 명령을 돌리고 화면을 본다.
2. 결과를 `phases/efg-2026-12-17/index.json` step 4 `summary`에 적는다. HTML과 스크린샷은 레포에 넣지 않는다.

## 금지사항

- 저장 폴더의 기존 파일을 고치거나 지우지 않는다. 레포 파일을 고치지 않는다.
- Chrome 확장 · 헤드리스 Chrome을 쓰지 않는다.
- 정석 배치가 안 나오면 프롬프트로 채우지 않는다. 글을 고치는 step을 만든다.
