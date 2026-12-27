# Step 3: helper-scripts

`P/`는 `plugins/claude-harness/`다.

## 읽어야 할 파일

- CLAUDE.md · `.claude/rules/non-obvious-patterns.md`
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-pr-fold-2026-12-27/PRD.md: 「무엇을」 · 「수용 조건」의 AC-16 · 「상황별 동작」의 「머지 뒤 점검을 돌린다」 행
- docs/plans/plugin-pr-fold-2026-12-27/ARCHITECTURE.md: 「코드 지도」의 아래 세 파일 · 「상세 설계」의 「혼자 도는 세션의 메시지」 · 「커밋 메시지」
- `P/scripts/catalog_card.py`: 머리 글 · `to` · `main`
- `P/skills/conductor/scripts/merge_checks.py`: `_rules` · `pr_checks`
- `P/skills/harness-doctor/scripts/doctor.py`: `left_plans`

## 의도

- 채우는 수용 조건: AC-16. 혼자 도는 세션이 보낼 곳을 알고, 없앤 칸을 읽던 코드가 남지 않는다

## 작업

셋 다 명령 층이다. 커밋은 파일마다 나눈다.

1. `catalog_card.py`: `to --no-card`를 더한다. 카드를 읽지 않고 `secondBrain.session`을 한 줄로 낸다. `skipRepos`는 보지 않는다. 설정이 없거나 칸이 틀렸을 때의 까닭과 종료 1은 `to <파일>`과 같다. 설정을 읽는 부분은 둘이 같이 쓴다. `to <파일>`의 동작은 바꾸지 않는다. 머리 글과 `USAGE`를 맞춘다
2. `merge_checks.py`: `_rules`와 `pr_checks` 끝의 규칙 후보 줄을 지운다. `gh pr view`의 `--json`에서 안 쓰게 된 `body`와, 안 쓰게 된 import도 지운다. `track_ledger.py` 머리 글에 머지 뒤 점검이 후보를 센다는 말이 있으면 지운다
3. `doctor.py` `left_plans`: 남은 폴더가 있을 때 열린 PR마다 `gh pr view <번호> --json commits`로 커밋 메시지(제목 · 본문)도 받아 `said`에 넣는다. 목록 명령에 `commits`를 넣지 않는다(한 번에 받으면 한도를 넘는다). 본문과 파일로 이미 이어진 폴더뿐이면 부르지 않는다. 한 PR이라도 못 읽으면 `Unknown`이고 까닭을 낸다. 지금의 「못 읽음」 꼴을 따른다
4. `P/skills/conductor/scripts/rule_candidates.py`: `--folder`에 레포의 하위 폴더를 받으면 위로 올라가며 `.git`이 있는 폴더를 찾아 그 폴더의 `.claude/observations.md`를 읽는다. `.git`은 파일일 수도 있다(워크트리). 끝까지 없으면 받은 폴더를 그대로 쓴다. 지금은 후보가 있어도 「자리 없음」 · 종료 0이 나온다. 머리 글의 「레포의 맨 위 폴더를 준다」를 맞춘다. 커밋은 따로 한다

예상 냄새: 없음: 이 레포에는 냄새 목록이 없다

## Acceptance Criteria

- AC-16: `skipRepos`에 든 레포의 카드는 `to <파일>`이 「모으지 않는 레포」로 종료 1이고, `to --no-card`는 세션 이름과 종료 0이다. `secondBrain.session`이 없으면 종료 1이다
- 하위 폴더 · 하위의 하위 폴더 · `.git`이 파일인 레포 · 레포가 아닌 폴더로 `--folder`를 돌린다. 앞의 셋은 맨 위 폴더의 후보가 나온다
- `grep -rn '_rules\b' plugins/claude-harness/skills/conductor/scripts/merge_checks.py` 0줄
- `left_plans`를 가짜 `gh`로 돌린다: 커밋 메시지에만 폴더 이름이 있으면 이어짐 · 어디에도 없으면 알림 · `gh pr view`가 실패하면 확인 못 함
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
