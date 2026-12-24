# Step 6: last-review-fixes

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/skills/sdd/references/implement.md: 「병렬 갈래 (나눔 모드)」
- plugins/claude-harness/skills/sdd/references/plan.md: 「2. 범위」의 세 단계 표 아래 줄
- plugins/claude-harness/skills/sdd/references/review.md: 「체크리스트」 표의 「수용 조건 대조」 행

## 의도

- 이 PR의 마지막 글 리뷰(🔴 0 · 🟡 3)를 고친다. 셋 다 이 PR이 바꾼 줄에서 나왔고, 글대로 하면 멈추거나 두 작업이 한 폴더에서 만난다. 리뷰 뒤 한 번만 고치는 step이다(지휘, 2026-12-24). 새 절차는 더하지 않는다
- `tdd: false`: 이 레포는 테스트를 두지 않는다(ADR-072)

## 작업

1. `implement.md` 「병렬 갈래」 머리 문단: 넓힌 조건이 「지금 시작할 수 있는 phase」만 세어, 한 phase가 phase worktree에서 도는 중에 다른 phase 하나가 시작할 수 있게 되면 그 phase를 트랙 worktree에서 돌리라는 말이 된다. 그러면 구현 중인 트랙 worktree에 검증 세션이 다른 phase를 합치게 된다
   - 「… 지금 시작할 수 있는 phase가 둘 이상이면」을 「… 지금 시작할 수 있는 phase와 phase worktree에서 돌고 있는 phase를 합쳐 둘 이상이면」으로
   - 「지금 시작할 수 있는 phase가 하나뿐이면, 이 갈래를 쓰지 않고 …」를 「돌고 있는 phase가 없고 지금 시작할 수 있는 phase가 하나뿐이면, 이 갈래를 쓰지 않고 …」로
   - `plan.md`의 「선행이 트랙 브랜치에 들어와 지금 시작할 수 있는 phase끼리는 … 동시에 돈다」는 그대로 둔다
2. `plan.md` 세 단계의 붙임 줄: BE가 계약 파일을 다시 커밋했는데(설명 글이나 순서만 달라진 경우) FE 생성 타입을 다시 만드는 phase가 없다. 생성 타입에 설명 글이 들어가는 레포는 CI의 계약 검사에서 막힌다
   - 붙임 줄에 잇는다: BE phase가 계약 파일을 다시 커밋했으면, 검증 세션은 실제 환경 step에서 FE 생성 타입도 다시 만들어 본다. 달라졌으면 실패로 보고 수정 step(생성 타입 다시 만들기)을 붙임 phase에 더한다
3. `review.md` 「수용 조건 대조」 행: 붙임 phase가 맡은 수용 조건은 테스트가 없어(실제 환경 step은 `tdd: false`) 「맡는 쪽이 이 세션 몫인데 테스트가 없는 번호는 🟡」에 늘 걸린다
   - 그 문장 뒤에 한 마디: 실제 환경 step이 맡은 번호는 테스트 위치 칸에 그 step의 `summary`(돌린 명령과 출력)를 적고, 🟡로 세지 않는다
   - `plan.md` 붙임 줄에도 한 마디: 붙임 phase가 맡은 수용 조건의 증거는 실제 환경 step의 `summary`다(`review.md` 「수용 조건 대조」)

고치지 않는 것

- 이 목록 밖의 줄. 고치다 다른 곳이 걸리면 넓히지 않고 끝 메시지에 적는다
- 세 줄이 다른 줄과 부딪치면 넣지 말고 알린다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. 이 레포에는 타입 검사 · 빌드 명령이 없다)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조: `docs/plans/wkt-2026-12-24/ARCHITECTURE.md`의 「경계와 의존 방향」 · 「불변 규칙」.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/wkt-session/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).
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
