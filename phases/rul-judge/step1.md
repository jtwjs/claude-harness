# Step 1: rule-log-hooks

`tdd: false`: 이 레포에는 테스트를 새로 쓰지 않는다(ADR-072).

## 읽어야 할 파일

- CLAUDE.md
- docs/hook-authoring.md: 「기준 7줄」 · 「머리 주석 틀」
- docs/plans/rul-2026-12-20/PRD.md: 「수용 조건」의 AC-12 · AC-18
- docs/plans/rul-2026-12-20/ARCHITECTURE.md: 「불변 규칙」의 R-3 · R-4 · R-7 · 「판정 줄」 · 「기록 한 줄」 · 「압축 뒤 훅」
- docs/plans/rul-2026-12-20/DESIGN-DOC.md: 「### 기록 한 줄」부터 「### 압축 뒤」까지(실패할 때의 동작이 여기에만 있다)
- `plugins/claude-harness/hooks/lib/review_status.py`: 같은 꼴의 끝 훅. `transcript` · `report_text`를 가져다 쓴다
- `plugins/claude-harness/hooks/lib/hook-log.sh` · `plugins/claude-harness/hooks/lib/paths.py` · `plugins/claude-harness/paths.json` · `plugins/claude-harness/hooks/hooks.json`
- 막는 훅 넷: `plugins/claude-harness/hooks/`의 `block-dangerous-bash.sh` · `identifier-check.sh` · `worktree-guard.sh` · `tdd-guard.sh`

## 의도

- 채우는 수용 조건: AC-12(기록 줄에 커밋 · 모델 · 출처) · AC-18(압축 뒤 규칙 파일의 이름만). 어느 규칙이 실렸고 어겨졌는지 셀 기록을 만든다

## 작업

### 1. 기록 자리

- `paths.json`의 `local`에 `"ruleLog": "rule-log"`를 더한다. 자리는 `<local.dir>/rule-log/<YYYY-MM>.jsonl`이다(ADR-078 D9). `paths.py`의 `LOCAL_KEYS`에도 더하고, 폴더 경로를 주는 함수 `rule_log_dir()`를 둔다
- 환경 변수 `CLAUDE_HARNESS_RULE_LOG`가 있으면 그 폴더를 쓴다(시험할 때 쓴다)
- 폴더는 없으면 만든다(0700). 한 번에 쓸 줄을 한 글자열로 모아 추가 모드로 한 번에 쓴다. 지우거나 돌려 쓰지 않는다

### 2. `hooks/lib/rule_log.py`(새로)

표준 라이브러리만. 입력은 표준 입력의 훅 JSON. 어떤 경우에도 종료 0. 부르는 법 넷:

| 부름 | 언제 | 하는 일 |
|---|---|---|
| `judge` | `SubagentStop`, matcher `^claude-harness:rule-judge$` | 판정 줄을 읽어 기록한다 |
| `loaded` | `InstructionsLoaded`, matcher 없음 | 실린 규칙 파일을 한 줄로 기록한다 |
| `after-compact` | `SessionStart`, matcher `compact` | 이 세션에서 실렸던 규칙 파일의 이름을 낸다 |
| `deny <훅> <상세>` | 막는 훅이 막을 때 | 거절을 한 줄로 기록한다 |

공통 칸

- `t`: 시간대가 있는 ISO 시각(초까지). `session`: 입력의 `session_id`
- `repo`: `git rev-parse --git-common-dir`의 끝이 `.git`이면 그 위 폴더 이름(worktree에서도 본 레포 이름), 아니면 최상위 폴더 이름. git 레포가 아니면 지금 폴더 이름
- `commit`: HEAD 40자(없으면 `null`). `dirty`: `git status --porcelain`이 비지 않으면 `true`
- git 호출마다 시간 제한 5초. 실패하면 그 칸은 `null`이다
- 칸이 안 쓰이는 줄에서는 그 칸을 뺀다(빈 글자로 채우지 않는다)
- `judge` · `loaded` · `after-compact`는 레포 최상위에 `.claude/harness.json`이 있을 때만 돈다. `deny`는 늘 돈다

`judge`

- 보고 글은 `review_status.report_text(data)`로 얻는다
- 보고 글에서 `RULE-JUDGE <계획|구현> 규칙=<수>` 줄을 찾는다. 여러 번 나오면 마지막 것부터 읽는다. `at`은 그 낱말이다
- 그 뒤 줄에서 네 꼴을 읽는다. 앞뒤 빈칸은 넘긴다. 안 맞는 줄은 넘긴다

  ```text
  어김 | secret-no-log | src/auth/login.ts:42 | 까닭
  모름 | fail-no-fake-success | - | 까닭
  지킴 | dep-down-only, contract-no-any
  해당없음 | job-after-commit
  ```

