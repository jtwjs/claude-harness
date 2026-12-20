# Step 1: ledger-write-read

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/ldg-2026-12-20/PLAN.md: 1절 · 6절
- plugins/claude-harness/hooks/lib/conductor.py (지휘 자리와 설정 읽기. `seat()` · `is_seat()`을 쓴다)
- plugins/claude-harness/skills/conductor/scripts/tracks_status.py: 머리 주석과 import 꼴만

## 의도

- 완료 조건 6(깨진 줄이 있어도 나머지를 읽고 못 읽은 줄 수를 보인다)의 바탕

## 작업

`plugins/claude-harness/skills/conductor/scripts/track_ledger.py`를 만든다. 머리 주석이 장부 꼴과 종료 코드의 정본이다. 표준 라이브러리만 쓰고 python 3.9에서 돈다.

- 파일: `<seat()>/ledger.jsonl`. 꼴은 PLAN.md 1절 그대로(칸 이름 한국어, 빈 칸은 안 씀, `ensure_ascii=False`)
- `read_ledger(path) -> (rows, bad)`: bad는 (행 번호, 원문) 목록. JSON 아님 · dict 아님 · `번호`가 1 이상 정수 아님 · `종류`가 다섯 밖 · `시각`을 못 읽음이면 깨진 줄이다. 파일이 없으면 빈 목록이고, 있는데 못 읽으면 예외로 가른다(없음과 못 읽음은 다르다)
- `open_rows(rows)`: 어느 줄의 `닫는 줄`로도 안 가리킨 줄. 닫는 줄 자신과 판정은 뺀다
- `append(path, row)`: 파일을 `flock`으로 잠그고, 잠근 채 다시 읽어 번호를 정한 뒤(PLAN 1절 규칙), 한 번의 write로 덧붙인다. 끝 줄에 줄바꿈이 없으면 먼저 넣는다. `done`이 확인부터 쓰기까지 같은 잠금 안에서 돌 수 있게, 잠금은 바깥에서 쥘 수 있는 꼴로 둔다
- 명령
  - `add <부탁|트랙|막힘|판정|약속> "<글>" [--track T] [--todo <노트 경로>] [--link L …] [--date YYYY-MM-DD] [--at <시각>]`
    - 글에 줄바꿈이 있거나 비면 거부. `트랙` · `막힘`은 `--track` 필수. 트랙 이름은 `[a-z0-9][a-z0-9-]*`
    - 같은 이름의 열린 트랙이 있으면 `add 트랙`을 거부
    - `트랙`의 `--link`는 `owner/repo` 꼴. 하나도 없으면 적되 「PR은 모름으로 보인다」를 알린다
    - `--todo`는 세컨드브레인 기준 상대 경로, `.md`는 떼고 적는다. 절대 경로 · `..` · 없는 파일 · 폴더 밖으로 나가는 링크는 거부
    - `--at`은 ISO 시각이나 날짜. 시간대가 없으면 이 맥의 시간대. 미래면 거부
  - `close <번호> ["<글>"]`: 부탁 · 막힘 · 약속을 닫는다. 없는 번호 · 이미 닫힘 · 판정 · 닫는 줄은 거부
  - `close <번호> --dropped "<이유>"`: 트랙만. 장부만 닫고 `할 일 처리: dropped`를 적는다. 트랙을 `--dropped` 없이 닫으면 `done`을 쓰라고 거부
- 쓰는 명령은 `conductor.is_seat(cwd)`가 아니면 아무것도 쓰지 않고 종료 2
- 종료 코드: 0 됨 · 1 남은 것이 있거나 못 씀 · 2 잘못 부름. 이유는 stderr 한 줄

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 구현 세션이 임시 지휘 폴더로 돌려 출력을 남긴다: 종류 다섯 add · close · 이미 닫힌 것 거부 · 지휘 폴더 밖 거부 · 끝 줄바꿈 없는 깨진 줄 뒤에 add(깨진 줄이 그대로고 새 줄이 따로 읽힘) · 동시에 add 20개(번호가 겹치지 않음)
- `tdd: false` 사유: 이 레포는 새 테스트를 쓰지 않는다(ADR-072)

## 검증 절차

검증 세션이 임시 자료로 위 장면을 다시 돌리고 index.json에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 새 테스트 파일 만들기 금지.
- 실제 지휘 폴더 · 실제 세컨드브레인에 쓰지 않는다. 시험은 `CLAUDE_CONDUCTOR_CONFIG`가 임시 폴더를 가리키게 하고 부른다. 세컨드브레인은 읽지도 않는다.
- `~/.claude` 아래를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 공개 레포다. 사람 이름 · 사용자 이름이 든 홈 경로 · 실제 할 일 제목을 코드 · 주석 · 커밋에 쓰지 않는다.
- 장부 줄을 고치거나 지우는 명령을 만들지 않는다.
