# Step 6: reflect-call-line

`tdd: false`(사유: 하네스 레포 ADR-072. 글만 고친다).

## 읽어야 할 파일

- CLAUDE.md
- .claude/rules/non-obvious-patterns.md (늘 실린다. 「정본 글이 내는 개수 · 꼴을 바꾸면」 줄과 「개발 쪽 파일을 옮기거나 지우면」 줄을 본다)
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-observe-2026-12-29/PRD.md: 「무엇을」 · 「키워드」 · 「사용자 시나리오와 흐름」의 「트랙에서 일한 세션」 줄
- docs/plans/plugin-observe-2026-12-29/ARCHITECTURE.md: 「코드 지도」의 `reflect.md` · `flow.md` · `terms.md` 행(PR 1)
- docs/plans/plugin-observe-2026-12-29/ADR.md: D1 「관측 에이전트를 부르는 때와 읽는 것」
- plugins/claude-harness/skills/sdd/references/reflect.md (통째로)
- plugins/claude-harness/skills/sdd/references/flow.md (통째로)
- plugins/claude-harness/docs/terms.md (통째로)
- plugins/claude-harness/skills/sdd/references/interview.md: 「작은 일의 길」
- plugins/claude-harness/agents/rule-auditor.md (통째로)
- plugins/claude-harness/skills/sdd/references/rule-judgment.md (통째로. 스크립트를 돌려 나온 글을 에이전트에 주는 절차의 본보기)
- plugins/claude-harness/skills/sdd/scripts/observe_call.py의 머리 주석(출력 꼴 · 종료 코드)

## 의도

- 채우는 수용 조건: 없음. PRD 「사용자 시나리오와 흐름」의 「회고를 쓰기 앞에 스크립트를 돌리고, 나온 글을 그대로 관측 에이전트에 준다」를 흐름 글에 싣는다. 이 줄이 없으면 스크립트와 에이전트를 부르는 세션이 없다
- 새 낱말을 낱말 장에 더한다
- 작은 일의 길도 막힌 장면 판정을 돈다. 설계는 그 길을 빼지 않았다(지휘가 정함, 2026-12-29). 판정할 장면이 없으면 스크립트가 「부르지 않는다」를 내서 에이전트는 불리지 않는다
- 규칙 감사 에이전트가 관측 줄을 규칙이 쓰인 근거로 세지 않게 한다. 관측 줄은 이미 남은 거절을 다시 본 줄이라, 세면 같은 일이 두 번 세어진다(지휘가 받음, 2026-12-29)

## 작업

글 다섯을 고친다. 아래 새 글자를 줄째로 넣는다. 다른 줄은 고치지 않는다.

