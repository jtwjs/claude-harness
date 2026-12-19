# Step 2: rm-guard-wire

## 읽어야 할 파일

- CLAUDE.md · docs/hook-authoring.md · docs/ask-2026-12-19/{PRD,ARCHITECTURE,ADR,DESIGN-DOC}.md
- plugins/claude-harness/hooks/block-dangerous-bash.sh · deny-patterns.yaml · lib/rm_guard.py(step 1 결과) · lib/conductor.py · lib/hook-log.sh

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-5 — 판정을 거절 · 확인 창 · 통과로 바꾼다

## 작업

- deny 패턴 순회에서 `rm-recursive-force`가 걸리면 바로 막지 않고 「걸림」만 기억하고 다음 패턴을 계속 본다. 다른 패턴이 걸리면 지금처럼 막는다
- 순회가 끝나면 명령에 낱말 `rm`이 있을 때만 `rm_guard.py`를 부른다. 없으면 python을 더 띄우지 않는다
  - 종료가 0이 아니면: `rm-recursive-force`에 걸렸으면 종료 2, 아니면 통과
  - `outside`: 머지 가드 절과 같은 판별로 트랙이면 종료 2. 아니면 기억해 두고, 뒤의 검사를 모두 통과한 자리에서 `permissionDecision: ask`를 낸다. 통과로 끝나는 자리가 여럿이니 빠뜨리지 않는다. 머지 확인 창이 먼저 나오면 그 이유에 이 이유를 붙인다
  - 나머지 갈래: 종료 2
- 알림은 stderr에 쓴다. 머리는 `🚫 차단됨: [rm-path] …`. 막힌 것(실제 대상) · 대신 할 일 · 여전히 되는 것을 쓴다
  - `empty-var`: 「`${이름:?}`로 고쳐 쓰거나 경로를 글자로 적는다」
  - `outside`(트랙): 「무엇을 왜 지우려 했는지 지휘에 보낸다」
  - `dot-git` · `root` · `unreadable`: 왜 막는지와 바로 부를 꼴 한 줄
  - 여전히 되는 것: 작업 폴더 안 · 임시 폴더 안 경로
- 훅 기록: `HOOK_DETAIL=rm:<갈래>`
- JSON을 낼 때 대상 글자의 `"` · `\` · 제어 글자가 JSON을 깨지 않게 한다
- `deny-patterns.yaml`의 `rm-recursive-force` 주석 · 제목 · 이유를 새 동작에 맞춘다. 패턴 글자는 바꾸지 않는다
- `$(...)` 안에서 `case`를 쓰지 않는다(`/bin/bash` 3.2)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `tdd: false` 사유: 이 레포는 테스트를 쓰지 않는다(ADR-072)

## 검증 절차

1. 검증 세션이 훅에 입력 JSON을 넣어 트랙 · 지휘 자리 · 지휘 설정 없음마다 종료 코드와 글을 본다
2. `rm_guard.py`를 못 찾을 때도 재귀 강제 지우기가 막히는지 본다
3. 결과는 검증 세션이 `phases/ask/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 만들기 금지
- 쌓기만 하는 기록(`docs/`의 지난 설계 · 회고 · 다른 `phases/`)을 고치지 않는다
- `~/.claude` 아래를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다
- 실제 폴더를 지우는 명령으로 시험하지 않는다. 훅에 입력 글자만 넣는다
