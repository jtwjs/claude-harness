# Step 4: real-ledger-check

## 읽어야 할 파일

- CLAUDE.md
- .claude/rules/non-obvious-patterns.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/plugin-tmp-cdt-ledger-2026-12-25/PRD.md: 「무엇을」 · 「키워드」 · 「상황별 동작」 · 「수용 조건」의 AC-7 · AC-9와 나머지 모두
- docs/plans/plugin-tmp-cdt-ledger-2026-12-25/ARCHITECTURE.md: 「배포와 롤백」 · 「불변 규칙」
- docs/plans/plugin-tmp-cdt-ledger-2026-12-25/ADR.md: 「바뀜과 옮김을 적는 자리」

## 의도

- 채우는 수용 조건: AC-7 · AC-9. 실제로 쌓인 장부가 전과 같이 읽히는지 본다

## 작업

검증 세션이 돈다. 바꿀 파일은 없다. 돌린 명령과 결과의 수만 `summary`에 남긴다. 장부의 글과 번호는 적지 않는다.

1. 지휘 장부의 사본을 임시 폴더에 두고, 고치기 전(`git show origin/main:`)과 후의 스크립트로 `state --json`을 불러 견준다. 「옮긴 것」과 「놓친 것」의 새 칸을 빼고 같아야 한다
2. 새 칸이 든 임시 장부를 고치기 전 스크립트로 읽는다. 못 읽은 줄이 0이어야 한다
3. 임시 장부에서 여섯을 차례로 부르고 종료 코드를 남긴다
4. 상태판의 「끝난 것」 그리기 함수에 새 `state --json`을 넣어 예외가 안 나는지 본다

## Acceptance Criteria

- 위 네 가지의 명령과 결과가 `summary`에 있다

## 검증 절차

1. 구현 세션은 `python3 -m py_compile`과 임시 지휘 자리에서 명령을 손으로 불러 보는 것까지 한다. 장면 모음과 판정 스크립트는 검증 세션이 돌린다.
2. 결과는 검증 세션이 `phases/ledger-links/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · `scripts/hook-scenes.py` 수정 금지. 장면이 틀렸다고 보면 고치지 않고 검증 세션에 알리고 멈춘다.
- 쌓기만 하는 기록(`docs/plans/` · `phases/`)은 고치지 않는다.
- `~/.claude` 아래와 실제 지휘 자리의 장부를 읽지 않는다. 손으로 부를 때는 임시 폴더에 지어낸 장부를 만들고 `CLAUDE_CONDUCTOR_CONFIG`로 그 자리를 가리킨다. 플러그인 스킬 문서는 읽어도 된다.
- 이 레포는 공개돼 있다. 사람 이름 · 실제 경로 · 실제 장부의 글을 쓰지 않는다.
