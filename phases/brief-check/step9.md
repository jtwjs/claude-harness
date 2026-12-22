# Step 9: review-fix-readers

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/skills/sdd/scripts/baseline_check.py (통째로)
- plugins/claude-harness/scripts/brief_check.py (통째로)
- plugins/claude-harness/skills/sdd/scripts/docs_copy.py: 「추정 모음」에서 줄을 뽑는 함수(`guess_items`)와 그것을 부르는 곳
- docs/plans/pmt-handoff-2026-12-23/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-11 · 「상세 설계」의 「기준선 검사」

## 의도

- 채우는 수용 조건: AC-9 · AC-32 · AC-33 · AC-40 — 새 맥락 코드 리뷰 첫 회의 🟡 셋과 🟢 둘을 고친다. 셋 다 글을 읽는 함수가 흔한 다른 꼴을 「없음」으로 읽어, 막아야 할 것이 조용히 지나가는 문제다

## 작업

- 열린 줄 세기(`baseline_check.py`): 「사용자만 아는 뜻」 묶음의 끝을 첫 목록의 끝이 아니라 다음 묶음 이름이나 칸의 끝으로 잡는다. `docs_copy.py`의 묶음 읽는 함수를 같이 써서 같은 칸을 읽는 법을 하나로 둔다(어느 파일에 두든 한 곳). 열린 줄은 번호 목록(`1. [ ]`)과 들여 쓴 줄도 센다. 묶음 이름이 목록 줄(`- 사용자만 아는 뜻`)이나 제목 줄이어도 알아본다
- 「추정 모음」 칸은 있는데 「사용자만 아는 뜻」 묶음을 못 찾으면 통과가 아니라 실패다: 「「추정 모음」에서 「사용자만 아는 뜻」 묶음을 못 찾았다」 · 종료 1. 못 찾은 것과 열린 줄이 없는 것을 같은 0으로 내지 않는다
- 묶음 읽기(`docs_copy.py`): 세 묶음 이름이 아닌 제목 줄(`###` 등)이 나오면 그 아래 줄은 앞 묶음에 넣지 않는다
- 기준 줄 읽기: 「의도」 값에서 기준 줄을 찾는 함수를 `brief_check.py`에 하나만 두고 `baseline_check.py`가 가져다 쓴다. 칸의 처음이나 문장 끝(마침표 · `<br>` · 백틱) 바로 뒤의 `기준:`만 기준 줄로 본다. 「판단 기준:」 · 「수용 기준:」처럼 앞에 글자가 붙은 것은 아니다. 여럿이면 맨 끝 것을 쓴다. 견줄 때 값 끝의 `<br>`과 공백은 뗀다
- 이유 없는 「기준: 없음」은 지시문 검사가 막는다(「해당 없음」과 같은 규칙). 「기준: 없음: <이유>」만 통과다
- 주석 가리기(두 파일): 코드 울타리를 먼저 가리고, 줄 맨 앞(공백 3칸까지)에서 시작하는 `<!--`만 주석으로 본다. 백틱 안의 `<!--`는 주석이 아니다. 두 파일이 같은 함수를 쓴다
- 동의 표시(`baseline_check.py`): 「사용자가 동의」 바로 뒤가 쉼표 · 닫는 괄호 · 공백 뒤 쉼표일 때만 표시로 본다. 「사용자가 동의하지 않음」 · 「사용자가 동의하기 전」은 표시가 아니다
- 틀의 칸 이름을 코드에 적지 않는다는 것(R-1)은 그대로다. 종료 코드와 지금 통과하는 출력 글자는 바꾸지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0. 이 레포는 테스트가 없다(`tdd: false`, 사유: 하네스 레포 ADR-072)
- `python3 plugins/claude-harness/skills/sdd/scripts/gate.py docs/plans/pmt-handoff-2026-12-23` 종료 0 · `python3 plugins/claude-harness/scripts/brief_check.py --count` 가 14
- `python3 plugins/claude-harness/skills/sdd/scripts/docs_copy.py docs/plans/pmt-handoff-2026-12-23` 뒤 `git status --short`가 비어 있다(이 작업의 PRD가 안 바뀐다)
- 검증 세션이 리뷰어의 재현 장면을 다시 돌린다: 묶음 뒤 설명 문단 · 둘로 나뉜 목록 · 번호 목록 · 묶음 이름이 목록 줄이나 제목인 경우는 종료 1, 묶음을 못 찾은 경우도 종료 1, 백틱 안 `<!--` 뒤의 열린 줄도 종료 1. 「판단 기준:」만 있는 지시문은 지시문 검사 종료 1, 「수용 기준: … 기준: 가나다를 한다」는 기준선 검사 종료 0

## 검증 절차

1. 검증 세션이 위 명령과 재현 장면을 임시 폴더에서 돌린다. 구현 세션은 문법 검사와 위 명령 셋을 돌린다
2. 결과는 검증 세션이 `phases/brief-check/index.json`의 이 step에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 새 테스트 파일 만들기 금지
- `~/.claude` 아래를 읽지 않는다. `.claude/rules/` · `CLAUDE.md` · 규칙 틀은 고치지 않는다
- 이 레포는 공개다. 사람 이름 · 홈 경로 · 지시문의 글을 코드 · 글 · 커밋에 쓰지 않는다
- 이 step만의 멈춤 조건: 묶음 읽는 법을 하나로 합치면 이 작업의 PRD 「가정」 칸이 바뀌는 경우, 고치지 말고 바뀌는 줄을 알린다
