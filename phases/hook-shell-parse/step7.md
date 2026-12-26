# Step 7: one-python

`tdd: false`. 이 레포에는 새 테스트를 쓰지 않는다(ADR-072). 확인은 훅 장면과 지난 명령 견주기로 한다.

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/plugin-hook-slim-2026-12-26/PRD.md: 「무엇을」 · 「수용 조건」의 AC-13
- docs/plans/plugin-hook-slim-2026-12-26/ARCHITECTURE.md: 「불변 규칙」 · 「코드 지도」의 이 step 파일 · 「상세 설계」의 「해석 모듈」
- docs/hook-authoring.md: 훅을 고치기 전에 읽는다. 이 파일은 고치지 않는다
- plugins/claude-harness/hooks/identifier-check.sh · plugins/claude-harness/hooks/lib/paths.py의 `private_list` · plugins/claude-harness/hooks/lib/identifier_check.py의 `main`

## 의도

- 채우는 수용 조건: AC-13 — 이름 검사가 명령마다 파이썬을 두 번 이어서 띄운다. 한 번으로 줄인다

## 작업

- `CLAUDE_PRIVATE_WORDS`가 없을 때, 껍데기가 `paths.py private-list`를 따로 띄우지 않는다. `identifier_check.py`가 `paths.private_list()`를 직접 불러 자리를 찾는다
- 결과는 지금과 같아야 한다

  | 때 | 종료 | 훅 기록 |
  |---|---|---|
  | 목록 파일이 없다 | 0, 출력 없음 | `nolist` |
  | 경로 계약을 못 읽었고 내보내는 명령이다 | 2, 지금 알림 그대로 | `error` |
  | 경로 계약을 못 읽었고 다른 명령이다 | 0 | `error` |
  | 목록이 있다 | 지금 판정 그대로 | 지금 그대로 |

- 껍데기가 이 넷을 가르게 표준 출력에 낱말 하나를 낸다. 표준 출력이 화면으로 새지 않게 지금처럼 껍데기가 받는다
- 계약을 읽는 중의 모든 오류는 계약을 못 읽은 것으로 본다. 지금은 `paths.py`가 0이 아닌 종료를 내면 그렇게 본다
- push 글자가 있을 때 세션 표시를 보는 파이썬(`identifier_session.py --state`)은 그대로 둔다. 목록이 없는 컴퓨터에서 이 확인이 새로 돌아도 결과는 같아야 한다
- 시간을 더 줄이려는 다른 고침은 하지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(이 레포의 `verify.test`다. `verify`에 다른 칸은 없다)
- 이름 검사의 장면이 고치지 않고 모두 통과한다. 위 표 넷이 장면에 있는지 보고 없으면 더한다(검증 세션)
- push 글자가 없는 명령에서 이 훅이 띄우는 파이썬이 한 번이다(검증 세션)

## 검증 절차

1. 검증 세션이 위 확인을 돌린다. 구현 세션은 장면 검사 · 판정 스크립트 · 지난 명령 견주기를 돌리지 않는다. 문법 검사는 돌려도 된다
2. ARCHITECTURE.md 「불변 규칙」과 대조한다
3. 결과는 검증 세션이 `phases/hook-shell-parse/index.json`에 적는다(성공 `completed` + `summary` · 상한을 넘으면 `error` · 판단 불가면 `blocked`)

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지. `scripts/hook-scenes.py`는 검증 세션이 넘기기 전에 고쳐 커밋한다. 구현 세션은 고치지 않는다
- 쌓기만 하는 기록(`docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 이름을 바꿀 때도 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서는 예외다
- 설치된 플러그인 폴더의 훅을 고치거나 끄지 않는다. 정규식과 막는 범위는 이 step이 적은 것 말고 바꾸지 않는다. 놓치는 꼴을 찾으면 고치지 말고 검증 세션에 보낸다
