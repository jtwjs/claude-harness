# Step 4: studio-board-and-metrics

## 읽어야 할 파일

- CLAUDE.md, docs/rot-2026-12-19/{PRD,ARCHITECTURE,ADR}.md (ADR-074), DESIGN-DOC.md 「10. 상세 설계」
- 작업 폴더는 harness-studio worktree다(검증 세션이 넘김 메시지에 경로를 준다). 이 레포 파일은 읽기만 한다
- harness-studio `seat/seat.py` 2440-2507줄(`branch_phase_names` · `track_phase`) · 693줄(`sidebar_step`) · `README.md` 「검증」
- 이 레포 커밋 `17758c53`의 `BACKLOG.md` · `.claude/observations.md`(`git show 17758c53:BACKLOG.md`) — 옮길 행의 원문

## 의도

- 채우는 수용 조건: AC-6 · AC-8 — 마무리 중인 트랙이 「설계 중」으로 보이지 않고, 지표 후보 행이 빠지지 않는다

## 작업

- 커밋 1: `seat/seat.py` `track_phase`
  - 읽을 묶음이 하나도 없을 때(바뀐 묶음이 없음 · 바뀐 묶음이 있지만 파일이 하나도 없음)만 새 판정을 본다: 갈라진 지점(`merge-base HEAD origin/HEAD`)부터 HEAD까지의 커밋에서 같은 `phases/<묶음>/index.json`이 추가됐고 지금 HEAD에 없으면 글을 「마무리」로 한다
  - 추가된 파일은 `git log --diff-filter=A --name-only --no-renames -z`로 찾는다. `-z` 출력에는 커밋 경계가 섞이니 `--format=`로 머리 글을 비운다. 기준 브랜치에 원래 있던 묶음을 지우기만 한 브랜치는 「마무리」가 아니다
  - git이 실패하면 지금 글(「설계 중」 · 「단계 ?」)을 그대로 쓴다. `--no-optional-locks`를 지킨다
  - 파일이 있는데 읽지 못한 경우와 읽을 묶음이 있는 경우는 지금과 똑같다. 함수 설명에 한 줄을 더한다
- 커밋 2: `docs/metric-candidates.md`를 새로 쓴다. 머리 두 줄(무엇인가 · 하네스 레포 ADR-074에서 옮김)과 표 하나 `| 후보 | 무엇을 세나 | 지금 값 | 옮겨 온 곳 |`. 행 9개: `BACKLOG.md` 7행 + `observations.md` 2행(메시지 보류 · 만료 3회, 위험 명령 훅 오탐 2회). 원문의 조건과 횟수 · 날짜를 빠뜨리지 않는다. 안 잰 값은 「미측정」으로 적는다. 사람 이름 · 개인 경로는 쓰지 않는다

## Acceptance Criteria

- `verify.test`(`bash scripts/syntax-check.sh`) 통과. 검증 세션이 판정한다
- 이 step은 `tdd: false`다. 사유: 이 레포는 테스트를 두지 않는다(ADR-072). 수용 조건은 step 5에서 검증 세션이 실제로 돌린다
- harness-studio README 「검증」의 파이썬 구문 검사가 통과한다(검증 세션이 돌린다)

## 검증 절차

1. 검증 세션이 판정 스크립트 둘을 돈다. 구현 세션은 판정 스크립트와 `verify.test`를 돌리지 않는다
2. ARCHITECTURE 「불변 규칙」과 대조한다
3. 결과는 검증 세션이 `phases/rot/index.json`에 적는다

## 금지사항

- `phases/rot/` · `.claude/` · `CLAUDE.md` · `docs/rot-2026-12-19/`를 고치지 않는다. 커밋은 경로를 지정한다(`git commit -am` 금지)
- 진짜 데이터 폴더(`~/.claude/harness-data/`)를 읽거나 쓰지 않는다. 돌려 볼 때는 `CLAUDE_HARNESS_DATA`를 임시 폴더로 준다
- hook 우회(`--no-verify`) · 요청 범위 밖 수정 금지. push하지 않는다
- 레포에 사람 이름 · 홈 절대 경로 · 회사 식별자를 쓰지 않는다
