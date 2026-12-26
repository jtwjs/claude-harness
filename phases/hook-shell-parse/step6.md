# Step 6: usage-average-and-leftovers

`tdd: false`. 이 레포에는 새 테스트를 쓰지 않는다(ADR-072). 확인은 훅 장면과 지난 명령 견주기로 한다.

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/plugin-hook-slim-2026-12-26/PRD.md: 「무엇을」 · 「수용 조건」의 AC-6
- docs/plans/plugin-hook-slim-2026-12-26/ARCHITECTURE.md: 「불변 규칙」 · 「코드 지도」의 이 step 파일 · 「상세 설계」의 「해석 모듈」
- docs/hook-authoring.md: 훅을 고치기 전에 읽는다. 이 파일은 고치지 않는다
- scripts/hook-usage.sh · plugins/claude-harness/hooks/lib/bash_danger.py의 `first_words` · `judge` · plugins/claude-harness/hooks/lib/shell_parse.py의 `Piece` · `runnable`

## 의도

- 채우는 수용 조건: AC-6 — 시간 칸이 빈 옛 줄 때문에 평균이 실제보다 작게 나온다. 앞 리뷰에서 남긴 제안도 같이 치운다

## 작업

- `scripts/hook-usage.sh`: 평균 초를 시간 칸이 있는 줄로만 나눈다. 나눈 줄 수를 평균 옆 칸에 보인다. 그런 줄이 0개면 평균에 `-`를 쓴다. 건수 · 합계 · 시험 줄을 따로 세는 것은 그대로다
- `bash_danger.py`: `first_words(pieces)`의 안 쓰는 인자를 뺀다. 부르는 곳도 고친다
- `shell_parse.py`: `Piece.next`는 밖에서 쓰는 곳이 없다. `Piece`에서 빼고 설명 글을 맞춘다. 안에서 파이프를 따라가는 `_Cmd.next`는 그대로 둔다
- `bash_danger.py`의 `judge`: 지금 폴더가 지워졌으면 `os.getcwd()`가 죽어 본체가 죽는다. 폴더를 못 알면 빈 글로 두고 이어 간다. 뒤의 판정이 빈 글을 받아도 죽지 않아야 한다
- UTF-8이 아닌 입력은 고치지 않는다. 지난 훅 기록에서 이 훅의 `noinput`이 0줄이었다(2026-12-26)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(이 레포의 `verify.test`다. `verify`에 다른 칸은 없다)
- 시간 칸이 있는 줄과 없는 줄을 섞은 가짜 기록으로 돌려, 평균이 있는 줄로만 나온다(검증 세션)
- 새 장면: 지워진 폴더에서 `ls`는 경고 없이 종료 0이고, 강제 push는 종료 2다(검증 세션)

## 검증 절차

1. 검증 세션이 위 확인을 돌린다. 구현 세션은 장면 검사 · 판정 스크립트 · 지난 명령 견주기를 돌리지 않는다. 문법 검사는 돌려도 된다
2. ARCHITECTURE.md 「불변 규칙」과 대조한다
3. 결과는 검증 세션이 `phases/hook-shell-parse/index.json`에 적는다(성공 `completed` + `summary` · 상한을 넘으면 `error` · 판단 불가면 `blocked`)

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지. `scripts/hook-scenes.py`는 검증 세션이 넘기기 전에 고쳐 커밋한다. 구현 세션은 고치지 않는다
- 쌓기만 하는 기록(`docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 이름을 바꿀 때도 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서는 예외다
- 설치된 플러그인 폴더의 훅을 고치거나 끄지 않는다. 정규식과 막는 범위는 이 step이 적은 것 말고 바꾸지 않는다. 놓치는 꼴을 찾으면 고치지 말고 검증 세션에 보낸다
