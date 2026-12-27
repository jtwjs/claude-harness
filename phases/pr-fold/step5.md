# Step 5: rule-lines

`P/`는 `plugins/claude-harness/`다.

## 읽어야 할 파일

- CLAUDE.md · `.claude/rules/non-obvious-patterns.md`
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-pr-fold-2026-12-27/PRD.md: 「무엇을」 · 「수용 조건」의 AC-11
- docs/plans/plugin-pr-fold-2026-12-27/ARCHITECTURE.md: 「불변 규칙」의 R-7 · 「코드 지도」의 규칙 파일 행
- `P/templates/CLAUDE.md.tmpl` 27 ~ 32줄 · `P/templates/.claude/rules/non-obvious-patterns.md` 13 ~ 22줄 · `.claude/rules/dotfiles-non-obvious-patterns.md` 19 ~ 25줄 · `.claude/rules/non-obvious-patterns.md` 31줄

## 의도

- 채우는 수용 조건: AC-11. 규칙 글이 step 4의 새 자리와 같은 말을 한다
- step 4와 나눈 까닭: 규칙 파일은 사용자 허락을 받은 글자로만 고친다. 허락이 오기 전에는 시작하지 않는다

## 작업

시작 조건: 검증 세션이 사용자 답을 받았다고 넘긴 뒤. 답이 아래와 다르면 검증 세션이 이 글을 먼저 고친다. 지금 글자와 바꿀 글자만 바꾸고 줄의 나머지는 그대로 둔다.

1. `P/templates/CLAUDE.md.tmpl` 「설계 세트」 줄의 한 문장
   - 지금: `회고에서 배운 것과 규칙 후보는 PR 본문에 있고, 회고 전체는 그 PR의 커밋에 있다.`
   - 새 글자: `회고 초안은 그 PR의 커밋에 있다.`
2. 같은 파일 「PR 본문」 줄 전체
   - 새 글자: ``- **커밋 메시지**: 설계한 뒤에 정한 것은 그 변경의 커밋에 `결정: <고른 안> — <이유>. 버린 안: …. (<누가>)` 한 줄로 쓴다. 버린 안이 없으면 그 구절을 뺀다. 설계 세트가 없는 작업은 결정의 이유를 커밋에 한두 줄 쓴다. PR 본문에는 결정 기록을 두지 않는다``
3. `P/templates/.claude/rules/non-obvious-patterns.md`의 「규칙 후보는 여기 바로 쓰지 않는다」 줄 전체
   - 새 글자: ``- 규칙 후보는 여기 바로 쓰지 않는다. 지식 저장소가 있으면 회고와 같이 그 저장소의 프로젝트 허브로 보낸다. 없으면 `.claude/observations.md`의 「규칙 후보」 절에 적는다. 꼴은 `규칙 후보: <문장> · 이유: <한 문장> · PR: <주소나 없음>`이다. 사용자가 승인한 것만 여기로 옮긴다.``
4. `.claude/rules/dotfiles-non-obvious-patterns.md`의 같은 줄: 3의 새 글자와 같다
5. `.claude/rules/non-obvious-patterns.md`의 「PR 본문 틀의 줄을 지우거나 바꾸면」 줄 전체
   - 새 글자: ``- **PR 본문 틀의 줄을 지우거나 바꾸면, 채우지 않은 틀을 머지 가드의 세는 함수(`plugins/claude-harness/hooks/lib/pr_merge_ok.py`)에 넣어 본다.** 예로 둔 체크 줄은 채우지 않은 PR을 멈추는 일도 한다. 0으로 세면 사람이 볼 것이 있는 PR이 그냥 머지된다. (PR #288 · #350)``

`P/templates/.claude/rules/every-change.md`는 옛 칸을 가리키는 줄이 없어 고치지 않는다(「결정 기록 · 회고 · PR 본문」으로 찾음, 0줄).

예상 냄새: 없음: 코드 파일을 고치지 않는다

## Acceptance Criteria

- `git diff`의 더한 줄이 위 새 글자와 글자까지 같고, 다른 줄은 안 바뀌었다
- `python3 "$(claude-harness root)/scripts/rule_index.py" check`가 고치기 전과 같은 종료 코드다
- `bash scripts/syntax-check.sh` 종료 0
- `tdd: false` 사유: 이 레포는 새 테스트를 쓰지 않는다(ADR-072)

## 검증 절차

1. 검증 세션이 위 AC를 돌린다. 구현 세션은 `bash scripts/syntax-check.sh`와, 자기가 만든 임시 폴더의 가짜 자료로 명령을 돌려 보는 것까지 한다
2. `ARCHITECTURE.md`의 경계 · 불변 규칙과 견준다
3. 결과는 검증 세션이 `phases/pr-fold/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 것 · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- 쌓기만 하는 기록(로그 · 회고 · 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 실제 지휘 설정 · 지식 저장소 · 장부로 명령을 돌리지 않는다. 가짜 자료는 `CLAUDE_CONDUCTOR_CONFIG`로 가리킨다
- 커밋은 경로를 지정한다. `git commit -am`과 bare `git stash`를 쓰지 않는다
- 공개 레포다. 사람 이름 · 실제 경로 · 지휘 자리나 지식 저장소의 내용을 쓰지 않는다
