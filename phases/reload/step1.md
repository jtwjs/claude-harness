# Step 1: shared-transcript-reads

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/reload-2026-12-24/PRD.md: 「무엇을」 · 「수용 조건」의 AC-20 · AC-21
- docs/plans/reload-2026-12-24/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-5 · R-6 · 「코드 지도」의 `transcript_reads.py` · `worktree_read_first.py` · 「상세 설계」의 「같이 쓰는 판정 (`transcript_reads.py`)」
- docs/hook-authoring.md (통째로)
- plugins/claude-harness/hooks/lib/worktree_read_first.py · plugins/claude-harness/hooks/worktree-read-first.sh (지금 판정과 머리 주석)
- plugins/claude-harness/hooks/lib/shared_commit.py 의 `commands_only` (줄 끝 주석 떼기. 그대로 불러 쓴다)

## 의도

- 채우는 수용 조건: AC-20 · AC-21 — 판정 함수를 두 훅이 같이 쓰게 나누고, `worktree-read-first`가 줄 끝 주석과 대화 줄 종류를 바르게 본다
- tdd: false — 이 레포에는 테스트가 없다(ADR-072). 확인은 검증 세션이 먼저 커밋한 장면(`scripts/hook-scenes.py`)의 실행 출력으로 한다.

## 작업

- 새 파일 `plugins/claude-harness/hooks/lib/transcript_reads.py`: `lines_backward(f)` · `rows_backward(path)` · `whole(tool_input, pattern)` · `reads(path, pattern)`. 계약은 ARCHITECTURE 「같이 쓰는 판정」 그대로다. 다시 읽기 상수 `RETRIES` · `WAIT` · `BLOCK`도 여기로 옮긴다
- `worktree_read_first.py`: `lines_backward` · `whole` · `items` · `scan`을 지우고 `transcript_reads`를 불러 쓴다. `unread`의 다시 읽기 흐름(크기가 같으면 다시 읽지 않는다 · 못 열면 False)은 그대로 둔다. `opens_worktree`는 명령에 `shared_commit.commands_only`를 먼저 건 뒤 지금처럼 판정한다
- 바뀌는 동작은 둘뿐이다(R-6): 줄 끝 주석 안의 글자를 명령으로 세지 않는다 · 종류가 `assistant` · `user` · `system`이 아닌 줄의 도구 호출을 세지 않는다. 막힘 글 · 종료 코드 · 훅 기록 결과는 글자까지 그대로다
- `worktree-read-first.sh`의 머리 주석 「오탐 방지」 줄에 줄 끝 주석을 한 구절 잇는다. 다른 줄은 고치지 않는다
- 가린 샘플(대화 기록 한 줄씩. 값 · 경로는 가짜다):
  - 압축 줄: `{"type":"system","subtype":"compact_boundary","compactMetadata":{"trigger":"auto"}}`
  - 읽기 호출: `{"type":"assistant","message":{"role":"assistant","content":[{"type":"tool_use","id":"t1","name":"Read","input":{"file_path":"/x/plugins/cache/m/claude-harness/0.1.0/skills/sdd/references/review.md"}}]}}`
  - 읽기 결과: `{"type":"user","message":{"role":"user","content":[{"type":"tool_result","tool_use_id":"t1","content":"..."}]}}` (실패면 `"is_error":true`가 있다)
  - 단계 줄: `{"type":"assistant","message":{"role":"assistant","content":[{"type":"text","text":"단계 시작: 리뷰 · x"}]}}`
  - 첫 입력: `{"type":"user","message":{"role":"user","content":"/x/brief.md를 읽고 세션 역할: 구현으로 실행"}}` (content가 글자이거나 `[{"type":"text","text":…}]` 목록이다)
  - 세지 않는 줄: `{"type":"api-request-blob","message":{"role":"assistant","content":[…tool_use…]}}` · `"isSidechain":true`가 있는 줄
  - 훅 입력: `{"tool_name":"Edit","tool_input":{"file_path":"/r/a.py"},"cwd":"/r","session_id":"s-0001","transcript_path":"/t/s.jsonl"}` · 서브에이전트면 `"agent_id":"a1","agent_type":"general-purpose"`가 더 있다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `python3 scripts/hook-scenes.py` 종료 0 — 검증 세션이 돌린다. 지금 있는 `wrf-` 장면 24개가 그대로 통과하고, 검증 세션이 더한 주석 장면과 줄 종류 장면이 통과한다
- `grep -c "def scan\|def lines_backward" plugins/claude-harness/hooks/lib/worktree_read_first.py` 가 0

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `scripts/hook-scenes.py`와 판정 스크립트를 돌리지 않는다. `bash scripts/syntax-check.sh`는 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/plans/reload-2026-12-24/ARCHITECTURE.md`의 「경계·의존 방향」과 「불변 규칙」.
3. 결과는 검증 세션이 `phases/reload/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지. 이 레포에서 테스트 파일에 해당하는 것은 `scripts/hook-scenes.py`다. 구현 세션은 이 파일을 고치지 않는다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 커밋하기 전에 더한 줄에 사람 이름 · 개인 컴퓨터의 실제 경로가 없는지 본다. 이 레포는 공개돼 있다.
