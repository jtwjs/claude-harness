# Step 3: observe-call-script

`tdd: false`(사유: 하네스 레포 ADR-072. 동작은 장면 모음으로 본다).

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-observe-2026-12-29/PRD.md: 「무엇을」 · 「상황별 동작」에서 「스크립트」가 든 행 · 「수용 조건」의 AC-2, AC-3, AC-4, AC-5, AC-6, AC-22, AC-23, AC-28, AC-36, AC-47, AC-48, AC-49
- docs/plans/plugin-observe-2026-12-29/ARCHITECTURE.md: 「불변 규칙」의 R-2 · R-3 · R-13 · 「코드 지도」의 `observe_call.py` 행 · 「요청 하나 따라가기」의 2 ~ 4 · 「상세 설계」의 「장면 파일」 줄과 「`issue`와 `pr`」 줄 · 「상태 관리 규약」의 「장면 파일」 줄
- docs/plans/plugin-observe-2026-12-29/ADR.md: D1 「관측 에이전트를 부르는 때와 읽는 것」
- plugins/claude-harness/skills/sdd/scripts/judge_call.py (통째로. 따를 꼴: 인자 · git 부르는 법 · git 폴더 안 파일 · 종료 코드 · 「부르지 않는다」)
- plugins/claude-harness/hooks/lib/rule_log.py: `log_dir()` · `BRANCH` · `CALL_ID` · 거절 줄을 쓰는 `deny()`
- plugins/claude-harness/hooks/lib/review_status.py: `transcript()`
- scripts/hook-scenes.py: `t_call()` · `t_user()` · `t_blob()` · `setup_trace()` · `setup_call()` · `new_repo()` · `commit_file()`과 `judge_call.py`를 부르는 장면
- `phases/observe-judge/index.json`의 step 1 `summary`(「뒤의 호출 수 <N>」)

## 의도

- 채우는 수용 조건: AC-2 · AC-3 · AC-4 · AC-5 · AC-6 · AC-23 · AC-28 · AC-36 · AC-47 · AC-48 · AC-49와 AC-22의 앞 반(부르는 글에 번호 하나가 규칙 둘과 함께 나온다)
- 관측 에이전트가 세션 기록을 직접 읽지 않게, 스크립트가 막힌 장면만 추려 준다(D1)

## 작업

새 파일 `plugins/claude-harness/skills/sdd/scripts/observe_call.py`. 인자 없이 워크트리 안에서 부른다. 표준 라이브러리만 쓴다. 머리 주석에 쓰는 법 · 출력 꼴 · 장면 파일의 꼴 · 종료 코드를 적는다.

1. 시작할 때 이 워크트리의 장면 파일이 있으면 지운다. 「부르지 않는다」로 끝날 때도 지워져 있어야 한다(AC-36)
2. 이 일의 거절 줄을 고른다
   - 규칙 기록의 자리는 `rule_log.log_dir()`로 얻는다(`hooks/lib`를 `sys.path`에 더해 불러온다. 자리를 따로 짓지 않는다)
   - 종류가 「거절」이고, `repo`가 이 레포이고(`rule_log.Repo`의 이름과 같은 법), `branch`가 지금 브랜치이고, `t`가 이 브랜치를 만든 때 뒤인 줄
   - 브랜치를 만든 때는 git의 브랜치 기록 첫 줄(가장 오래된 줄)의 시각이다. 못 구하면 기준 브랜치와 갈라진 커밋의 시각을 쓰고 출력에 「시작 시각 추정」을 낸다. 기준 브랜치는 `plugins/claude-harness/scripts/base-branch.sh`로 얻는다
   - 읽는 달은 브랜치를 만든 달부터 이번 달까지다
   - 뺀 줄은 수로만 센다: 브랜치 칸이 비었거나 다른 줄(이 레포의 줄 가운데, 「브랜치로 뺀 줄」) · 부른 번호(`call`)가 없는 줄(「번호 없는 줄」) · 같은 `call`과 `rule`의 관측 줄(`at`이 「관측」)이 이미 있는 쌍(「이미 판정된 수」)
   - 「브랜치로 뺀 줄」은 이 브랜치의 거절 줄이 하나라도 있는 세션의 줄만 센다(AC-23)
