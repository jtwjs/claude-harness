# Step 10: review-fix-untracked

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/skills/conductor/scripts/tracks_status.py (통째로)

## 의도

- 검증 리뷰 1회차의 경고 하나(572083f-1)를 고친다. 잃는 것이라 고친다
- 정함: 트랙 · 2026-12-24
- `tdd: false`: 이 레포는 테스트를 두지 않는다(ADR-072). 검증 세션이 장면으로 돌려 확인한다

## 작업

1. 현황이 워크트리의 「안 올린 변경」을 세는 `git status --porcelain` 호출이 사용자 git 설정(`status.showUntrackedFiles=no`)을 따른다. 그 설정인 레포에서는 추적하지 않는 새 파일이 남은 phase 워크트리가 「안 올린 변경이 없다」며 지울 목록에 나오고, `git worktree remove`도 같은 설정을 따라 거절하지 않아 그 파일이 사라진다. 그 호출에 `--untracked-files=normal`을 적어 설정에 흔들리지 않게 한다
2. 같은 파일에서 지울 조건이나 「안 올린 변경」에 쓰이는 다른 `git status` 호출이 있으면 같은 설정에 흔들리는지 보고, 흔들리면 같이 고친다. 없으면 「없음」으로 적는다
- 이 한 가지 밖은 고치지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. 이 레포에는 타입 검사 · 빌드 명령이 없다)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조: `docs/plans/wkt-2026-12-24/ARCHITECTURE.md`의 「경계와 의존 방향」 · 「불변 규칙」.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/wkt-scripts/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).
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
