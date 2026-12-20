# Step 1: shell-wait

## 의도

- 새 칸의 셸이 늦게 준비돼도 `seat.py track`이 세션을 띄운다. 지금은 `agent_pane_busy`로 바로 실패한다(맥이 바쁠 때 셸 준비 6.2초)

## 읽을 것

- `dotfiles/herdr/seat/seat.py`의 `cmd_track` · `Herdr` · `HerdrError`

## 작업

- `cmd_track`의 `agent start`만 `agent_pane_busy`일 때 0.5초 쉬고 다시 부른다. 첫 시도부터 최대 60초다
- 60초가 지나면 지금의 실패 길 그대로다: 이 명령이 만든 탭이나 칸을 닫고 종료 1
- 다른 오류 코드는 지금처럼 바로 처리한다. `agent_not_ready`도 그대로다
- 기다리기 시작할 때 stderr에 한 줄을 낸다. 되풀이해서 내지 않는다
- `cmd_up` 등 다른 명령은 고치지 않는다

## 하지 않을 것

- 새 테스트 파일(ADR-072). `tdd: false`

## Acceptance Criteria

가짜 `herdr`를 임시 폴더에 두고 PATH 앞에 넣어 돌린다. 실제 herdr와 실제 지휘 자리를 쓰지 않는다. `SEAT_STATE_DIR` · `SEAT_CLAUDE_JSON` · `SEAT_CONDUCTOR_CONF`도 임시 자리로 둔다.

- 세 번 바쁘다가 되는 경우: 종료 0, `agent start`가 네 번, 칸은 하나만 생김, 세션 id가 네 번 모두 같음
- 계속 바쁜 경우: 60초 남짓에 종료 1, 만든 칸을 닫음
- 다른 오류: 기다리지 않고 종료 1
- `agent_not_ready`: 지금처럼 종료 3
- `bash scripts/syntax-check.sh` 실패 0
