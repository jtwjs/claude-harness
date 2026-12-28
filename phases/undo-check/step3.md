# Step 3: hook-authoring-line

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/undo-check-2026-12-28/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-11
- docs/plans/undo-check-2026-12-28/ARCHITECTURE.md: 「불변 규칙」의 R-7 · 「코드 지도」 · 「상세 설계」의 「부르는 법」

## 의도

- 채우는 수용 조건: AC-11. 훅을 고친 세션이 손으로 고르지 않고 스크립트를 부르게 한다

## 작업

- 시작 조건: 사용자가 새 글자를 허락했다. 검증 세션이 허락을 받은 뒤에 넘긴다. 허락받은 글자가 아래와 다르면 검증 세션이 이 step을 먼저 고친다
- `docs/hook-authoring.md`의 줄 하나만 바꾼다
- 지금 글자:

```text
  - 한 부분을 지운 사본: 예외 줄 · 사람에게 알리는 줄 · 이번 고침의 부분을 하나씩 지운 훅에서 그 부분을 보는 장면이 실패하는지 본다. 실패하지 않으면 그 부분을 지키는 장면이 없다
```

- 새 글자:

```text
  - 한 부분을 지운 사본: 고친 것을 커밋하고 `python3 scripts/undo-check.py`를 뒤에서 돌려 출력이 시키는 대로 한다. 스크립트가 못 보는 셋은 손으로 하나씩 지워, 그 부분을 보는 장면이 실패하는지 본다: 「모름」으로 나온 조각 · 여러 부분이 한 조각에 든 블록 안의 부분 · 예외 줄과 사람에게 알리는 줄(이번에 새로 더한 한 줄짜리 조각만 뺀다). 손으로 지웠는데 실패하지 않으면 그 부분을 지키는 장면이 없다
```

- tdd: false. 까닭: ADR-072(이 레포에 새 테스트를 쓰지 않는다). 확인은 검증 세션이 지난 커밋의 임시 사본에 돌려서 한다

## Acceptance Criteria

- `git diff --numstat docs/hook-authoring.md`가 `1	1`이다
- `grep -c 'scripts/undo-check.py' docs/hook-authoring.md`가 1이다
- `bash scripts/syntax-check.sh` 통과

## 검증 절차

1. 검증 세션이 위 확인을 돌린다. 구현 세션은 테스트(장면 모음 · `dotfiles/tests/` · 판정 스크립트)를 돌리지 않는다. 문법 검사는 돌려도 된다
2. ARCHITECTURE.md의 경계와 불변 규칙을 대조한다
3. 결과는 검증 세션이 `phases/undo-check/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(`scripts/hook-scenes.py` · `dotfiles/tests/`) 금지
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다
