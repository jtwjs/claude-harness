# Step 9: review-fix-branch-rule

## 읽어야 할 파일

- CLAUDE.md, docs/par-2026-12-06/{PRD,ARCHITECTURE,ADR}.md (ADR-038 결정 3 · 7이 리뷰 1회차 뒤 바뀌었다)
- `plugins/claude-harness/skills/conductor/scripts/tracks_status.py` — `overlaps`(step 1 · 7에서 고침) · `collect`의 `touched`(진행 중 worktree만 담는다, :175 근처)
- `hooks/test.sh` 케이스 2-g 끝 tr3 · tr4 — 검증 세션이 이 step 테스트로 고쳐 커밋했다. tr3의 옛 단언(같은 트랙 `feature/par-x` · `feature/par-y`를 묶음)은 새 규칙과 맞지 않아 바뀌었다
- `plugins/claude-harness/skills/sdd/SKILL.md` 「병렬 갈래」 머리 문단(:45)
- `plugins/claude-harness/templates/.claude/references/tracks.md` :26

## 의도

- 채우는 수용 조건: AC-3 · AC-1 — 리뷰 1회차 🟡 · 🟢 고침
  - 겹침 제외가 「같은 트랙」이라 트랙 표가 있는 레포에서 같은 트랙의 별개 PR(`feature/fe-login` · `feature/fe-cart`) 겹침까지 숨겼다(이 PR이 만든 회귀). 끝난 worktree(`feature/auth`)가 남아 있으면 그 밑 별개 작업(`feature/auth-login` · `feature/auth-sso`)도 숨겼다
  - 동시 구현 세션 상한 값이 설치본 글에 없어 대상 레포에서 따를 수 없다(마켓플레이스는 `plugins/claude-harness/`만 깐다)

## 작업

- `tracks_status.py` `overlaps`: 트랙 이름으로 묶지 않는다. 브랜치로만 묶는다 — 겹침 대상 worktree(`by_track`에 든 것 = 진행 중) 각각의 브랜치에 대해, 겹침 대상 브랜치 중 그 브랜치와 같거나 그 브랜치가 `<그것>-`로 시작하는 것 가운데 가장 짧은 것을 열쇠로 한다. 열쇠가 둘 이상 다른 worktree들이 바꾼 파일만 겹침으로 낸다. 트랙 표 유무와 상관없다. 기준 · 끝난 worktree(겹침 대상 밖)는 열쇠가 되지 않는다. `(detached)`는 worktree마다 따로 센다. 브랜치는 rows의 브랜치 칸(`r[4]`)에서 worktree 이름(`r[3]`)으로 찾는다
- 출력 꼴 · `overlaps` 결과 꼴 `[(파일, [worktree…])]`은 그대로다
- 모듈 docstring 겹침 줄과 `overlaps` docstring을 새 규칙으로 고친다(「phase worktree(`<트랙 브랜치>-<phase>`)는 그 트랙 worktree와 겹침으로 세지 않는다. 같은 트랙이라도 별개 PR끼리는 센다. 하네스 레포 ADR-038」)
- `sdd/SKILL.md` 병렬 갈래 머리 문단: 상한을 값으로 적는다 — 「한 검증 세션이 동시에 여는 구현 세션은 2개까지다(시험값, 하네스 레포 ADR-038 결정 7). 셋째 phase는 먼저 끝난 phase를 합친 뒤 연다」
- `templates/.claude/references/tracks.md` :26 「같은 worktree에서 차례로 돈다」 뒤에 「동시에 도는 phase가 둘 이상이면 검증 세션이 phase마다 worktree를 따로 만든다(`sdd` 나눔 모드 「병렬 갈래」, 하네스 레포 ADR-038)」

## Acceptance Criteria

- `verify.test` 통과 — 검증 세션이 판정한다(`$step.test`)
- 엣지 5축:
  - 빈 값·경계: `겹침: phase 브랜치는 트랙 브랜치와 겹침으로 세지 않음`
  - 비정상 입력: 해당 없음: 입력은 git worktree 목록이다
  - 실패 경로: `겹침: 같은 트랙이라도 별개 PR끼리는 셈` · `겹침: 끝난 worktree 브랜치로는 묶지 않음`
  - 상태 전이: 해당 없음: 읽기 전용 스크립트다
  - 동시성: 해당 없음: 한 번 읽고 끝난다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. `python3 -m py_compile`은 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/par-2026-12-06/ARCHITECTURE.md` 불변 규칙.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/par/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
