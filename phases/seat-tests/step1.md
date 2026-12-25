# Step 1: seat-tests

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/dotfiles-tidy-2026-12-26/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1~AC-11 · AC-14 · AC-15
- docs/plans/dotfiles-tidy-2026-12-26/ARCHITECTURE.md: 「불변 규칙」의 R-1~R-6 · R-8 · 「상세 설계」의 「상태판 시험」 · 「테스트 전략」
- .claude/rules/dotfiles-testing.md: §0 · §1 · §3(`unittest`라 `describe` 대신 클래스와 메서드 이름으로 읽히게 쓴다)
- dotfiles/herdr/seat/seat.py: `Board.tick` · `prompt_result` · `input_state` · `BoardLoop._once` · `_not_ready` · `_wake_sync` · `_wake_cleanup` · `cmd_track` · `set_trust` · `backups_to_delete` · `write_trust` · `trash_note` · `_drop_index_line` · `_MemoryView.take`
- dotfiles/tests/test_sync_yes.py(이 폴더의 시험 꼴)

## 의도

- 채우는 수용 조건: AC-1~AC-11 · AC-14 · AC-15. 밖을 바꾸는 세 곳과 그 앞의 판정이 틀리면 시험이 실패하게 한다

## 작업

- 맡는 쪽: 검증 세션. 시험 파일이라 구현 세션에 넘기지 않는다
- 새로 만들 파일: `dotfiles/tests/test_seat.py`
- `tdd: false` 사유: 시험할 코드가 이미 있어 시험이 처음부터 통과한다. 시험이 정말 잡는지는 step 6이 망가뜨려 확인한다
- `SEAT_UNDER_TEST`가 있으면 그 파일을, 없으면 레포의 `seat.py`를 모듈로 부른다
- 가짜 herdr는 부른 인자를 적고, 거절은 `HerdrError`를 던진다. 응답 없음(`timeout`)은 시험하지 않는다(R-8)
- 상태판 한 바퀴를 부르는 도우미는 하나다(R-4). 받은 `agent prompt` 인자와 `wake.jsonl`만 단언한다
- 「안 한다」를 보는 시험마다, 같은 준비에서 조건만 바꾸면 하는 짝을 둔다
- 기다림이 드는 곳은 시각을 인자로 주거나 모듈의 시계를 바꿔 끼운다. 실제로 자지 않는다

## Acceptance Criteria

- `verify.typecheck`와 `verify.build`는 이 레포에 없다
- `verify.test`(`bash scripts/syntax-check.sh`) 통과. 검증 세션이 판정한다
- `python3 -m unittest discover -s dotfiles/tests -p 'test_seat.py'` 종료 0, 10초 안
- 돌린 뒤 실제 홈의 상태판 폴더 · 신뢰 설정 · 메모리 폴더의 고친 시각이 시험 때문에 바뀌지 않았다. `HOME`을 빈 임시 폴더로 주고 돌려도 통과한다

## 검증 절차

1. 검증 세션이 위 명령을 실행한다. 구현 세션은 테스트와 판정 스크립트를 돌리지 않는다. 문법 검사는 돌려도 된다.
2. ARCHITECTURE의 경계 규칙과 `.claude/rules/`에 대 본다.
3. 결과는 검증 세션이 `phases/seat-tests/index.json`에 적는다: 성공 `completed` + `summary` · 상한을 넘으면 `error` + `error_message` · 막히면 `blocked` + `blocked_reason`.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 세션) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- `dotfiles/herdr/seat/seat.py`를 고치지 않는다. `dotfiles/sync.sh`를 실제 홈에 돌리지 않는다. 고쳐야만 되면 멈추고 알린다.
- 사람 이름 · 홈 절대 경로 · 실제 노트나 설정의 글을 레포에 쓰지 않는다.
- 이 step만의 멈춤 조건: 시험이 `seat.py`의 고장을 찾으면 고치지 않고 지휘에 알린다. 10초를 넘으면 step 3으로 가기 전에 지휘에 알린다.
