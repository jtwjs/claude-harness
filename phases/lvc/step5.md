# Step 5: review-fix-false-pass

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/lvc-2026-12-06/{DESIGN-DOC,PRD,ARCHITECTURE,ADR}.md` (ADR-039 결정 1 · 2)
- `plugins/claude-harness/scripts/local_verify.py` (이 step에서 고친다)
- `hooks/tests/plugin-local-verify.sh` 맨 끝 세 케이스 (리뷰 뒤 검증 세션이 더해 커밋했다. 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-1 · AC-3 · AC-4의 빈틈(리뷰 🟡-1 · 🟢 지킬 것 ①). 둘 다 「검증하지 않은 것에 `local-test` 성공이 붙는」 경로라 머지 가드를 거짓으로 통과시킨다
- 재현(검증 세션 확인함): ① verify가 `lint` + `$step.test`만 있고 `test`가 없는데 기준 브랜치를 못 구하면, test가 목록에서 빠지고 lint만 돌아 종료 0 · 상태 1번 ② git 설정 `status.showUntrackedFiles=no`면 커밋 안 된 새 파일이 있어도 명령이 돌고 종료 0 · 상태 1번

## 작업

### `plugins/claude-harness/scripts/local_verify.py`

1. 명령 목록을 만들 때, 앱의 `$step.test`가 빈 문자열이 아닌데 시작점이 없어 쓸 수 없고 그 앱의 `test`도 비었으면 「검증할 test가 없다 — $step.test 는 브랜치 시작점이 있어야 돈다」로 종료 1(gh를 부르지 않는다). `$step.test`가 없는 앱의 동작(lint만 있는 앱 등)은 바꾸지 않는다
2. `git status --porcelain` 두 곳(처음 확인 · 검증 뒤 확인)을 `git status --porcelain --untracked-files=all`로 바꾼다. 사용자 git 설정이 새 파일을 숨겨도 센다
3. 다른 줄은 바꾸지 않는다(상태 설명 글자 포함)

고정할 규칙: ADR-039 결정 1(실패 · 변경 남음이면 gh를 부르지 않는다). 트랙 결정(ADR-026): 1은 「`$step.test`를 적었는데 못 쓴 경우」만 막는다. lint만 있는 레포까지 막으면 사용자가 정한 「lint · test」 범위 밖 판단이 된다

## Acceptance Criteria

- `bash hooks/test.sh --since <테스트 커밋 sha>` 통과(검증 세션이 판정한다)
- 엣지 5축(테스트 이름은 아래 그대로):
  - 빈 값·경계: `plugin_lv_step_only_no_base_no_status`
  - 비정상 입력: `plugin_lv_untracked_hidden_no_run`
  - 실패 경로: 해당 없음: 위 두 케이스가 실패 쪽이다
  - 상태 전이: `plugin_lv_tree_changed_no_status` (지금 코드도 통과한다. 리뷰가 찾은 테스트 빈틈을 메운 것이다)
  - 동시성: 해당 없음

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트를 돌리지 않는다. `python3 -m py_compile`은 돌려도 된다.
2. 결과는 검증 세션이 판정 스크립트 뒤 `phases/lvc/index.json`의 해당 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · **테스트 파일 수정** 금지.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다.
