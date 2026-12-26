# Step 2: repo-rule-lines

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-gap-2026-12-26/PRD.md: 「무엇을」 · 「수용 조건」의 AC-11 · AC-14
- docs/plans/plugin-gap-2026-12-26/ARCHITECTURE.md: 「불변 규칙」의 R-2 · R-3 · R-4 · R-5 · 「상세 설계」의 「둘째 PR」 2 · 3 · 4 · 5번
- docs/hook-authoring.md: 「지금 훅을 고칠 때」


## 의도

- 채우는 수용 조건: AC-11 · AC-14 — 이 레포에만 거는 글 두 장이다

## 작업

- `tdd: false`: 이 레포에는 플러그인 테스트를 두지 않는다(하네스 레포 ADR-072)
- 고칠 글자는 ARCHITECTURE.md 「상세 설계」의 「둘째 PR」 2 · 3 · 4 · 5번에 있다. 줄여 옮기거나 다듬지 않고 그 글자를 그대로 넣는다. 글자는 사용자가 정했다
- 항목의 「앞」 글자를 「뒤」 글자로 바꾼다. 「앞」이 「없음(새 줄)」이면 적힌 자리에 「뒤」를 목록 한 줄로 더한다
- `CLAUDE.md`의 다른 글자는 고치지 않는다. 규칙 파일이고, 사용자가 이 문장만 허락했다
- 4번의 새 줄은 「막는 패턴을 뺄 때는」으로 시작하는 줄 바로 아래에 둔다. 앞의 줄과 같은 단의 목록 줄이다
- 「앞」 글자가 지금 파일에 정확히 한 번 있지 않으면 고치지 않고 검증 세션에 알린다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `verify.test`는 없다(하네스 레포 ADR-072)
- `git diff --numstat <테스트 커밋>` 이 `CLAUDE.md` 1줄 더함 · 1줄 지움, `docs/hook-authoring.md` 3줄 더함 · 2줄 지움이고 다른 파일은 없다
- `grep -cF '「PR CI 통과」' CLAUDE.md` 가 0이다(고치기 전 1)
- `grep -cF '예외를 지운 사본' docs/hook-authoring.md` 가 0이다(고치기 전 1)
- `grep -cF '아래 다섯을 하나씩' docs/hook-authoring.md` 가 1이다. 장면 항목의 수는 그대로다

## 검증 절차

1. 검증 세션이 위 AC 명령을 돌린다. 구현 세션은 판정 스크립트를 돌리지 않는다. 문법 검사는 돌려도 된다
2. 바뀐 글자를 ARCHITECTURE.md 「상세 설계」의 「둘째 PR」 글자와 견준다
3. 결과는 검증 세션이 `phases/plugin-gap-rules/index.json`의 이 step에 적는다. 구현 세션은 적지 않는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다
