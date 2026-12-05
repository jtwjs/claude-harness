# Step 7: tracks-branch-prefix

## 읽어야 할 파일

- CLAUDE.md, docs/par-2026-12-06/{PRD,ARCHITECTURE,ADR}.md (ADR-038 결정 2 · 3 — phase 브랜치 이름이 `<트랙 브랜치>-<phase>`로 바뀌었다)
- `plugins/claude-harness/skills/conductor/scripts/tracks_status.py` — step 1에서 고친 `overlaps(by_track, rows)` · `track_for`(:82)
- `hooks/test.sh` 케이스 2-g 끝 — 이 step 테스트(트랙 표 없는 레포 `tr4`)가 더해졌다(검증 세션이 커밋함). step 1 테스트(`tr3`)는 그대로 통과해야 한다
- `plugins/claude-harness/skills/sdd/SKILL.md` 「병렬 갈래」 2번 · 예(:48 · :56)
- `plugins/claude-harness/skills/conductor/references/session-end.md` 5번(:11)
- `docs/glossary.md` 「phase worktree」 행

## 의도

- 채우는 수용 조건: AC-3 — 실제 환경 step에서 트랙 표(`.claude/references/tracks.md`)가 없는 레포는 worktree마다 트랙이 `-`라 같은 트랙 worktree가 겹침 32건으로 떴다(이 레포에서 재현). 트랙 표가 없어도 같은 트랙을 묶어야 AC-3이 선다

## 작업

- `tracks_status.py` 겹침 계산: 트랙을 못 찾은 worktree(트랙 `-`)는 브랜치로 묶는다. 규칙: 두 브랜치 중 하나가 다른 하나와 같거나, 다른 하나 + `-`로 시작하면 같은 트랙이다(예: `feature/zed`와 `feature/zed-ph`는 같은 트랙, `feature/zed`와 `feature/zedx`는 다른 트랙). 묶음의 열쇠는 그 묶음에서 가장 짧은 브랜치로 한다. 브랜치가 `(detached)`면 묶지 않고 worktree마다 따로 센다. 트랙을 찾은 worktree는 step 1 그대로 트랙으로 묶는다
- 출력 꼴 · `overlaps` 결과 꼴 `[(파일, [worktree…])]`은 그대로다. 브랜치는 rows의 브랜치 칸(`r[4]`)에서 읽는다
- docstring 겹침 줄에 「트랙 표에 없으면 브랜치 앞부분으로 묶는다」를 덧붙인다
- `sdd/SKILL.md` 병렬 갈래 2번과 예: phase 브랜치 이름 `feature/<트랙>-<phase>`를 `<트랙 브랜치>-<phase>`로(트랙 브랜치 이름 뒤에 `-<phase>`). 예의 두 브랜치도 `<트랙 브랜치>-cp-name-create` · `<트랙 브랜치>-cp-tag-create`로. 이유 한 구절: 지휘 현황이 트랙 표 없는 레포에서도 같은 트랙으로 묶게
- `session-end.md` 5번의 `feature/<트랙>-<phase>`도 `<트랙 브랜치>-<phase>`로
- `docs/glossary.md` 「phase worktree」 행의 브랜치 꼴도 같게
- 고친 뒤 이 grep 출력을 끝 메시지에 붙인다: `grep -rn "feature/<트랙>-<phase>" plugins docs/glossary.md`(0줄이어야 한다)

## Acceptance Criteria

- `verify.test` 통과 — 검증 세션이 판정한다(`$step.test`)
- 엣지 5축:
  - 빈 값·경계: `겹침: 트랙 표가 없어도 phase 브랜치는 트랙 브랜치와 같은 트랙`
  - 비정상 입력: 해당 없음: 입력은 git worktree 목록이다
  - 실패 경로: `겹침: 트랙 표가 없을 때 앞부분만 같은 다른 브랜치끼리는 셈`
  - 상태 전이: 해당 없음: 읽기 전용 스크립트다
  - 동시성: 해당 없음: 한 번 읽고 끝난다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. `python3 -m py_compile`은 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/par-2026-12-06/ARCHITECTURE.md` 불변 규칙.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/par/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다. `docs/par-2026-12-06/`은 검증 세션이 이미 고쳤다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
