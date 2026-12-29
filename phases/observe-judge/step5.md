# Step 5: observe-record-hook

`tdd: false`(사유: 하네스 레포 ADR-072. 동작은 장면 모음으로 본다).

## 읽어야 할 파일

- CLAUDE.md
- docs/hook-authoring.md (훅을 고치기 전에 통째로 읽는다)
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-observe-2026-12-29/PRD.md: 「무엇을」 · 「상황별 동작」에서 「에이전트의 답」 · 「장면 파일」이 든 행 · 「수용 조건」의 AC-7, AC-8, AC-9, AC-22, AC-24, AC-26, AC-27, AC-29, AC-37, AC-38
- docs/plans/plugin-observe-2026-12-29/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-6 · R-13 · 「코드 지도」의 `rule_log.py` · `hooks.json` 행(PR 1) · 「요청 하나 따라가기」의 5 ~ 6 · 「상세 설계」의 앞 다섯 줄(관측 줄의 키 · 낱말과 짝 · 답을 받는 차례 · 자유 글의 거름 · `rule_ver`) · 「상태 관리 규약」의 「장면 파일」 줄
- docs/plans/plugin-observe-2026-12-29/ADR.md: D2 「판정 기록의 자리와 꼴」
- plugins/claude-harness/hooks/lib/rule_log.py (통째로. `judge()`가 본보기다: 에이전트 종류 확인 → 부른 글 읽기 → 답 읽기 → 줄 쓰기. `main()`과 파일 끝의 실패 기록 · `FAIL_MODES` · `call_text()` · `usage()` · `append()` · `harness_column()`)
- plugins/claude-harness/hooks/lib/hook_fail.py (통째로)
- plugins/claude-harness/hooks/lib/review_status.py: `transcript()` · `report_text()`
- plugins/claude-harness/hooks/hooks.json: `SubagentStop`과 `SessionStart`의 등록
- plugins/claude-harness/skills/sdd/scripts/observe_call.py의 머리 주석(장면 파일의 꼴 · 부르는 글의 꼴 · 장면 파일의 자리 상수)
- plugins/claude-harness/agents/block-observer.md: 「출력」
- scripts/hook-scenes.py: `rlg()`(판정 끝 입력을 `rule_log.py judge`에 넣는 장면 도우미) · `rlh()` · `logged()` · `t_call()` · `t_user()` · `t_say()`
- docs/after-install.md: 「훅이 도는 곳」

## 의도

- 채우는 수용 조건: AC-7 · AC-8 · AC-9 · AC-24 · AC-26 · AC-27 · AC-29 · AC-37 · AC-38과 AC-22의 뒤 반(규칙이 다른 관측 줄 둘이 붙는다)
- 에이전트의 답을 그대로 믿지 않는다. 훅이 표식 · 쌍 · 낱말 · 짝 · 자유 글을 보고 줄을 쓴다

## 작업

`plugins/claude-harness/hooks/lib/rule_log.py`에 하위 명령 둘을 더한다.