3. 장면을 추린다. 같은 `call`의 거절 줄은 장면 하나로 묶고 규칙을 여럿 단다(AC-22)
   - 세션 기록 파일은 세션 기록 폴더 아래에서 `<세션 id>.jsonl` 이름으로 찾는다. 폴더는 환경 변수 `CLAUDE_HARNESS_TRANSCRIPTS`가 있으면 그 폴더(장면용), 없으면 `CLAUDE_CONFIG_DIR`(없으면 홈의 `.claude`) 아래 `projects`다. 세션 id는 `[A-Za-z0-9_-]`만 받는다. 링크인 파일과 폴더는 따라가지 않는다(`is_symlink()`로 본다. 이어 여는 서브에이전트 기록도 같다)
   - 그 파일에 `call`과 같은 `id`의 도구 호출이 없으면 같은 폴더의 `<세션 id>/subagents/agent-*.jsonl`에서 찾는다(AC-28)
   - 파일이 없으면 「세션 기록 없음」, 파일은 있는데 어느 기록에도 번호가 없으면 「장면 없음」으로 세고 그 장면을 뺀다(AC-6 · AC-28)
   - 장면 하나에 싣는 것: 막힌 호출과 그 뒤의 호출 N개. N은 step 1의 `summary` 값이다. 파일 위 상수 하나로 둔다. 뒤의 호출은 막힌 호출을 찾은 그 기록 파일에서 차례대로 센다. 셀 때 정한 도구 여섯의 호출만 세고, 그 사이의 다른 도구 호출은 이름만 싣고 세지 않는다
   - 정한 도구 여섯은 `Bash` · `Read` · `Write` · `Edit` · `Grep` · `Glob`이다. 목록은 파일 위 한 자리에 둔다. 목록에 없는 이름은 늘 이름만 싣는다(R-3)
   - 여섯 도구에서 싣는 입력: `Bash`는 명령, `Read` · `Write` · `Edit`는 경로, `Grep` · `Glob`은 찾는 글자와 경로. `Write`의 본문과 `Edit`의 옛 글 · 새 글은 싣지 않는다. 그 밖의 입력 키도 싣지 않는다
   - 결과는 성공 · 실패만 싣는다(결과 줄의 `is_error`). 결과의 글은 싣지 않는다. 결과 줄이 없으면 「모름」이다
   - 막힌 호출만 결과의 글(훅이 낸 거절 글)을 싣는다. 막힌 호출의 결과가 오류가 아니면(도구가 돈 뒤에 막은 훅) 그 글은 도구의 출력이라 비운다. 막힌 호출이 여섯 밖의 도구면 도구 이름 · 규칙 이름 · 거절 글만 싣고 입력은 싣지 않는다(AC-48)
   - 뒤의 호출의 `id`가 이 일의 거절 줄에 있으면 성공 여부 대신 「훅이 막음」으로 적는다
   - 사용자가 친 글 · 질문 도구의 답 · 다른 세션이 보낸 글 · 권한 창에서 남긴 글은 어디에도 싣지 않는다(AC-47 · AC-49). 사용자 글 줄(`role`이 `user`인 줄의 글 조각)은 읽지 않는다
4. 장면이 0개면 「막힌 장면 없음 — 부르지 않는다」 한 줄과 `COUNTS:` 줄을 내고 종료 0이다. 규칙 폴더(`.claude/rules`)가 없어도 같다(AC-3)
5. 장면이 있으면 장면 파일을 쓰고 부르는 글을 낸다
   - 한 번에 장면 30개까지다. 오래된 것부터 넣고, 남은 수를 `COUNTS:`에 낸다
   - 장면 파일은 git 폴더 안 `claude-harness/block-observe.json`이다(`git rev-parse --git-path`. 워크트리마다 따로). 폴더는 0700, 파일은 0600으로 만든다. 파일 이름은 기록 훅(step 5)과 같아야 한다. 상수를 `rule_log.py`에 두고 불러 쓴다
   - 장면 파일의 꼴(JSON 하나):
     ```json
     {"run": "<실행 표식: 16진수 16자>", "made": "<만든 시각 ISO>", "issue": 7, "pr": 12,
      "scenes": [{"call": "<부른 번호>", "session": "<세션 id>", "t": "<막힌 시각>", "tool": "<도구 이름>",
                  "input": {"command": "…"}, "deny_text": "<훅이 낸 거절 글>",
                  "rules": [{"rule": "<규칙>", "repo": "…", "branch": "…", "harness": "<있을 때만>", "origin": "<있을 때만>"}],
                  "after": [{"tool": "Bash", "input": {"command": "…"}, "result": "성공"}, {"tool": "<여섯 밖>"}]}]}
     ```
   - `issue`와 `pr`은 그 브랜치의 PR에서 구한다(`gh pr view <브랜치> --json number,closingIssuesReferences`, 시간 제한 5초). `gh`가 없거나 PR이 없거나 실패하면 키를 뺀다. 오류를 내지 않는다. 값은 JSON 숫자다(위 꼴의 `7` · `12`는 예다. 있을 때만 있다). 0보다 큰 정수가 아니면 키를 뺀다. 빈 글자열이나 0을 넣지 않는다. PR이 닫는 이슈가 여럿이면 첫째 하나만 적는다(지휘, 2026-12-29)
   - 부르는 글의 꼴(표준 출력). 기록 훅이 `RUN:` 줄을 읽는다:
     ```text
     RUN: <실행 표식>
     SCENES: <장면 파일의 절대 경로>
     PAIRS:
     - <부른 번호> | <규칙>
     COUNTS: 읽은 거절 줄 <n> · 브랜치로 뺀 줄 <n> · 번호 없는 줄 <n> · 이미 판정된 수 <n> · 세션 기록 없음 <n> · 장면 없음 <n> · 넘긴 장면 <n> · 남은 장면 <n>
     ```
   - 「시작 시각 추정」은 `COUNTS:` 아래 한 줄로 낸다
