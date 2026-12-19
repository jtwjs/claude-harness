# Step 1: find-conductor

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md
- docs/plans/brd-2026-12-20/PLAN.md: 「시험 herdr 세션에서 확인한 사실」 · 「1. 지휘 찾기」 · 「2. 지휘 세션 id와 출력 수」 · 「5. 입력창 판정」

## 의도

- 지휘 칸의 이름이 비어도 지휘를 찾고, 깨움이 실제로 들어가게 한다
- `tdd: false` 사유: ADR-072(이 레포에는 테스트가 없고 새 테스트를 쓰지 않는다)

## 작업

파일: `dotfiles/herdr/seat/seat.py` 하나

- `find_conductor(agents, name, seat_ws, seat_dir, track_names) -> (칸 | None, 후보 수)`: 입출력 없는 코어 구역에 둔다. `seat_ws`는 label이 `seat`인 워크스페이스 id 집합, `seat_dir`는 실제 경로 또는 None이다. 폴더 비교는 `os.path.realpath`로 맞춘 글자로 하고, 하위 폴더는 경로 구분자까지 본다(`/a/seat2`는 `/a/seat`의 하위가 아니다)
- `_once`: 찾은 칸만 `dict(ag, name=self.conductor)`로 바꾼 목록을 `Board.tick`에 넘긴다. `Board`는 고치지 않는다. 후보가 둘 이상이면 `warnings`에 「지휘 후보 N · 이름 없음」
- 한 바퀴에 `workspace list`를 두 번 부르지 않는다. 지금 뒤에서 부르는 `_ws_labels()`를 앞으로 옮겨 같이 쓴다
- `agent read` · `agent prompt`(시간 초과 · 정리 둘 다)의 대상은 이름이 아니라 찾은 칸의 `pane_id`다
- 지금 세션 id는 `agent_session.value`(문자열일 때만). 장부의 지휘 시작 줄에 없으면 `_ledger_start(self.conductor, None, "conductor", id, 칸의 cwd, pane_id)`로 한 번 더한다
- 오늘 출력 수: 이름이 `self.conductor`인 지휘 시작 줄의 세션 전부에서 오늘 응답을 더한다. 응답 id가 같으면 가장 큰 값 하나만 센다(`_Tally` 규칙 그대로). 읽은 기록이 하나도 없으면 지금처럼 `?`다
- 헛깨움 판정(`wake_verdicts`)에는 그 세션들의 사건을 합쳐 넘긴다
- `input_state`: 계획 「5」 그대로. 창 폭은 글자 수가 아니라 화면 칸 수(`display_width`와 같은 규칙)로 센다. 글자가 하나라도 창 안에 흐리지 않게 있으면 `draft`다. 🔴 애매하면 `unknown`이다. 쓰다 둔 글을 `empty`로 읽으면 그 글이 전송된다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- 이름이 같은 칸이 있으면 지금과 똑같이 돈다

## 검증 절차

1. 구현 세션은 문법 검사만 돌리고 커밋한다
2. 동작은 검증 세션이 step 5에서 시험 herdr 세션으로 본다. 결과는 검증 세션이 `index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 만들기 금지
- 실제 지휘 자리(seat 워크스페이스) · 실제 상태 폴더 · 지휘 설정 파일을 건드리지 않는다. herdr 명령을 부르지 않는다
- 사람 이름 · 홈 절대 경로 · 실제 할 일 노트 제목을 코드 · 커밋에 쓰지 않는다(공개 레포)
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서는 예외다
