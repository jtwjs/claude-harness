# Step 3: leftover-records

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-gap-2026-12-26/PRD.md: 「무엇을」 · 「수용 조건」의 AC-12 · AC-13
- docs/plans/plugin-gap-2026-12-26/ARCHITECTURE.md: 「불변 규칙」의 R-2 · R-3 · R-4 · R-5 · 「상세 설계」의 「둘째 PR」 8 · 9번
- dotfiles/herdr/seat/HERDR-CHECK.md: 「5. 지휘 깨우기」
- .claude/observations.md: 「닫힌 것」


## 의도

- 채우는 수용 조건: AC-12 · AC-13 — 받지 않은 후보와 옮긴 한 줄을 남긴다

## 작업

- `tdd: false`: 이 레포에는 플러그인 테스트를 두지 않는다(하네스 레포 ADR-072)
- 고칠 글자는 ARCHITECTURE.md 「상세 설계」의 「둘째 PR」 8 · 9번에 있다. 줄여 옮기거나 다듬지 않고 그 글자를 그대로 넣는다. 글자는 사용자가 정했다
- 항목의 「앞」 글자를 「뒤」 글자로 바꾼다. 「앞」이 「없음(새 줄)」이면 적힌 자리에 「뒤」를 목록 한 줄로 더한다
- 8번의 「뒤」는 맨 앞의 `- `까지 넣을 글자다. 「5. 지휘 깨우기」의 「하는 법」 줄 바로 위에 둔다
- 9번의 행은 들여쓰기 세 칸을 빼고 표 끝에 이어 붙인다. 순서도 그대로 둔다
- 「앞」 글자가 지금 파일에 정확히 한 번 있지 않으면 고치지 않고 검증 세션에 알린다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `verify.test`는 없다(하네스 레포 ADR-072)
- `git diff --numstat <테스트 커밋>` 이 `HERDR-CHECK.md` 1줄 더함 · 0줄 지움, `.claude/observations.md` 20줄 더함 · 0줄 지움이고 다른 파일은 없다
- 더한 행 가운데 판정이 「버림:」인 것이 12, 「보류:」가 7, 「확인 글로 옮김:」이 1이다
- 더한 행마다 `|`가 다섯 개다

## 검증 절차

1. 검증 세션이 위 AC 명령을 돌린다. 구현 세션은 판정 스크립트를 돌리지 않는다. 문법 검사는 돌려도 된다
2. 바뀐 글자를 ARCHITECTURE.md 「상세 설계」의 「둘째 PR」 글자와 견준다
3. 결과는 검증 세션이 `phases/plugin-gap-rules/index.json`의 이 step에 적는다. 구현 세션은 적지 않는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다. `.claude/observations.md`는 이 step이 행을 더하는 파일이라 예외다. 있던 행은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다
