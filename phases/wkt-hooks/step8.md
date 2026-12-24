# Step 8: shared-commit-rm-mv

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/wkt-2026-12-24/ARCHITECTURE.md: 「상세 설계」의 「공유 파일 커밋(`shared-commit`)」 가운데 「경로 인자를 푸는 법」 줄
- docs/plans/wkt-2026-12-24/PRD.md: 「수용 조건」의 AC-44
- 하네스 레포 docs/hook-authoring.md (통째로)
- plugins/claude-harness/hooks/lib/shared_commit.py
- plugins/claude-harness/hooks/shared-commit.sh
- plugins/claude-harness/docs/worktrees.md: 「훅이 막는 것과 못 보는 것」

## 의도

- 채우는 수용 조건: AC-44(같은 호출에서 공유 파일을 `git rm` · `git mv` 하고 커밋하면 막힌다). 지금은 인자를 글자로만 견줘서, 공유 폴더째 지우거나 폴더로 옮기는 꼴이 지나간다(지휘가 고치기로 정함, 2026-12-24)
- 막는 대상(공유 파일의 지우기 · 이름 바꾸기)은 그대로다. 인자를 푸는 법만 바꾼다
- `tdd: false`: 이 레포는 테스트를 두지 않는다(ADR-072). 수용 조건은 검증 세션이 장면으로 돌려 확인한다

## 작업

- `hooks/lib/shared_commit.py`: 같은 호출의 앞선 `git rm` · `git mv`가 건드리는 파일을 git에 물어 푼다
  - `git rm <인자…>`: 인자에 걸리는 추적 파일 목록을 git에서 받는다. 폴더 · 와일드카드 인자는 git이 푼다
  - `git mv <옛 경로…> <새 경로>`: 옛 경로는 같은 법으로 푼다. 새 경로는 아직 없는 파일이라 글자로 본다. 받는 쪽이 있는 폴더면 옮기는 이름을 붙인 경로로 본다
  - git에 물어본 결과를 못 얻으면 그 인자는 판정하지 않는다(통과 쪽). 색인을 새로 쓰지 않는 지금의 git 호출 법을 그대로 쓴다
  - 공유 파일이 없는 폴더를 같은 호출에서 지우고 커밋하면 통과해야 한다
- 셸 머리 주석과 한 장의 그 절이 「글자 그대로 견준다」고 적었으면 실제에 맞춘다
- 그 밖의 놓치는 길(`commit -a` · `commit -i` · 변수에 담은 경로)은 고치지 않는다
- 통과할 때 내는 「틀린 항목을 버렸다」 알림은 그대로 둔다. 이 하네스의 셸 호출 앞 훅에는 통과하면서 알림을 보이는 방법이 없다(찾아봄). 새로 만들지 않는다
- 막는 범위를 넓히지 않는다. 넓어지는 곳이 보이면 구현하지 않고 검증 세션에 알린다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. 이 레포에는 타입 검사 · 빌드 명령이 없다)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조: `docs/plans/wkt-2026-12-24/ARCHITECTURE.md`의 「경계와 의존 방향」 · 「불변 규칙」.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/wkt-hooks/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 규칙 파일(`CLAUDE.md` · `.claude/rules/**` · `plugins/claude-harness/templates/.claude/rules/**` · 템플릿 스택 규칙 · 장부 틀 · `CLAUDE.md.tmpl`)은 고치지 않는다(R-8).
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 지난 세션에서 본 명령의 원문을 파일과 커밋에 쓰지 않는다(R-7). 이 묶음이 어디서 온 생각인지도 쓰지 않는다. 우리 말로 이유만 쓴다.
- 테스트 파일을 새로 쓰지 않는다(R-6, 이 레포의 ADR-072).
