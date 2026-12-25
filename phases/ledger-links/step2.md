# Step 2: find-command

## 읽어야 할 파일

- CLAUDE.md
- .claude/rules/non-obvious-patterns.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/plugin-tmp-cdt-ledger-2026-12-25/PRD.md: 「무엇을」 · 「키워드」 · 「상황별 동작」 · 「수용 조건」의 AC-1 · AC-10 · AC-11 · AC-13
- docs/plans/plugin-tmp-cdt-ledger-2026-12-25/ARCHITECTURE.md: 「불변 규칙」 R-3 · R-4 · R-6 · 「경계 · 의존 방향」 · 「상세 설계」의 「명령」
- docs/plans/plugin-tmp-cdt-ledger-2026-12-25/ADR.md: 「바뀜과 옮김을 적는 자리」
- plugins/claude-harness/skills/conductor/scripts/track_ledger.py: step 1이 더한 `trail` · `replaced` · `moved` · `carried`와 `cmd_state`
## 의도

- 채우는 수용 조건: AC-1 · AC-10 · AC-11 · AC-13(`find`의 표시). 옛 줄을 찾은 자리에서 지금 줄을 읽게 한다

## 작업

바꿀 파일은 `plugins/claude-harness/skills/conductor/scripts/track_ledger.py` 하나다. step 1이 끝난 코드 위에서 한다.

- `find <번호 또는 낱말>`을 더한다. `cmd_state`처럼 `conductor.seat()`의 장부를 읽고 쓰지 않는다. 지휘 자리 밖에서도 돈다. 지휘 자리나 장부가 없으면 종료 2다
- `#?` 뒤가 모두 숫자면 번호다. 아니면 낱말이고, 대소문자를 가리지 않고 글 · 제목(붙인 제목 줄도) · 닫는 글 · 트랙에서 찾는다. 닫는 줄이나 제목 줄에서 맞으면 원래 줄을 한 번만 보인다
- 줄 하나의 꼴(글은 자르지 않는다. 해당 없는 줄은 내지 않는다)

  ```text
  #12 판정 2026-03-02 · 트랙 web
      <글>
      제목: <제목>
      바꾸는 줄: #7
      바뀜: #30 → #41
      지금 판정 #41 (2026-03-09): <글>
      옮김 2026-03-05: #35 → #40 (열림)
      옮긴 글: <닫는 글>
      닫힘 2026-03-05: <닫는 글>
      그만둠 2026-03-05: <이유>
      딸린 줄 2: #20 · #21
  ```

  - 옮김 끝의 괄호는 마지막 줄의 상태다: `열림` · `끝남` · `그만둠` · `못 읽음`(그 번호의 줄이 없음)
  - 닫는 글이 없으면 `닫힘 2026-03-05 (글 없음)`이다
  - 옮긴 줄에는 「닫힘」을 내지 않는다
- 준 번호가 닫는 줄이나 제목 줄이면 첫 줄에 `#40: #20의 닫는 줄` 또는 `#40: #20의 제목 줄`을 내고 원래 줄을 보인다
- 없는 번호는 종료 2, `#N 줄이 없음` 꼴이다
- 낱말로 찾으면 첫 줄이 `N개 찾음 (읽은 줄 R · 못 읽은 줄 B)`이다. 20개를 넘으면 뒤의 20개만 보이고 첫 줄 끝에 ` · 뒤의 20개만 보임`을 붙인다. 0개여도 종료 0이다
- 화면을 깨는 제어 문자는 빈칸으로 바꾼다. `clean`을 쓰되 길이로 자르지 않는다
- 파일 머리 주석 Usage와 종료 코드 설명에 `find`를 더한다. `#`은 따옴표가 없으면 셸이 주석으로 읽는다는 말도 적는다
- `tdd: false` 사유: 이 레포는 테스트 파일을 두지 않는다(ADR-072). 검증 세션이 장면을 먼저 커밋하고 그 장면으로 확인한다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `python3 scripts/hook-scenes.py`에서 id가 `ldg-`로 시작하는 장면이 모두 통과한다(검증 세션이 돌린다)

## 검증 절차

1. 구현 세션은 `python3 -m py_compile`과 임시 지휘 자리에서 명령을 손으로 불러 보는 것까지 한다. 장면 모음과 판정 스크립트는 검증 세션이 돌린다.
2. 결과는 검증 세션이 `phases/ledger-links/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · `scripts/hook-scenes.py` 수정 금지. 장면이 틀렸다고 보면 고치지 않고 검증 세션에 알리고 멈춘다.
- 쌓기만 하는 기록(`docs/plans/` · `phases/`)은 고치지 않는다.
- `~/.claude` 아래와 실제 지휘 자리의 장부를 읽지 않는다. 손으로 부를 때는 임시 폴더에 지어낸 장부를 만들고 `CLAUDE_CONDUCTOR_CONFIG`로 그 자리를 가리킨다. 플러그인 스킬 문서는 읽어도 된다.
- 이 레포는 공개돼 있다. 사람 이름 · 실제 경로 · 실제 장부의 글을 쓰지 않는다.
