# Step 3: real-env-learn-html

## 읽어야 할 파일

- docs/exp-2026-12-06/PRD.md 「수용 조건」
- plugins/claude-harness/skills/explain/SKILL.md 「학습용」 절 · references/area-map.md · assets/learn-template.html (step 1 · 2 뒤)

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-4 · AC-5 · AC-6 — 고친 explain으로 학습용 HTML 하나를 실제로 만들어 브라우저로 연다(리뷰 앞 실제 환경 step, 하네스 레포 ADR-037)

## 작업

- kind: measure · 검증 세션이 돈다. 구현 세션에 넘기지 않는다. 레포 파일을 바꾸지 않는다
1. 고친 explain `SKILL.md` 학습용 절을 그대로 따라 이 레포의 실제 대상 하나로 학습용 HTML을 만든다. 대상: 개념 「구현 시작 관문(`gate.py`)」(대상이 개념 하나인 경우를 본다). 저장 경로는 `learn_path.py new <slug>`가 낸 경로다
2. 브라우저로 `file://` 경로를 열고 본다:
   - AC-1 첫 화면에 지도(영역 3~5행 · 질문 · 층 링크 · 체크 칸), 층 이름 목차 없음. 체크 칸이 눌린다
   - AC-2 층 끝 「지도로 돌아가기」를 누르면 지도로 간다
   - AC-4 장면 → 깨지는 첫 해법 → 되감기 · 고르는 표 → 장면 회수, 층 끝 단점이 다음 층 첫 질문
   - AC-5 오답을 골라 「왜 끌리는지」가 보인다. 면접 칸 반론 · 답 · 단점
   - AC-6 퀴즈 채점 · 결과 줄 · 단계 재생이 돈다. 콘솔 오류 0
3. 글자 수를 잰다: 만든 HTML의 글자 수와 고치기 전 실측 한 장(있으면)의 글자 수를 `wc -m`으로 견준다. 없으면 「비포 없음」
4. `summary`에 실행한 명령 · 경로 · AC별 결과 · 글자 수를 적는다. 실패를 찾으면 수정 step을 만든다

## Acceptance Criteria

- AC별 결과가 summary에 있다. 실패 0이면 completed, 실패가 있으면 수정 step을 더한다
- tdd: false 이유: 측정 step이다

## 검증 절차

1. 검증 세션이 위 작업을 돌린다.
2. 결과를 `phases/exp/index.json`의 step 3에 적는다.

## 금지사항

- 레포 파일 수정 금지(측정 step). 학습용 HTML은 저장 스크립트가 낸 레포 밖 경로에만 쓴다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 세컨드브레인에 쓰지 않는다.
