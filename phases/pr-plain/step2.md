# Step 2: sentence-rules

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-pr-plain-2026-12-27/PRD.md: 「무엇을」 · 「수용 조건」의 AC-7 · AC-8
- docs/plans/plugin-pr-plain-2026-12-27/ARCHITECTURE.md: 「불변 규칙」의 R-3 · 「경계 · 의존 방향」
- plugins/claude-harness/docs/principles/write-for-readers.md
- dotfiles/claude/output-styles/finn-brief.md

## 의도

- 채우는 수용 조건: AC-7 · AC-8 — 문장 규칙을 PR 글과 사용자 답에 같이 건다

## 작업

TDD 아님: ADR-072(이 레포는 플러그인 테스트를 두지 않는다).

아래 글자는 정해진 것이다. 뜻을 풀어 다시 쓰지 않는다. 「지금」을 「새 글자」로 그대로 바꾼다. 적지 않은 글은 건드리지 않는다.

`plugins/claude-harness/docs/principles/write-for-readers.md`

지금:

~~~text
상대가 쓰는 용어를 그대로 쓴다.
~~~

새 글자:

~~~text
상대가 쓰는 용어를 그대로 쓴다. 읽는 사람이 모르는 새 말만 18번대로 푼다.
~~~

`plugins/claude-harness/docs/principles/write-for-readers.md`

지금:

~~~text
연결은 읽는 사람이 한다.
~~~

새 글자:

~~~text
연결은 읽는 사람이 한다. PR 본문 「전 → 후」의 `그래서:` 줄은 예외라 지우지 않는다. 그 줄에는 표를 되풀이하지 않고, 읽는 사람에게 좋아지는 것을 쓴다.
~~~

같은 파일 끝에 아래를 더한다(12번 뒤에 빈 줄 하나).

~~~text
## 문장

PR 본문과 사용자에게 하는 답이 같이 쓴다.

13. **한 문장에 사실 하나만 쓴다.**
14. **조건을 앞에 쓴다**(`~면, ~한다`).
15. **누가 하는지 쓴다.**
16. **같은 것은 같은 말로 부른다.** 처음 정한 낱말 하나만 쓴다.
17. **명사를 셋 넘게 잇지 않는다.**
18. **새 말은 처음에 한 번 풀어 쓴다.** 읽는 사람이 모르는 말에만 괄호로 한 구절을 단다. 읽는 사람이 이미 쓰는 말은 6번대로 그대로 쓴다.
~~~

`dotfiles/claude/output-styles/finn-brief.md`

지금:

~~~text
- 상세 설명은 ASD-STE100식(기술 문서를 오해 없이 읽히게 하는 단순 문장 규칙)으로 쓴다(2026-11-27).
~~~

새 글자:

~~~text
- 모든 답은 ASD-STE100식(기술 문서를 오해 없이 읽히게 하는 단순 문장 규칙)으로 쓴다. 짧은 답 · 보고 · 질문도 같다. 반말과 선배 말투는 그대로 둔다(2026-12-27, 옛 「상세 설명」을 넓힘).
~~~

`dotfiles/claude/output-styles/finn-brief.md`

지금:

~~~text
  - 조건을 앞에 쓴다(「~면, ~한다」).
~~~

새 글자:

~~~text
  - 조건을 앞에 쓴다(「~면, ~한다」).
  - 누가 하는지 쓴다.
~~~

`dotfiles/claude/output-styles/finn-brief.md`

지금:

~~~text
2. 그다음은 기본형의 상세 설명 규칙(ASD-STE100식)으로 쓴다.
~~~

새 글자:

~~~text
2. 그다음은 기본형의 문장 규칙(ASD-STE100식)으로 쓴다.
~~~

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0(`verify.test`다. 검증 세션이 돌린다)
- `grep -cE '^1[3-8]\. ' plugins/claude-harness/docs/principles/write-for-readers.md` 출력이 6
- `git diff --numstat origin/main -- dotfiles/claude/output-styles/finn-brief.md` 출력의 앞 두 칸이 3과 2. 검증 세션이 바뀐 줄을 설계서의 허락받은 글자와 견준다

## 검증 절차

1. 검증 세션이 위 명령을 실행한다. 구현 세션은 테스트와 판정 스크립트를 돌리지 않는다
2. 검증 세션이 「불변 규칙」과 바뀐 줄을 견준다
3. 검증 세션이 `phases/pr-plain/index.json`에 결과를 적는다. 구현 세션은 적지 않는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · **테스트 파일 수정** 금지. `scripts/hook-scenes.py`와 `dotfiles/tests/`를 고치지 않는다
- 새 훅 · 새 검사 · 새 테스트를 만들지 않는다
- 쌓기만 하는 기록(`docs/plans/` · `phases/` · ADR)은 고치지 않는다
- `~/.claude` 아래를 읽거나 고치지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 읽어도 된다
- 이 step만의 멈춤 조건: 「지금」 글자가 파일에 정확히 한 번 나오지 않으면 고치지 않고 검증 세션에 알린다