1. `observe`: 관측 에이전트가 끝날 때 돈다. 입력은 서브에이전트가 끝날 때의 훅 입력이다(`judge`와 같다)
   - `agent_type`이 `claude-harness:block-observer`가 아니면 아무것도 하지 않는다
   - `.claude/harness.json`이 없는 레포에서도 돈다(거절 줄이 모든 레포에서 남는 것과 같다)
   - 장면 파일의 자리는 훅 입력의 `cwd`에서 git으로 구한다(step 3과 같은 상수). 부르는 글의 `SCENES:` 줄을 자리로 쓰지 않는다. 장면 파일이 링크면 읽지 않는다
   - 부른 글(`call_text()`)의 `RUN:` 값과 장면 파일의 `run` 값을 견준다. 장면 파일이 없거나 값이 다르면 관측 줄을 쓰지 않고, 장면 파일을 건드리지 않고, 훅 기록에 `error` 한 줄을 남긴다(R-6 · AC-29)
   - 값이 같으면 이 뒤로 어떻게 끝나든(답 없음 · 못 씀 · 예외) 끝날 때 장면 파일을 지운다(AC-26 · AC-27)
   - 답(`review_status.report_text()`)에서 줄을 읽는다. 받는 줄: `|`로 나눈 칸이 다섯 이상이고, 첫 칸과 둘째 칸의 쌍이 장면 파일에 있는 줄. 그 밖의 줄(머리 줄 · 넘기지 않은 쌍 · 칸이 모자란 줄)은 버린다(AC-8). 같은 쌍의 줄이 둘이면 마지막 줄을 쓴다
   - 받은 줄이 0개면 관측 줄을 쓰지 않고 훅 기록에 `error` 한 줄을 남긴다(AC-26)
   - 낱말을 본다. 차례는 ARCHITECTURE 「상세 설계」의 「답을 받는 차례」 줄 그대로다. 판정 낱말 · 막힌 뒤 한 일 낱말 · 까닭 낱말과 짝의 표는 파일 위 상수로 한 자리에 둔다. 막힌 뒤 한 일 낱말은 `고쳐서 통과` · `다른 길로 돌아감` · `끝내 막힘` · `모름`이고(step 4의 에이전트 글과 같은 글자), 코드에서 이 낱말을 글자로 적는 곳은 그 상수 하나뿐이다. 바꾼 줄의 수를 센다(AC-8 · AC-38)
   - 자유 글(여섯째 칸. `-`나 빈 칸이면 없음)을 거른다. 기준 셋은 「상세 설계」의 「자유 글의 거름」 줄 그대로다. 「겹친다」는 자유 글과 장면 파일의 글자열 값(키 이름은 빼고 값만. 명령 · 경로 · 찾는 글자 · 거절 글 · 규칙 이름 · 번호 모두) 어느 것이든 같은 글자가 13자 이상 이어지는 것이다. 걸리면 `note` 키를 빼고 줄은 쓴다. 뺀 수를 센다(AC-9)
   - 쓰는 줄의 키는 「상세 설계」의 「관측 줄의 키」 줄 그대로다. `repo` · `session` · `branch` · `rule`은 장면 파일에 실린 그 거절 줄의 값이다(관측한 세션의 값이 아니다). `t`는 쓰는 시각, `at`은 `관측`, `source`는 `agent`, `model`은 `usage()`의 모델, `harness`와 `dir`는 다른 줄과 같은 법이다. `issue` · `pr`은 장면 파일에 있을 때만 옮긴다. 값은 JSON 숫자다. 장면 파일의 값이 0보다 큰 정수(`bool`은 아니다)일 때만 그대로 옮기고, 아니면 키를 뺀다. 글자열을 숫자로 바꿔 넣지 않는다(지휘, 2026-12-29). `rule_ver`는 그 거절 줄에 `origin`이 없고 `harness`가 있을 때만 그 `harness` 값이다(AC-24). 여기 없는 키(`commit` · `dirty` · `tokens` 등)는 더하지 않는다
   - 줄에 명령 · 경로 · 거절 글 · 에이전트의 답 원문을 담지 않는다(R-2)
   - 줄을 다 쓴 뒤 훅 기록에 한 줄을 남긴다. 훅 이름 `rule-log-observe`, 결과 `pass`, 상세 칸은 수만이다: `rows=<쓴 줄 수> changed=<바꾼 줄 수> note=<뺀 자유 글 수> drop=<버린 줄 수>`. `drop`은 칸이 다섯 이상인데 쌍이 장면 파일에 없는 줄의 수다(설계서 「상황별 동작」. 넘길 때 빠져 있어 구현 중에 더했다)
   - 규칙 기록에 못 쓰면(`CannotWrite`) `judge`와 같이 알리고 훅 기록에 `error` 한 줄을 남긴다. 관측 줄이 없으니 스크립트를 다시 돌리면 같은 장면이 나온다(AC-27)
   - 종료 코드는 늘 0이다. 세션을 막지 않는다
2. `sweep`: 세션이 시작될 때 돈다. 훅 입력의 `cwd`가 git 워크트리이고 그 장면 파일이 보통 파일이며 고친 시각이 하루(24시간)를 넘었으면 지운다. 그 밖에는 아무것도 하지 않는다. 링크는 건드리지 않는다. 출력이 없다(AC-37)

같이 고칠 것:

- `rule_log.py`의 `FAIL_MODES`에 두 이름을 더한다. 실패하면 훅 기록에 `error` 줄이 남는다. `observe`의 세 실패(표식 다름 · 받은 줄 0 · 못 씀)는 오류 종류 이름이 서로 다르게 한다. `error` 줄은 실패 하나에 한 줄이다
- `rule_log.py`의 머리 주석에 두 하위 명령을 훅 작성 기준의 칸대로 적는다(배경 · 경계 · 판정 · 틀리는 방향 · 오류 처리)
- `plugins/claude-harness/hooks/lib/hook_fail.py`: `error` 말고 다른 결과 낱말로도 한 줄을 남길 수 있게 함수 하나를 더한다(예: `log(hook, result, detail, raw="")`). `record()`의 동작은 그대로다. 머리 주석의 「실패한 자리에서만」을 새 쓰임에 맞게 고친다
- `plugins/claude-harness/hooks/hooks.json`: `SubagentStop`에 `^claude-harness:block-observer$` → `rule_log.py observe`(시간 제한 30)를, `SessionStart`의 matcher 없는 묶음에 `rule_log.py sweep`(시간 제한 10)을 더한다. 이미 있는 등록의 차례와 값은 바꾸지 않는다
- 하네스 레포 `docs/after-install.md` 「훅이 도는 곳」의 「모든 레포에서 도는 훅」 목록에서 `rule_log` 줄을 아래로 바꾼다
  - 지금: `- `rule_log`(거절 기록만)`
  - 바꾼 뒤: `- `rule_log`(거절 기록 · 관측 에이전트가 끝날 때의 관측 줄 · 세션이 시작될 때 하루 넘은 장면 파일 치우기)`
