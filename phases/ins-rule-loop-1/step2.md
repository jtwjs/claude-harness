# Step 2: rule-log-fields

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/ins-rule-loop-2026-12-22/PRD.md: 「무엇을」 · 「수용 조건」의 AC-3 · AC-4 · AC-5 · AC-13 · AC-18 · 「상황별 동작」
- docs/plans/ins-rule-loop-2026-12-22/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-3 · R-8 · 「코드 지도」의 이 step 파일 · 「상세 설계」의 「기록 훅(`rule_log.py`의 `judge`)」 · 「공통 관심사」
- docs/plans/ins-rule-loop-2026-12-22/ADR.md: ADR-096 판정 줄에 더하는 칸
- 바꿀 파일: plugins/claude-harness/hooks/lib/rule_log.py
- 훅을 고치는 step이면 docs/hook-authoring.md

## 의도

- 채우는 수용 조건: AC-3 · AC-4 · AC-5 · AC-13 · AC-18 — 판정 줄마다 부른 번호 · 브랜치 · 몇 번째가 남는다
- tdd: false. 사유: 이 레포는 테스트를 두지 않는다(ADR-072). 확인은 아래 명령을 실제로 돌린 출력이다

## 작업

- `judge()`가 부른 글(`asked`)에서 `^\s*NTH:\s*([12])\s*$`를 읽어, 맞으면 모든 줄에 `nth`(숫자 1이나 2)를 쓴다. 줄이 없거나 꼴이 안 맞으면 칸을 쓰지 않는다
- `Repo`에 브랜치를 읽는 일을 더한다: `git symbolic-ref --short -q HEAD`. 답이 `[A-Za-z0-9._/-]{1,200}` 전체에 맞을 때만 모든 줄에 `branch`를 쓴다. 실패 · 빈 답 · 꼴이 안 맞으면 칸을 쓰지 않는다. git 호출은 `Repo._git`으로 해서 지금 있는 시간 제한을 따른다
- `call`은 `agent_id`가 있으면 첫 줄만이 아니라 모든 줄에 쓴다. `tokens`는 지금처럼 첫 줄에만 쓴다
- 거절 · 실림 · 신호 줄(`deny` · `loaded` · `signal`)에는 새 칸을 쓰지 않는다. `base()`의 칸을 빼거나 뜻을 바꾸지 않는다
- 압축 뒤 다시 싣는 글의 판정 문장(지금 글: 「계획 승인 앞에 한 번, 마지막 구현 step 뒤 리뷰 앞에 한 번 `rule-judge`를 부른다」)을 이렇게 바꾼다: 「계획 승인 앞에 한 번, 마지막 구현 step 뒤 리뷰 앞에 한 번 `rule-judge`를 부른다. 구현 판정에 어김이 있었으면 고친 규칙만 리뷰 끝에 한 번 더 부른다」
- 파일 머리 주석의 판정 줄 칸 설명이 있으면 새 칸 셋을 더한다
- 가린 샘플(훅 입력, stdin JSON): `{"agent_type": "claude-harness:rule-judge", "agent_id": "agent-abc123", "session_id": "sess-1", "cwd": "<임시 레포>", "agent_transcript_path": "<임시 폴더>/t.jsonl", "last_assistant_message": "RULE-JUDGE 구현 규칙=1\n어김 | a-rule | src/a.ts:1 | 까닭"}`. `t.jsonl`의 첫 줄: `{"message": {"role": "user", "content": "AT: 구현\nNTH: 2\nRULES: a-rule\nROOT: <임시 레포>"}}`. 보고 글을 어디서 읽는지는 `hooks/lib/review_status.py`의 `report_text`를 따른다
- 걸리는 규칙 id: 없음(규칙 목록 스크립트로 확인함)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. 이 레포의 `verify`는 이것 하나다)
- `CLAUDE_HARNESS_RULE_LOG=<임시 폴더>`로 두고, `.claude/harness.json`이 있는 임시 레포의 기능 브랜치에서 위 샘플(`NTH: 1`)을 `python3 plugins/claude-harness/hooks/lib/rule_log.py judge`의 stdin에 준다: 기록의 모든 줄에 `call` · `branch` · `nth: 1`이 있다
- `NTH: 2` 샘플: 모든 줄에 `nth: 2`가 있고 `repo` · `branch` · `rule`이 앞 줄과 같다
- `git checkout --detach` 뒤 같은 입력: 줄에 `branch`가 없고 나머지 칸은 있다
- `AT: 계획`과 `NTH: 1`, 보고 글 `RULE-JUDGE 계획 규칙=1`: 줄에 `nth: 1`이 있다
- 답이 `해당없음 | a-rule`이고 `NTH: 2`: `result`가 `해당없음`이고 `nth: 2`다
- `NTH:` 줄이 없는 부른 글: 줄에 `nth`가 없다

## 검증 절차

1. 검증 세션이 위 AC 명령을 원격 없는 임시 레포에서 돌리고 출력과 종료 코드를 본다. 구현 세션은 문법 검사만 돌린다.
2. ARCHITECTURE 「불변 규칙」의 R-1 · R-2 · R-3 · R-8 과 「경계·의존 방향」을 대조한다.
3. 결과는 검증 세션이 `phases/ins-rule-loop-1/index.json`의 이 step에 적는다: 성공 `completed` + `summary` · 판정 상한을 넘으면 `error` + `error_message` · 판단 불가면 `blocked` + `blocked_reason`.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 새 테스트 파일 · 새 훅 · 새 에이전트 · 새 스크립트 파일을 만들지 않는다. 「바꿀 파일」 밖의 파일을 고치지 않는다. 규칙 틀(`plugins/claude-harness/templates/.claude/rules/`)과 이 레포의 `.claude/rules/` · 버전 파일은 고치지 않는다.
- 커밋 글과 코드 주석에 사람 이름 · 홈 폴더 경로를 쓰지 않는다. 실제 규칙 기록 폴더에 줄을 쓰지 않는다(시험은 `CLAUDE_HARNESS_RULE_LOG`를 임시 폴더로 돌린다).