- 받은 id는 에이전트 기록(`agent_transcript_path`)의 첫 `user` 글에서 `RULES:`로 시작하는 줄을 읽는다(쉼표로 나눔). 그 글은 `message.content`가 문자열이다. 목록 꼴(`[{"type":"text","text":…}]`)이어도 읽는다
- 줄 만들기: 받은 id마다 한 줄. 판정 줄에 없으면 `result`는 `답 없음`. 받은 목록에 없는 id는 `result`가 `모르는 id`. 「어김」이 같은 id로 여러 자리면 자리마다 한 줄. 같은 id가 어김과 다른 결과에 다 있으면 어김만 쓴다
- `RULES:` 줄을 못 찾으면 나온 id는 모두 `모르는 id`가 된다
- 헤더 줄이 없으면 `result`가 `판정 없음`인 한 줄만 쓴다. 이때 `at`은 부르는 글의 `AT: <계획|구현>` 줄에서 읽고, 그것도 없으면 `null`이다
- `where`는 `<경로>` 또는 `<경로>:<줄>`(`:<줄>-<줄>` 포함) 꼴이고 빈칸이 없고 200자 안일 때만 쓴다. `-`이거나 꼴이 다르면 뺀다
- `rule`은 `[a-z0-9-]` 1~80자일 때만 쓴다. 아니면 `모르는 id` 줄의 `rule`을 뺀다
- 🔴 까닭 글은 어떤 칸에도 쓰지 않는다(R-4)
- `model`은 에이전트 기록의 마지막 `assistant` 줄의 `message.model`. `source`는 `agent`(`답 없음` · `모르는 id` · `판정 없음` 줄은 `hook`)
- `call`(입력의 `agent_id`)과 `tokens`는 첫 줄에만 쓴다. `tokens`는 `assistant` 줄의 `message.usage`에서 `input_tokens` + `cache_creation_input_tokens` + `output_tokens`의 합이다. 같은 `message.id`가 여러 줄로 나뉘므로 id마다 마지막 줄 하나만 센다

`loaded`

- `file_path`가 레포 최상위 아래이고 경로에 `.claude/rules/`가 들 때만 한 줄 쓴다. 그 밖(홈의 지침 · `CLAUDE.md`)은 안 쓴다
- 칸: 공통 + `at`=`실림` · `source`=`hook` · `file`(레포 기준 경로) · `reason`(`load_reason`) · `trigger`(`trigger_file_path`의 레포 기준 경로. 레포 밖이면 뺀다) · `agent`(입력에 `agent_id`가 있으면 `agent_type`). `rule`은 쓰지 않는다
- `agent`는 설계에 없던 칸이다. 하위 에이전트 안에서 실린 것도 같은 세션 번호로 오기 때문에 가른다(2026-12-20 실제로 돌려 확인)

`after-compact`

- 이번 달과 지난달 기록에서 이 `session_id`의 `실림` 줄을 찾는다. `agent`가 있는 줄은 뺀다(본 대화에는 안 실렸다)
- `reason`이 `path_glob_match` 또는 `nested_traversal`인 파일만 낸다. 늘 켜진 규칙은 압축 뒤 저절로 다시 실린다
- 겹치는 이름은 한 번만, 처음 실린 차례로. 하나도 없으면 아무것도 내지 않는다
- 내는 글(일반 글): 첫 줄 `압축 전에 실렸던 규칙 파일이다. 이 파일들을 고치기 전에 해당 규칙을 다시 읽는다.` 그 아래 `- <경로>` 한 줄씩. 첫 줄의 「이 파일들」이 규칙 파일로 읽히지 않게 이름 뒤에 그 규칙을 부른 파일(`trigger`)을 붙인다: `- .claude/rules/react-components.md (src/a.tsx)`. 같은 규칙을 부른 파일이 여럿이면 처음 것 하나만
- 🔴 규칙 본문은 내지 않는다

`deny`

- 칸: 공통 + `at`=`거절` · `source`=`hook` · `rule` · `result`=`거절`
- `rule`: 상세가 `deny:<id>`면 그 id. 아니면 훅 이름이고, 상세가 `[A-Za-z][\w-]*` 꼴이면 `<훅>/<상세>`다. 예: `protected-force-push` · `worktree-guard/<종류>` · `block-dangerous-bash/seat` · `identifier-check`
- 🔴 명령 글이나 걸린 글자는 쓰지 않는다

못 쓸 때

- `judge`는 `{"systemMessage": "규칙 판정 기록을 못 썼다: <폴더>"}` 한 줄을 표준 출력에 낸다
- `deny`는 표준 오류에 같은 글 한 줄. `loaded`는 조용히 끝낸다(이 이벤트는 출력이 버려진다). `after-compact`는 못 읽으면 조용히 끝낸다

### 3. 막는 훅 넷

