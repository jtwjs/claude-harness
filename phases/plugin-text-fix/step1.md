# Step 1: brief-check-names

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/plugin-text-2026-12-28/PRD.md: 「무엇을」 · 「수용 조건」의 AC-3 ~ AC-8
- docs/plans/plugin-text-2026-12-28/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · 「코드 지도」 · 「상세 설계」 · 「경계와 의존 방향」
- plugins/claude-harness/scripts/brief_check.py · session_open.py
- plugins/claude-harness/hooks/lib/conductor.py: `seat()`
- plugins/claude-harness/skills/conductor/scripts/track_ledger.py: `read_session_names()`(세션 목록을 부르는 꼴. 불러오지 않고 참고만 한다)
- plugins/claude-harness/skills/sdd/scripts/baseline_check.py: `brief_check`를 불러오는 줄

## 의도

- 채우는 수용 조건: AC-3 ~ AC-8. 틀린 이름이 적힌 지시문으로 세션이 열리지 않게 한다
- `tdd: false` 사유: ADR-072(이 레포에 새 테스트를 쓰지 않는다)

## 작업

- `brief_check.py`에 `--name <세션 이름>`(선택)을 더한다. 머리 글의 Usage · 막는 것 · 출력 · 종료 코드도 같이 고친다
- 차례: 지금의 칸 검사를 먼저 한다. 지휘 자리(`conductor.seat()`)가 None이면 이름 둘을 보지 않고 알리지도 않는다. 설정이 깨졌을 때 `seat()`가 어떻게 하는지 읽고, 오류가 나도 막지 않는다
- 함수 둘을 더한다. 둘 다 (틀린 줄 목록, 알림 목록)을 낸다
  - 보고할 곳: 「보고할 곳」 칸의 첫 백틱 글자를 지휘 자리에서 도는 세션의 이름과 견준다. 하나라도 같으면 통과다
  - 세션 이름: `--name` 값에서 끝의 `-verify` · `-impl` · `-impl<숫자>` 하나를 뗀 글자가 `-<「트랙」 칸의 첫 백틱 글자>`로 끝나는지 본다. `--name`이 없으면 보지 않는다
- 도는 세션: `CLAUDE_CONDUCTOR_CLAUDE`(없으면 `claude`)로 `agents --json`을 부른다. 제한 20초다. `cwd`가 지휘 자리이거나 그 아래이고, `pid`의 프로세스가 살아 있고, `name`이 글자인 것만 센다. 프로세스가 살아 있는지 볼 때 권한 오류는 살아 있는 것이다
- 틀린 줄은 표준 출력, 종료 1이다. 다른 폴더의 세션 이름은 내지 않는다
  - `틀린 칸: 보고할 곳 — 「<적힌 이름>」 세션이 지휘 자리에 없다. 지금 이름: <이름 · 이름>. 지시문의 이 칸을 고친다`
  - `틀린 이름: <세션 이름> — 「트랙」 칸(<트랙>)과 다르다. 여는 명령의 --name을 고친다. 「트랙」 칸이 틀렸으면 지휘가 그 칸을 고친다`
- 알림은 표준 오류이고 종료 코드를 바꾸지 않는다: 도는 세션이 없음 · 명령 실패 · 시간 초과 · 꼴이 다름 · 칸에 백틱 글자가 없음
- 칸이 없거나 비면 지금의 「빠진 칸」 줄만 낸다. 같은 칸을 두 번 알리지 않는다
- `baseline_check.py`가 이 파일을 불러온다. 있는 함수의 이름과 인자를 바꾸지 않는다. `hooks/lib`은 이름을 볼 때만 불러온다. 설치 폴더에 `__pycache__`를 남기지 않는다(`session_open.py`의 `_gate_ok`와 같은 법)
- `session_open.py`: `_brief_ok`가 `--name`도 넘긴다. 통과했을 때 검사의 표준 오류를 그대로 표준 오류에 보인다. 표준 출력은 섞지 않는다. 머리 글의 종료 3 설명에 이름이 다름을 더한다
- `dispatch.md`의 두 줄을 같은 커밋에서 바꾼다. 줄 전체를 바꾸지 않는다. 그 줄에서 「지금」 글자만 「새 글자」로 바꾼다. 줄 번호는 시작 커밋 기준이다.

### `plugins/claude-harness/skills/conductor/references/dispatch.md:28`

지금:

```text
종료 1이면 나온 빠진 칸을 채우고 다시 돌린다.
```

새 글자:

```text
종료 1이면 나온 줄대로 고치고 다시 돌린다.
```

### `plugins/claude-harness/skills/conductor/references/dispatch.md:151`

지금:

```text
표준 오류에 나온 빠진 칸을 지시문에 채우고 다시 부른다.
```

새 글자:

```text
표준 오류에 나온 줄대로 지시문이나 이름을 고치고 다시 부른다.
```


## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. 검증 세션이 판정한다). 타입 검사와 빌드는 이 레포에 없다
- AC-3 ~ AC-8을 가짜 세션 목록 명령(`CLAUDE_CONDUCTOR_CLAUDE`)과 임시 지휘 설정(`CLAUDE_CONDUCTOR_CONFIG`)으로 검증 세션이 돌린다
- `python3 scripts/hook-scenes.py` 통과

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트 명령과 판정 스크립트를 돌리지 않는다
2. 바뀐 줄이 「작업」의 글자와 같은지 `git diff`로 본다
3. 결과는 검증 세션이 `phases/plugin-text-fix/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 읽기만 한다
- 「작업」에 없는 줄은 고치지 않는다. 어긋난 줄을 더 찾으면 고치지 말고 끝 메시지에 적는다
