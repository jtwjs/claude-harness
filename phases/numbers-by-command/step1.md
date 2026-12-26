# Step 1: warn-long-track-name

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/plugin-tmp-docs-slim-2026-12-26/PRD.md: 「무엇을」 · 「수용 조건」의 AC-12
- docs/plans/plugin-tmp-docs-slim-2026-12-26/ARCHITECTURE.md: 「요청 하나 따라가기」 · 「상세 설계」의 「이름과 번호」
- plugins/claude-harness/scripts/session_open.py
- plugins/claude-harness/skills/conductor/references/dispatch.md

## 의도

- 채우는 수용 조건: AC-12. 긴 트랙 이름은 화면에서 잘려 트랙끼리 헷갈린다. 열기 전에 알린다

## 작업

`tdd: false`. 사유: 플러그인에 테스트를 두지 않는다(하네스 레포 ADR-072).

### 자리 1: `plugins/claude-harness/scripts/session_open.py`

설정의 선택 칸 `trackNameMax`를 읽어 `render`의 `--track` 값과 견준다.

| 설정 | stderr |
|---|---|
| 칸이 없다 | 아무것도 더하지 않는다 |
| 1 이상의 정수이고 `len(track)`이 그 값 이하 | 아무것도 더하지 않는다 |
| 1 이상의 정수이고 `len(track)`이 그 값 초과 | 한도와 지금 길이를 한 줄로 낸다 |
| 그 밖의 값(0 · 음수 · 소수 · 문자열 · null · 참 · 거짓 · 목록) | `trackNameMax`가 1 이상의 정수가 아니라고 한 줄로 낸다. 받은 값은 내지 않는다 |

- 어느 경우에나 stdout의 명령과 종료 코드는 지금과 똑같다. 알림 때문에 0이 아닌 코드를 내지 않는다
- 명령을 내지 못하는 경우(종료 1 · 2 · 3)에는 이름 알림을 내지 않는다
- 파이썬에서 `True`는 `int`다. 참 · 거짓을 정수로 세지 않는다
- 줄어든 이름을 짐작해 적지 않는다
- 설정 파일을 두 번 읽지 않는다. `show`와 `set`의 동작은 그대로다. `set`은 이 칸을 남긴다(지금도 다른 칸을 남긴다)
- 파일 머리의 설명에 칸의 이름 · 뜻(`--track` 값의 글자 수 한도, 여는 도구가 붙이는 꼬리는 뺀 수) · 없을 때와 틀릴 때를 더한다

### 자리 2: `plugins/claude-harness/skills/conductor/references/dispatch.md`

지금

```text
- 트랙(`{track}`): `<레포>-<트랙>`. `<트랙>`은 세션 이름의 것과 같은 글자다.
```

바꾼 뒤

```text
- 트랙(`{track}`): `<레포>-<트랙>`. `<트랙>`은 세션 이름의 것과 같은 글자다. 사용자 설정에 이름 한도(`trackNameMax`)가 있고 이 값이 더 길면, 명령은 그대로 나오고 표준 오류에 한도와 지금 길이가 나온다. 화면에서 이름이 잘려 다른 트랙과 헷갈리겠으면 열기 전에 `<트랙>`을 줄이고, 그 글자가 든 곳(브랜치 · 세션 이름 · 지시문 파일 이름)도 같이 바꾼다. 아니면 그대로 연다.
```

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 실패 0
- 표의 네 경우에서 stdout과 종료 코드가 앞 커밋의 스크립트와 같고, stderr만 표대로다

## 검증 절차

1. 검증 세션이 가짜 설정으로 표의 경우를 직접 돌려 출력과 종료 코드를 본다
2. 결과를 `phases/numbers-by-command/index.json`에 적는다(구현 세션은 적지 않는다)

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정과 추가 금지
- `~/.claude` 아래의 설정을 읽거나 쓰지 않는다. 돌려 볼 때는 `CLAUDE_SESSION_OPEN_CONFIG`로 가짜 설정을 준다
- 이 컴퓨터의 이름 한도 값과 개인 경로를 코드 · 주석 · 커밋에 적지 않는다