1. `plugins/claude-harness/skills/sdd/references/reflect.md`
   - 넣을 자리: `## 1. 회고 1장` 제목 바로 위. 새 절이다

     ```markdown
     ## 0. 막힌 장면 판정

     회고를 쓰기 앞에 한다. 훅이 이 일의 호출을 막은 장면마다, 그 막음이 도움이었는지 방해였는지를 관측 에이전트가 가른다. 결과는 규칙 기록에 관측 줄로 남는다. 회고와 보고에는 옮기지 않는다. 작은 일의 길(`${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/interview.md` 「작은 일의 길」)도 이 절을 돈다.

     1. 워크트리 안에서 `python3 "$(claude-harness root)/skills/sdd/scripts/observe_call.py"`를 돌린다.
     2. 「부르지 않는다」가 나오면 1절로 간다. 종료 2면 나온 오류를 회고의 「확인 결과」에 `막힌 장면 판정 못 함: <오류 한 줄>`로 적고 1절로 간다.
     3. 그 밖에는 나온 글을 고치지 않고 `claude-harness:block-observer`에 준다. 에이전트의 답은 기록 훅이 읽는다. 답을 고치거나 다른 곳에 옮겨 적지 않는다.
     4. 에이전트가 끝나면 1부터 다시 한다. 기록 훅이 관측 줄을 붙였는지 스크립트로 보는 것이다. 다시 돌렸는데 장면이 또 나오고 `COUNTS:` 줄의 「이미 판정된 수」가 앞 실행보다 늘지 않았으면, 에이전트를 더 부르지 않고 회고의 「확인 결과」에 `막힌 장면 판정 못 함: 관측 줄이 안 붙음`을 적고 1절로 간다.
     ```

   - 바꿀 줄(「1. 회고 1장」의 틀 아래, `이 글이 회고에 적으라고 한 줄`로 시작하는 줄)
     - 지금: `이 글이 회고에 적으라고 한 줄(「사고 판정 못 함」 · 「감사 못 함」 · 감사에서 넘친 줄 · 「안 남긴 이유」 · `REFLECT 건너뜀`)은 「확인 결과」에 적는다.`
     - 바꾼 뒤: `이 글이 회고에 적으라고 한 줄(「막힌 장면 판정 못 함」 · 「사고 판정 못 함」 · 「감사 못 함」 · 감사에서 넘친 줄 · 「안 남긴 이유」 · `REFLECT 건너뜀`)은 「확인 결과」에 적는다.`
2. `plugins/claude-harness/skills/sdd/references/flow.md`
   - 바꿀 줄(「모든 단계」 행의 둘째 칸만)
     - 지금: `규칙 기록(판정 · 실림 · 거절)`
     - 바꾼 뒤: `규칙 기록(판정 · 실림 · 거절 · 관측)`
   - 넣을 자리: `| 회고 | 회고 초안 |`로 시작하는 행 바로 위. 두 행이다

     ```markdown
     | 회고 | 장면 파일과 관측 에이전트를 부르는 글 | 장면을 추리는 스크립트(`observe_call.py`) | `block-observer` · 기록 훅(`rule_log.py`) |
     | 회고 | 막힌 장면의 판정 줄 | `block-observer` | 기록 훅(`rule_log.py`). 훅이 걸러 규칙 기록에 관측 줄로 쓴다 |
     ```
3. `plugins/claude-harness/docs/terms.md`
   - 넣을 자리: 표의 마지막 행 아래. 여섯 행이다

     ```markdown
     | 규칙 기록 | 하네스가 이 컴퓨터에 달마다 한 파일로 쌓는 줄 기록. 거절 · 판정 · 실림 · 관측 같은 종류의 줄이 든다 |
     | 훅 기록 | 훅이 끝날 때마다 한 줄씩 남는 탭 나눔 기록. 규칙 기록과 다른 파일이다 |
     | 거절 줄 | 규칙 기록에서 훅이 호출을 막았을 때 남는 줄 |
     | 관측 줄 | 규칙 기록에서 종류가 「관측」인 줄. 막힌 호출과 규칙의 쌍마다 그 막음이 도움이었는지를 적는다 |
     | 관측 에이전트 | 막힌 장면을 읽고 관측 줄의 판정을 내는 에이전트(`block-observer`). 읽기만 한다 |
     | 장면 파일 | 스크립트가 세션 기록에서 막힌 호출과 그 뒤의 호출을 추려 워크트리의 git 폴더 안에 잠깐 두는 파일. 관측 에이전트가 읽고 기록 훅이 지운다 |
     ```

4. `plugins/claude-harness/skills/sdd/references/interview.md`
   - 바꿀 줄(「작은 일의 길」의 4번 줄. 줄의 둘째 문장만 바꾼다)
     - 지금: `` `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/reflect.md` 「1. 회고 1장」을 따르고 그 글의 다른 절은 돌지 않는다. ``
     - 바꾼 뒤: `` `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/reflect.md` 「0. 막힌 장면 판정」과 「1. 회고 1장」을 따르고 그 글의 다른 절은 돌지 않는다. ``
5. `plugins/claude-harness/agents/rule-auditor.md`
   - 바꿀 줄(「절차」 6의 `` `LOG`의 줄 가운데 ``로 시작하는 줄). `판정을 받지 못한 줄이다.` 바로 뒤에 아래 두 문장을 넣는다. 그 줄의 다른 글자는 그대로다
     - 넣을 글자: `` `at` 칸이 「관측」인 줄도 근거로 쓰지 않는다. 규칙이 걸린 일이 아니라 이미 남은 거절을 다시 본 줄이다. ``

6. `plugins/claude-harness/skills/sdd/scripts/observe_call.py`(머리 주석만. step 5에서 멈추는 까닭이 하나 늘었는데 주석에 빠졌다)
   - 머리 주석의 「종료 코드」 줄의 종료 2 목록에 `장면 파일이 든 폴더가 링크`를 더한다. 코드 줄은 고치지 않는다

7. 하네스 레포 `scripts/hook-scenes.py`(장면 하나. 절의 4번을 고친 때 같이 더했다, 지휘 2026-12-29)
   - 에이전트가 답을 넘김 도구(`SubagentHandback`)로 넘기고 훅 입력의 `last_assistant_message`에는 닫는 글만 있는 때에도 관측 줄이 붙는지 본다. Given: 에이전트 기록의 assistant 줄에 `{"type": "tool_use", "name": "SubagentHandback", "input": {"message": <정한 꼴의 답>}}`가 있고 `last_assistant_message`는 정한 꼴이 아닌 한 줄이다. Then: 관측 줄이 붙고 훅 기록은 `pass`다
   - 훅 코드는 고치지 않는다. 기록 훅은 이미 `review_status.report_text()`로 넘김 글을 먼저 읽는다. 이 장면은 그 줄을 지키는 것이다

- 절의 4번은 처음 넘긴 글(「남은 장면」이 0이면 끝)에서 바뀌었다. 처음 글대로면 장면이 30개 이하일 때 관측 줄이 하나도 안 붙어도 회고에 아무것도 안 남았다(구현 세션이 찾음, 지휘가 정함 2026-12-29)
- 스크립트의 출력 글자(「부르지 않는다」 · `COUNTS:` · 「이미 판정된 수」)가 step 3이 만든 실제 출력과 다르면, 글을 고치지 않고 다른 글자를 끝 메시지에 적어 검증 세션에 알린다. 어느 쪽을 맞출지는 검증 세션이 정한다
- 같은 말을 하는 다른 글: 관측 에이전트를 부르라고 시키는 글은 `reflect.md` 한 곳뿐이다. 회고 글의 어느 절을 도는지 따로 적은 글은 `interview.md` 「작은 일의 길」 4번 한 곳이다(찾은 글자: `1. 회고 1장`, 범위: `plugins/`. 나머지 넷은 초안의 자리나 회고의 칸을 가리키는 줄이라 고치지 않는다). `sdd`의 `SKILL.md` 「한 줄 흐름」과 흐름 그림은 고치지 않는다(산출물의 차례만 적는 줄이고 이 절은 산출물을 더하지 않는다)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과 — 검증 세션이 판정한다
- `python3 scripts/hook-scenes.py` 종료 0
- `git diff --numstat <테스트 커밋 sha> -- plugins/claude-harness/skills/sdd/references/reflect.md plugins/claude-harness/skills/sdd/references/flow.md plugins/claude-harness/docs/terms.md plugins/claude-harness/skills/sdd/references/interview.md plugins/claude-harness/agents/rule-auditor.md`의 지운 줄 수(둘째 열)가 파일마다 reflect.md 1 · flow.md 1 · terms.md 0 · interview.md 1 · rule-auditor.md 1이다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다.
2. 검증 세션이 넣은 글자를 위 「작업」의 글자와 글자로 견준다.
3. 결과는 검증 세션이 `phases/observe-judge/index.json`의 이 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지. 위에 적지 않은 줄과 글을 고치지 않는다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 설치된 플러그인 사본은 고치지 않는다.
- `.claude/rules/`와 `CLAUDE.md`를 고치지 않는다.
