# Step 4: define-miss-tail

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/plugin-log-2027-01-02/PRD.md: 「무엇을」 · 「수용 조건」의 AC-5, AC-6
- docs/plans/plugin-log-2027-01-02/ARCHITECTURE.md: 「불변 규칙」의 R-2 · R-3 · 「코드 지도」의 `skills/conductor/references/misses.md` · 「상세 설계」의 괄호 줄
- .claude/rules/non-obvious-patterns.md: local-git-no-private-lines, local-docs-example-with-ban. 첫 파일을 쓰기 전에 읽는다

## 의도

- 채우는 수용 조건: AC-5 · AC-6. 이 글만 보고 괄호의 칸을 가를 수 있게 한다. 장부 스크립트는 괄호를 지금처럼 글의 일부로 읽는다
- `tdd: false`. 까닭: 플러그인에는 테스트를 두지 않는다(ADR-072)

## 작업

- `plugins/claude-harness/skills/conductor/references/misses.md`의 「「기록」 줄: 실수가 한 번 날 때마다 한 줄」 절만 고친다. 아래 줄 바로 뒤에 새 줄을 넣는다
- 예시는 지어낸 것이다. 실제 원장의 줄을 옮기지 않는다

넣을 자리(이 줄 뒤)

````text
- ID 자리에는 ID만 적는다. `M-7 재발`처럼 낱말이 붙으면 원장에 없는 ID로 읽힌다. 붙은 낱말은 글로 옮긴다: `- 2026-03-09 · M-7 · 재발, 같은 화면`
````

더할 글자

````text
- 줄의 날짜는 실수가 난 날이다. 알게 된 날이 아니다
- 글 끝에 괄호를 붙여 언제 알았고 누가 찾았는지를 적는다. 꼴은 `(알게 됨 <시각> · <레포> <트랙> · 찾음: <쪽> · 시작 <시각>)`이다. 예: `- 2026-03-09 · M-7 · 저장 단추가 안 눌림 (알게 됨 14:20 · sample-app web-fix · 찾음: 사용자 · 시작 13:05)`

  | 칸 | 뜻 | 맞는 꼴 |
  |---|---|---|
  | `알게 됨 <시각>` | 실수를 알게 된 시각 | 아래 시각의 꼴 |
  | `<레포> <트랙>` | 실수가 난 레포와 트랙 | 영문 · 숫자 · `.` · `_` · `-`로 된 낱말 하나나 둘. 하나면 레포다. 이름표를 붙이지 않는다 |
  | `찾음: <쪽>` | 실수를 찾은 쪽 | `사용자` · `지휘` · `작업 세션` 가운데 하나 |
  | `시작 <시각>` | 실수가 시작된 시각 | 아래 시각의 꼴 |

- 시각은 `HH:MM`이다. 줄의 날짜와 다른 날이면 앞에 그 날짜를 붙인다: `알게 됨 2026-03-10 09:15`
- 칸은 모두 선택이다. 모르는 칸은 빼고, 꼴이 틀린 칸은 없는 것으로 본다
- `알게 됨` · `찾음:` · `시작` 가운데 꼴이 맞는 칸이 하나도 없는 괄호는 글의 일부다. 레포와 트랙만 적힌 괄호도 글의 일부다
````

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0 (`verify.test`. typecheck와 build는 이 레포에 없다)
- 장면 `ldg-state-miss-tails` 어긋남 0. 검증 세션이 넘기기 전에 커밋한다. 스크립트를 고치지 않으므로 처음부터 통과한다
- `git diff --numstat`에서 `track_ledger.py`가 안 나온다

## 검증 절차

1. 검증 세션이 위 명령을 돌린다. 구현 세션은 `hook-scenes.py`와 판정 스크립트를 돌리지 않는다
2. `docs/plans/plugin-log-2027-01-02/ARCHITECTURE.md` 「불변 규칙」과 바뀐 줄을 견준다
3. 결과는 검증 세션이 `phases/plugin-log/index.json`의 이 step에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지. `scripts/hook-scenes.py`는 검증 세션만 고친다
- `dotfiles/**`와 `track_ledger.py`를 고치지 않는다
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외이고, 거기서도 고치지 않는다
- 적힌 새 글자를 다듬지 않는다. 「지금」의 글자가 그 파일에 정확히 한 번 나오지 않으면 멈추고 알린다