- `hook-log.sh`의 `hook_log_on_exit`가 건 EXIT 처리에서 `HOOK_RESULT`가 `blocked`일 때만 `rule_log.py deny "$HOOK_NAME" "$HOOK_DETAIL"`을 부른다. 표준 입력은 `HOOK_INPUT`. python3가 없으면 건너뛴다. 원래 종료 코드와 표준 출력이 그대로여야 한다
- 막는 훅 넷이 읽은 훅 입력을 `HOOK_INPUT`에 둔다. `identifier-check.sh` · `worktree-guard.sh`는 지금 표준 입력을 python에 바로 넘긴다. 변수에 받은 뒤 `printf '%s'`로 넘긴다. 판정은 바꾸지 않는다. 일찍 끝나는 길에서는 입력을 읽지 않아도 된다
- 옛 기록 파일과 그 줄은 그대로다

### 4. `hooks.json`

- `SubagentStop` · `InstructionsLoaded` · `SessionStart`(matcher `compact`)에 위 부름을 더한다. timeout은 차례로 30 · 15 · 10. 있는 등록은 안 바꾼다

### 머리 주석

- `rule_log.py` 맨 위에 `docs/hook-authoring.md`의 칸을 채운다. 이 훅은 막지 않으므로 「틀리는 방향」에는 「덜 센다」와 이유를 쓴다. 배경 사고: 규칙을 깔기만 하고 어느 규칙이 실렸고 어겨졌는지 본 적이 없다(설계서 1절)

## 가린 샘플

```json
{"session_id":"S1","transcript_path":"/x/S1.jsonl","cwd":"/repo","hook_event_name":"InstructionsLoaded","file_path":"/repo/.claude/rules/a.md","memory_type":"Project","load_reason":"path_glob_match","globs":["src/**"],"trigger_file_path":"/repo/src/a.ts","agent_id":"A1","agent_type":"general-purpose"}
{"session_id":"S1","transcript_path":"/x/S1.jsonl","cwd":"/repo","hook_event_name":"SubagentStop","agent_id":"A2","agent_type":"claude-harness:rule-judge","agent_transcript_path":"/x/S1/subagents/agent-A2.jsonl","last_assistant_message":"RULE-JUDGE 구현 규칙=3\n어김 | secret-no-log | src/a.ts:3 | 토큰을 찍는다\n지킴 | dep-down-only"}
{"session_id":"S1","transcript_path":"/x/S1.jsonl","cwd":"/repo","hook_event_name":"SessionStart","source":"compact"}
```

에이전트 기록 파일의 줄:

```json
{"type":"user","message":{"role":"user","content":"AT: 구현\nRULES: secret-no-log, dep-down-only, contract-no-any\n…"}}
{"type":"assistant","message":{"id":"m1","role":"assistant","model":"claude-sonnet-5-5","content":[{"type":"text","text":"…"}],"usage":{"input_tokens":10,"cache_creation_input_tokens":2000,"cache_read_input_tokens":500,"output_tokens":5}}}
{"type":"assistant","message":{"id":"m1","role":"assistant","model":"claude-sonnet-5-5","content":[{"type":"text","text":"…"}],"usage":{"input_tokens":10,"cache_creation_input_tokens":2000,"cache_read_input_tokens":500,"output_tokens":40}}}
```

이 둘이면 `tokens`는 2050이다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- 임시 폴더의 시험 레포(`.claude/harness.json` 있음)와 `CLAUDE_HARNESS_RULE_LOG`로, 위 샘플을 흘려 아래가 나온다. 명령과 출력을 끝 메시지에 싣는다
  - `judge`: 세 줄(어김 · 지킴 · 답 없음). 셋 다 `commit`이 차고, `model` · `call` · `tokens`=2050은 맞는 자리에 있다. 「토큰을 찍는다」가 기록에 없다
  - `judge`(보고 글이 빈 것): `판정 없음` 한 줄
  - `loaded`: 규칙 파일이면 한 줄, 홈의 지침이면 0줄, `harness.json`이 없는 레포면 0줄
  - `after-compact`: 하위 에이전트에서만 실린 것과 `session_start`로 실린 것은 안 나오고, 나머지 이름만 나온다
  - 기록 폴더를 못 쓰게 했을 때 네 부름 모두 종료 0
- 막는 훅 넷에 막히는 입력과 통과하는 입력을 하나씩 흘려, 고치기 전과 종료 코드 · 표준 출력 · 표준 오류가 같다. 막힌 것만 `거절` 한 줄이 생긴다. 커밋 메시지 안에 막는 글자가 든 장면과 heredoc 안에 든 장면도 넣는다(`docs/hook-authoring.md` 7번)
- macOS의 `/bin/bash`(3.2)로 돌린다

## 검증 절차

1. 검증 세션이 위 명령을 다시 돌려 본다
2. 검증 세션이 `index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 새로 쓰기 금지
- 쌓기만 하는 기록(로그 · 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 실제 기록 폴더(`~/.config/claude-harness/`)에 시험 줄을 쓰지 않는다
- 레포 최상위의 `.rul-sub/`은 시험하다 남은 폴더다. 건드리지 않고 커밋에 넣지 않는다
