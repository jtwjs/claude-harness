# Step 7: hook-scenes

## 읽어야 할 파일

- CLAUDE.md
- 하네스 레포 scripts/hook-scenes.py (머리글 · 장면 표 · 준비 함수)
- phases/wkt-hooks/index.json 의 step 2 ~ 4 `summary`

## 의도

- 채우는 수용 조건: 없음. 이 PR이 고친 훅 셋의 대표 동작을 장면 표에 잠근다(지휘, 2026-12-24). 이 레포는 테스트 파일을 두지 않고, 고친 훅의 동작은 이 한 스크립트의 표로 잠근다(그 파일의 머리글). 기대 값과 준비 함수는 검증 세션이 쓴다
- 검증 세션이 돈다. 구현 세션에 넘기지 않는다. step 6보다 먼저 돈다

## 작업

- 훅마다 「막아야 하는 것」과 「통과해야 하는 것」의 대표만 둔다. 다 옮기지 않는다
- 꼭 넣을 것: `--`는 안이고 `-` 하나는 밖 · 예외 둘(작업 임시 폴더 · stash의 list와 show)과 그 옆의 빼면 안 되는 꼴 · 변수에 담은 경로 · 압축 앞에 읽은 것은 안 셈 · 부모가 읽었으면 서브에이전트도 통과 · 기록을 못 읽으면 통과 · 공유 파일 커밋의 막힘과 통과(병합 중 포함)
- 있던 장면 하나(`sweep-block-other-worktree-commit-am`)는 안 폴더가 좁아져 기대가 바뀐다. 통째 담기 훅은 통과하고 가드가 막는 것으로 고친다
- 전체 검사 시간이 얼마나 느는지 전후를 재서 `summary`에 적는다
- 플러그인 파일은 고치지 않는다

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