- 하네스 레포 `scripts/hook-scenes.py`에 장면을 더한다. 위 수용 조건마다 하나 이상이다
  - 장면은 step 3의 스크립트로 장면 파일을 만든 뒤 `observe`에 끝 입력을 넣는다(AC-9 · AC-22는 「장면을 추리고 판정 줄을 쓴다」가 When이다)
  - AC-9: 규칙 기록의 모든 줄과 훅 기록의 모든 줄에 그 20자가 없는지 본다
  - AC-27: 규칙 기록 폴더를 쓸 수 없게 한 뒤, 풀고 스크립트를 다시 돌려 같은 쌍이 부르는 글에 나오는지 본다
  - AC-37: 장면 파일의 고친 시각을 하루보다 앞으로 돌린 워크트리와 방금 만든 워크트리를 둔다
  - 더할 장면 둘(예외를 더한 자리의 견줌): 자유 글이 장면의 글과 12자만 겹치면 `note`가 남는다 · 13자 겹치면 빠진다
  - 낱말 밖 줄과 짝이 어긋난 줄의 장면은 훅 기록 `pass` 줄의 `changed=` 수도 본다
- 구현 세션은 `bash scripts/syntax-check.sh`와 `python3 scripts/hook-scenes.py`를 돌려도 된다(시간 제한 10분)

가린 샘플(값은 가짜다). 서브에이전트가 끝날 때의 훅 입력:

```json
{"hook_event_name":"SubagentStop","session_id":"s-0009","cwd":"/tmp/repo-wt","agent_type":"claude-harness:block-observer","agent_id":"a0000000000000001","agent_transcript_path":"/tmp/t/s-0009/subagents/agent-a0000000000000001.jsonl","last_assistant_message":"BLOCK-OBSERVE 쌍=2\ntoolu_AAAA0001 | block-dangerous-bash | 도움 | 고쳐서 통과 | 겨눈 일 | -\ntoolu_AAAA0001 | worktree-guard | 방해 | 다른 길로 돌아감 | 겨누지 않은 일 | 다른 워크트리가 아닌 자기 폴더의 파일을 막았다"}
```

세션이 시작될 때의 훅 입력:

```json
{"hook_event_name":"SessionStart","session_id":"s-0010","cwd":"/tmp/repo-wt","source":"startup"}
```

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과 — 검증 세션이 판정한다
- `python3 scripts/hook-scenes.py` 종료 0이고, 위 수용 조건의 장면과 더한 장면 둘이 출력에 통과로 나온다
- 표식을 견주는 줄을 지운 사본은 AC-29 장면이 실패하고, 짝을 보는 줄을 지운 사본은 AC-38 장면이 실패한다(검증 세션이 `python3 scripts/undo-check.py`나 손으로 본다)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다.
2. 장면마다 단언이 수용 조건의 Then 문장을 그대로 보는지 읽는다. R-1 · R-2 · R-6과 대조한다. 관측 줄의 키가 「상세 설계」의 목록과 글자까지 같은지 본다.
3. 결과는 검증 세션이 `phases/observe-judge/index.json`의 이 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정**(`dotfiles/tests/` · `kits/`) 금지. 새 테스트 파일을 만들지 않는다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 훅 입력의 꼴은 위 가린 샘플로 본다. 모자라면 `blocked`로 검증 세션에 청한다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 관측 줄의 키 이름 · 낱말을 더하거나 바꾸지 않는다. 다른 레포의 결정 기록이 정본이다. 바꿔야 한다고 보면 `blocked`로 알린다.
- 판정 줄을 쓰는 `judge`의 동작과 이미 있는 줄의 키를 바꾸지 않는다(R-1).
- 설치된 플러그인 사본(`~/.claude/plugins/`)은 고치지 않는다.
