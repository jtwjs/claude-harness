# ARCHITECTURE: 상태판이 밖을 바꾸는 곳의 시험
<!-- 설계서 지문: 맨 앞 글=84b21156 · 기준선=e959eafd · 추정 모음=4e5ec12a · 스펙 카드=c667082e · 전체 구조=3b38630d · 가설=8cfc1699 · 간단히=e06dec5f · 한 줄 요약=25090591 · 문제=41fad2f9 · 맥락=4df04a80 · 고른 안과 버린 안=0cefe203 · 트레이드오프=69fdd1a9 · 우리 칸=65697825 · 자세히=6025240d · 목표와 비목표=1a88eb86 · 대안 비교=eeadca39 · 상황별 동작=5851b989 · 테스트 계획=15f91a04 · 열린 질문과 누가 정하나=53d6f049 · 아주 자세히=d9d5794a · 상세 설계=265a7565 · 공통 관심사=16e005b3 · 배포와 롤백=e9bef417 -->

## 개요

상태판 코드는 바꾸지 않는다. 시험 파일 하나를 더하고, 머지 전 검사가 그것을 조건에 따라 부른다. 상태줄의 권고 칸은 받는 목록과 설정에서 뺀다. (← 6. 목표와 비목표)

## 계층 배치

```mermaid
flowchart TB
  L["scripts/local-verify.sh(바뀜)"] --> T["dotfiles/tests/test_seat.py(새로)"]
  T --> S["seat.py 판정 함수(그대로)"]
  T --> W["seat.py 쓰는 곳(그대로)"]
  W --> F[가짜 herdr · 임시 폴더 · 가짜 휴지통]
  Y["dotfiles/sync.sh(바뀜)"] --> C["ccstatusline/settings.json(바뀜)"]
```

- 시험: `seat.py`를 모듈로 불러와 부른다. 밖은 모두 가짜다 (← 10. 상세 설계)
- 머지 전 검사: 시험을 부를지만 정한다. 시험의 내용은 모른다 (← 4. 고른 안과 버린 안)
- 받기: 목록에 있는 상태줄 스크립트만 옮긴다 (← 맥락)

## 데이터 흐름

```mermaid
flowchart LR
  A[가짜 agent list · 화면 글] --> B["BoardLoop._once"]
  B --> C["Board.tick"] --> D{input_state}
  D -- empty --> E[agent prompt 한 번]
  D -- draft · unknown --> G[미룬 기록]
  E --> R[wake.jsonl]
  G --> R
```

요청 하나 따라가기: 트랙 칸이 오래 쉰다 → `Board.tick`이 깨움 글을 만든다 → `_once`가 지휘 칸 화면을 읽어 `input_state`로 가른다 → 비었으면 `agent prompt`를 한 번 부르고 기록을 남긴다. 시험은 가짜 herdr가 받은 인자와 `wake.jsonl`만 본다. (← 8. 상황별 동작)

## 경계와 의존 방향

- 시험 → 상태판. 상태판은 시험을 모른다. 켜진 상태판이 다시 뜰 때도 시험을 부르지 않는다 (← 4. 고른 안과 버린 안)
- 개발 쪽 → 플러그인. `scripts/local-verify.sh`는 플러그인의 `scripts/base-branch.sh`를 부른다. 반대는 없다 (← 검증 세션)

## 상태 관리

시험마다 임시 폴더를 만들고 끝나면 지운다. 시험끼리 상태를 나누지 않는다. (← 10. 상세 설계)

## 불변 규칙

- R-1: 시험은 진짜 herdr · 실제 홈 · 실제 휴지통 · 실제 알림을 부르지 않는다 (← 우리 칸)
- R-2: `seat.py`를 고치지 않는다. 시험이 고장을 찾으면 멈추고 지휘에 알린다 (← 6. 목표와 비목표)
- R-3: 시험은 화면의 줄 글자나 탭 차례에 기대지 않는다. 넣은 글 · 바뀐 파일 · 남은 기록만 본다 (← 6. 목표와 비목표)
- R-4: 상태판 한 바퀴를 부르는 자리는 시험 파일 안 한 곳이다 (← 우리 칸)
- R-5: 상태판이 바뀌었는지 모르면 시험을 돌린다 (← 8. 상황별 동작)
- R-6: 시험에 실제 노트 · 설정 · 폴더 이름을 옮기지 않는다 (← 11. 공통 관심사)
- R-7: 이미 깔린 권고 스크립트와 지난 기록을 지우지 않는다 (← 6. 목표와 비목표)
- R-8: herdr가 응답하지 않은 때의 지금 동작을 시험으로 굳히지 않는다 (← 6. 목표와 비목표)

## 코드 지도

| 파일 | 이번에 하는 일 | 출처 |
|---|---|---|
| `dotfiles/tests/test_seat.py` | 새로. AC-1~AC-11 · AC-14 · AC-15 | (← 테스트 계획) |
| `scripts/local-verify.sh` | 상태판이 바뀌었는지 가르고 시험을 부른다. 머리 주석도 맞춘다 | (← 4. 고른 안과 버린 안) |
| `dotfiles/sync.sh` | `STATUS_SCRIPTS`에서 권고 스크립트를 뺀다 | (← 6. 목표와 비목표) |
| `dotfiles/ccstatusline/settings.json` | 넷째 줄을 통째로 뺀다 | (← 6. 목표와 비목표) |
| `dotfiles/claude/statusline-skill-hints.sh` | 지운다 | (← 6. 목표와 비목표) |
| `dotfiles/tests/test_sync_yes.py` | 스크립트 목록에서 뺀다 | (← 검증 세션) |
| `dotfiles/README.md` | 상태줄 표 · 받기 안내 · 테스트 줄 | (← 6. 목표와 비목표) |
| `CLAUDE.md` · `dotfiles/CLAUDE.md` | 사용자가 허락한 글로만 고친다 | (← 10. 상세 설계) |