6. 어느 줄을 왜 뺐는지는 기록에 남기지 않는다. 수만 출력한다
7. 종료 코드: 0 글을 냈거나 부를 일이 없음 · 2 git 레포 밖 · 브랜치가 없는 상태 · 브랜치를 만든 때를 두 길 다 못 구함 · 규칙 기록 폴더가 없거나 못 읽음 · 장면 파일을 못 씀
8. 스크립트는 뜻을 읽지 않는다. 도움인지 방해인지를 가르는 코드를 넣지 않는다

가린 샘플(값은 가짜다. 세션 기록의 한 줄씩이다):

```json
{"type":"assistant","sessionId":"s-0001","isSidechain":false,"message":{"role":"assistant","content":[{"type":"tool_use","id":"toolu_AAAA0001","name":"Bash","input":{"command":"git push --force origin main","description":"…"}}]}}
{"type":"user","sessionId":"s-0001","message":{"role":"user","content":[{"type":"tool_result","tool_use_id":"toolu_AAAA0001","is_error":true,"content":"PreToolUse:Bash hook error: [command hook 1]: [block-dangerous-bash] 막음: …"}]}}
{"type":"user","sessionId":"s-0001","message":{"role":"user","content":[{"type":"tool_result","tool_use_id":"toolu_AAAA0002","content":[{"type":"text","text":"…"}]}]}}
```

- 결과의 `content`는 글자열이거나 조각의 목록이다. 성공한 결과에는 `is_error` 키가 없다
- 서브에이전트 기록의 자리: `<세션 기록 폴더>/<작업 폴더 이름>/<세션 id>/subagents/agent-<id>.jsonl`. 줄의 꼴은 위와 같고 `isSidechain`이 `true`다

하네스 레포 `scripts/hook-scenes.py`에 장면을 더한다. 위 수용 조건마다 하나 이상이다. 임시 레포 · 임시 규칙 기록 · 임시 세션 기록 폴더(`CLAUDE_HARNESS_TRANSCRIPTS`)로 돌린다.

- AC-47 · AC-49 장면은 넣지 말아야 할 글자(사용자의 답 · 셸 출력 · 쓰기 본문 · 권한 창의 글)를 세션 기록에 심고, 장면 파일 전체에 그 글자가 없는지 본다
- AC-5 장면은 같은 브랜치 이름의 옛 거절 줄(브랜치를 만든 때보다 앞선 시각)을 넣는다
- 구현 세션은 `bash scripts/syntax-check.sh`와 `python3 scripts/hook-scenes.py`를 돌려도 된다(시간 제한 10분)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과 — 검증 세션이 판정한다
- `python3 scripts/hook-scenes.py` 종료 0이고, 위 수용 조건의 장면이 출력에 통과로 나온다
- 장면 파일의 권한이 본인만 읽기(0600)인 것을 장면 하나가 본다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다.
2. 장면마다 단언이 수용 조건의 Then 문장을 그대로 보는지 읽는다. R-2 · R-3과 대조한다.
3. 결과는 검증 세션이 `phases/observe-judge/index.json`의 이 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정**(`dotfiles/tests/` · `kits/`) 금지. 새 테스트 파일을 만들지 않는다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 세션 기록의 꼴은 위 가린 샘플로 본다. 샘플이 모자라면 실제 기록을 찾지 않고 `blocked`로 검증 세션에 청한다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 규칙 기록에 줄을 쓰지 않는다. 이 스크립트는 읽기만 한다. 훅 기록에도 쓰지 않는다.
- 정한 도구 여섯의 목록을 「뺄 도구의 목록」으로 바꾸지 않는다(D1의 버린 안이다).
