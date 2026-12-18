# Step 2: same-commit-record

## 읽어야 할 파일

- CLAUDE.md, docs/tsh-2026-12-18/{PRD,ARCHITECTURE,ADR}.md, docs/tsh-2026-12-18/DESIGN-DOC.md 「8. 상황별 동작」(판정 스크립트 표) · 「10. 상세 설계」 · 「11. 공통 관심사」
- `plugins/claude-harness/skills/sdd/scripts/tests_pass.py` — 고칠 파일
- `plugins/claude-harness/scripts/local_verify.py` — 같은 레포의 비슷한 스크립트(트리 깨끗함 확인 꼴 `git status --porcelain --untracked-files=all`). 이 파일은 고치지 않는다
- `hooks/tests/test_sdd_checks.py` 「TestsPassTest」 — 이 step의 테스트(검증 세션이 커밋한다, 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-4 · AC-5 · AC-6 — 같은 커밋 두 번째 판정이 테스트를 다시 돌리지 않되, 실패를 통과로 바꾸지 않는다(ADR-070 결정 5 · 6)

## 작업

- `tests_pass.py`
  - 기록 파일 경로: 레포 루트에서 `git rev-parse --git-path claude-harness/tests-pass.json`(worktree마다 따로). 상대 경로가 나오면 레포 루트 기준으로 푼다. 폴더가 없으면 쓸 때 만든다
  - 기록 꼴: `{"head": "<머리 sha>", "cmds": [["<폴더>", "<{since}를 넣은 뒤 명령>"], …], "at": "<ISO 시각>"}`. 마지막 통과 하나만 둔다(덮어쓴다)
  - 판정 앞: 트리가 깨끗하고(`git status --porcelain --untracked-files=all` 출력 없음) 기록의 `head` · `cmds`가 지금과 같으면, 명령을 부르지 않고 `테스트 통과: 이미 통과 — 커밋 <sha 앞 7자> · <at>에 같은 명령이 통과했다` 한 줄을 내고 종료 0
  - 기록 파일이 없거나 JSON이 아니거나 꼴이 다르면 기록 없음으로 본다(예외로 끝나지 않는다)
  - 판정 뒤: 모든 명령이 통과했고, 판정 앞과 뒤 모두 트리가 깨끗하고 머리 커밋이 그대로면 기록을 쓴다. 쓰기에 실패하면 stderr에 경고 한 줄을 내고 종료 코드는 판정 그대로(0)
  - 하나라도 실패하면 기록을 쓰지 않는다(옛 기록을 지울 필요는 없다 — 머리 · 명령이 다르면 어차피 안 맞는다)
  - 모듈 docstring에 이 동작과 「다시 돌리려면 기록 파일을 지운다」 · 근거 `하네스 레포 ADR-070`을 더한다
- CRITICAL: 플러그인 스크립트는 개발 쪽 파일(`hooks/` · `scripts/`)을 불러오지 않는다(레포 `CLAUDE.md` 「구조」). 표준 라이브러리만 쓴다
- 인자는 지금처럼 받지 않는다(새 옵션을 만들지 않는다)

## Acceptance Criteria

- `verify."$step".test` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: 해당 없음: 기록이 없을 때는 기존 테스트 전부가 첫 판정으로 덮는다
  - 비정상 입력: 해당 없음: 깨진 기록은 「기록 없음」이라 판정이 돌 뿐, 통과로 바뀌는 길이 없다
  - 실패 경로: `test_failed_judgment_not_recorded`
  - 상태 전이: `test_dirty_tree_runs_again` · `test_new_commit_runs_again`
  - 동시성: 해당 없음: 같은 커밋 · 깨끗한 트리면 worktree가 달라도 내용이 같고, 기록은 worktree마다 따로다
- 본 동작: `test_same_commit_second_pass_skips`

## 검증 절차

1. 검증 세션이 판정 스크립트 둘을 돈다. 구현 세션은 테스트를 돌리지 않는다.
2. 아키텍처 대조 — 플러그인 파일 하나만 바뀐다. 개발 쪽 파일을 불러오지 않는다.
3. 결과는 검증 세션이 `phases/tsh/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다.