## 상세 설계

상태판 시험

- 불러오기: `importlib`로 `seat.py`를 모듈로 부른다. 불러오기 전에 `HOME`과 `SEAT_STATE_DIR` · `SEAT_CLAUDE_JSON` · `SEAT_CLAUDE_PROJECTS` · `SEAT_CLAUDE_SESSIONS` · `SEAT_CONDUCTOR_CONF` · `SEAT_INBOX_DIR` · `SEAT_NOTIFY_LOG` · `SEAT_PLUGINS_JSON` · `SEAT_USAGE_FILE` · `SEAT_TRASH_CMD`를 임시 폴더로 바꾼다 (← 맥락)
- 가짜 herdr: `Herdr`와 같은 꼴(`h(...)` · `h.text(...)` · `session`)의 객체다. 부른 인자를 적고, 거절은 `HerdrError`를 던져 만든다 (← 10. 상세 설계)
- 부르는 자리: 입력 줄은 `input_state` · `BoardLoop._once` · `_wake_sync` · `_wake_cleanup` · `cmd_track`, 신뢰는 `write_trust`, 노트는 `trash_note`와 `_MemoryView.take`다 (← 맥락)
- 망가뜨려 보기: `seat.py`의 임시 사본에서 한 줄을 바꾸고, 시험이 그 사본을 부르게 한다. 어느 파일을 부를지는 환경 변수 `SEAT_UNDER_TEST`로 바꾼다. 없으면 레포의 `seat.py`다 (← 검증 세션)

머지 전 검사

- 차례: `phases/` 남음 확인 → 훅 장면 모음 → 상태판 시험(바뀐 때만) → 공용 스크립트 (← 10. 상세 설계)
- 기준 브랜치는 `plugins/claude-harness/scripts/base-branch.sh`가 낸 이름으로 `origin/<이름>`을 먼저, 없으면 `<이름>`을 쓴다. 공용 스크립트가 쓰는 차례와 같다 (← 검증 세션)
- 견주기: `git diff --quiet --no-renames <기준>...HEAD -- dotfiles/herdr/seat dotfiles/tests/test_seat.py scripts/local-verify.sh`. 종료 0만 「안 바뀜」이고 나머지는 모두 시험을 돌린다 (← 맥락)
- 건너뛸 때 「상태판이 안 바뀌어 시험을 건너뜀」 한 줄을 낸다 (← 8. 상황별 동작)
- 시험이 실패하면 종료 1이고 공용 스크립트를 부르지 않는다. 그래서 통과 표시가 안 올라간다 (← 테스트 계획)

## 공통 관심사

- 보안 · 개인정보: 시험 값은 모두 지어낸다. 레포가 공개다 (← 11. 공통 관심사)
- 운영: 상태판 시험만 돌려 10초 안이다. 넘으면 머지 전 검사에 넣기 전에 지휘에 알린다 (← 9. 열린 질문과 누가 정하나)
- 비용: 모델을 부르지 않는다 (← 검증 세션)

## 테스트 전략

- AC-1~AC-11 · AC-14 · AC-15는 `dotfiles/tests/test_seat.py`가 본다 (← 테스트 계획)
- AC-12 · AC-13은 시험으로 남기지 않는다. 레포가 새 테스트를 상태판에만 허락해서, 임시 사본과 임시 홈에서 돌린 출력으로 확인한다 (← 검증 세션)
- AC-16은 망가뜨린 사본마다 시험을 돌린 출력으로 확인한다 (← 테스트 계획)
- AC-12를 볼 때 `gh`는 가짜를 쓴다. 진짜 통과 표시를 올리지 않게 하려는 것이다 (← 검증 세션)

## 배포와 롤백

- 상태판 코드가 안 바뀌어 켜진 상태판은 다시 뜨지 않는다 (← 12. 배포와 롤백)
- 자동 받기가 첫 받기를 옛 `sync.sh`로 돌아 없는 권고 스크립트를 한 번 찾는다. 임시 홈에서 종료 0이었다 (← 추정 모음)
- 되돌리기: 권고 스크립트가 남은 맥은 그대로 돌아간다. 없는 맥은 두 번째 받기부터 멈추고, 받기 clone에서 `dotfiles/sync.sh --first`를 한 번 돌리면 풀린다 (← 12. 배포와 롤백)

## 기술 결정

ADR은 쓰지 않는다. 아래 셋은 PR 하나로 되돌릴 수 있다. (← 검증 세션)

- 시험 자리: `dotfiles/tests/test_seat.py` 한 장. 결정 주체: 지휘(트랙 추천 수용) (← 4. 고른 안과 버린 안)
- 다시 뜨기 전 확인: 지금 확인(`--help`)만. 머지 전에 도는 시험을 뜰 때마다 되풀이하면 새 코드로 바뀌는 때만 늦어진다. 결정 주체: 지휘(트랙 추천 수용) (← 4. 고른 안과 버린 안)
- 받기 스크립트가 바뀐 때: README 한 줄. 결정 주체: 지휘(트랙 추천 수용) (← 4. 고른 안과 버린 안)
