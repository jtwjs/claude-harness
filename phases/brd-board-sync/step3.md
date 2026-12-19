# Step 3: self-reload

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md
- docs/plans/brd-2026-12-20/PLAN.md: 「4. 새 코드로 다시 뜨기」 · 「스스로 정한 것」

## 의도

- `seat.py`가 새로 깔리면 상태판과 보는 칸이 손대지 않아도 새 코드로 돈다
- `tdd: false` 사유: ADR-072(이 레포에는 테스트가 없고 새 테스트를 쓰지 않는다)

## 작업

파일: `dotfiles/herdr/seat/seat.py` 하나

- 작은 클래스 하나(예: `SelfReload`)를 `cmd_board`와 `cmd_view`가 같이 쓴다. `check() -> "same" | "reload" | "broken"`
  - 처음 표식은 모듈을 읽을 때 `_file_sig(os.path.abspath(__file__))`로 잡는다
  - 표식이 바뀌고, 바뀐 표식이 두 번 이어 같을 때만 시험한다. 파일이 잠깐 없으면(바꿔 끼우는 중) 기다린다. 계속 없으면 `broken`이다
  - 시험: `[sys.executable, 파일, *sys.argv[1:], "--help"]`를 시간 제한 10초로 돌린다. 종료 0이고 출력에 `usage`가 있을 때만 `reload`다
  - 같은 표식은 한 번만 시험한다. `broken`은 파일이 또 바뀔 때까지 이어진다
- 다시 뜨기: 터미널을 되돌리는 `finally`가 다 끝난 뒤 `os.execv(sys.executable, [sys.executable, 파일, *sys.argv[1:]])`. 보는 칸은 raw 상태에서 exec 하면 새 프로세스가 그 상태를 원래 값으로 기억하므로 순서를 꼭 지킨다
- exec가 실패하면(`OSError`) 옛 코드로 계속 돌고 경고를 보인다
- 경고 글: 「새 코드 못 읽음 · 옛 코드로 도는 중」. 상태판은 머리줄 `warnings`에, 보는 칸은 맨 아래 줄에 보인다. 숫자 키 문구가 있으면 그 문구가 먼저다
- `once()`가 쓰는 `board.json` 꼴은 그대로 둔다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `--help`가 붙은 실행은 herdr를 부르지 않고 파일을 쓰지 않는다

## 검증 절차

1. 구현 세션은 문법 검사만 돌리고 커밋한다
2. 동작은 검증 세션이 step 5에서 시험 herdr 세션으로 본다. 결과는 검증 세션이 `index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 만들기 금지
- 실제 지휘 자리(seat 워크스페이스) · 실제 상태 폴더 · 지휘 설정 파일을 건드리지 않는다. herdr 명령을 부르지 않는다
- 사람 이름 · 홈 절대 경로 · 실제 할 일 노트 제목을 코드 · 커밋에 쓰지 않는다(공개 레포)
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서는 예외다
