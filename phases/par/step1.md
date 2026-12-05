# Step 1: tracks-same-track-overlap

## 읽어야 할 파일

- CLAUDE.md, docs/par-2026-12-06/{PRD,ARCHITECTURE,ADR}.md (ADR-038 결정 3)
- `plugins/claude-harness/skills/conductor/scripts/tracks_status.py` — `track_for`(:82) · `overlaps`(:141) · `collect`(:155, `touched` 채우는 곳 :175-176) · 겹침을 쓰는 `compact_line` · `print_table`
- `hooks/test.sh` 케이스 2-g(:273-302) — 이 step 테스트가 2-g 끝에 더해진다(검증 세션이 이미 커밋함). 옛 겹침 단언(:286 두 트랙 `shared.txt`)은 그대로 통과해야 한다

## 의도

- 채우는 수용 조건: AC-3 — phase마다 worktree를 두면 같은 트랙의 worktree들이 설계서 · 계획 파일을 같이 바꾼 것으로 보여 지휘 현황이 거짓 겹침을 낸다

## 작업

- `tracks_status.py`의 겹침 계산만 바꾼다. 같은 트랙(`track_for`가 같은 값을 낸 worktree들) 안에서만 겹친 파일은 세지 않는다. 다른 트랙끼리 겹친 파일은 지금처럼 센다
- 트랙을 못 찾은 worktree(트랙 칸 `-`)는 지금처럼 서로 다른 것으로 센다(빈 트랙끼리 묶지 않는다)
- 출력 꼴은 바꾸지 않는다: 겹침 줄은 지금처럼 `` - `<파일>` — <worktree 이름>, <worktree 이름> `` 이고, 이름 목록에는 그 파일을 바꾼 worktree를 다 적는다(같은 트랙 것도 포함)
- 한 가지 방법: `touched`를 `{worktree 이름: 파일 집합}`에 더해 `{worktree 이름: 트랙}`을 같이 넘기고, `overlaps`가 한 파일을 바꾼 worktree들의 트랙이 둘 이상(빈 트랙은 worktree마다 따로)일 때만 낸다. 시그니처는 자유이나 `overlaps` 결과 꼴 `[(파일, [worktree…])]`은 지킨다(`compact_line` · `print_table`이 쓴다)
- docstring 「겹침」 줄(:10)에 「같은 트랙의 worktree끼리는 세지 않는다(하네스 레포 ADR-038)」를 더한다

## Acceptance Criteria

- `verify.test` 통과 — 검증 세션이 판정한다(`$step.test` = `bash hooks/test.sh --since {since}`)
- 엣지 5축:
  - 빈 값·경계: `겹침: 같은 트랙 worktree끼리는 세지 않음`
  - 비정상 입력: 해당 없음: 입력은 git worktree 목록이라 사용자 입력이 없다
  - 실패 경로: `겹침: 다른 트랙끼리는 같은 트랙 worktree가 있어도 셈`
  - 상태 전이: 해당 없음: 상태를 저장하지 않는 읽기 전용 스크립트다
  - 동시성: 해당 없음: 한 번 읽고 끝난다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. 타입 검사 · 린트 · 빌드는 돌려도 된다(`python3 -m py_compile`).
2. 아키텍처 체크리스트 대조 — `docs/par-2026-12-06/ARCHITECTURE.md` 불변 규칙.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/par/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
