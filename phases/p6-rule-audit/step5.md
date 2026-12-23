# Step 5: fix-reader-gaps

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/p6-structure-rules-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-7 · AC-9 (제목을 grep으로 찾아 그 칸만 연다)
- docs/plans/p6-structure-rules-2026-12-23/ARCHITECTURE.md: 「불변 규칙」의 R-3 · R-5
- plugins/claude-harness/skills/harness-gaps/SKILL.md: 「8. 규칙 후보 모으기」의 「때.」 문단과 4번 「묻기」
- plugins/claude-harness/agents/rule-auditor.md: 「절차」 6
- plugins/claude-harness/skills/conductor/references/decisions.md: 「규칙 전체 감사」 묶음

## 의도

- 채우는 수용 조건: AC-7 · AC-9 — 새 맥락 에이전트가 글만 읽고 따라 했을 때 추측해야 했던 곳 가운데, 이 PR이 더한 줄에서 나온 것만 메운다
- tdd: false — 이 레포에는 테스트가 없다(하네스 레포 ADR-072)

## 작업

바꿀 곳은 여섯이다. 적힌 글자만 바꾸고 그 줄의 다른 글자는 그대로 둔다.

1. `plugins/claude-harness/skills/harness-gaps/SKILL.md` 「때.」 문단
   - 지금: `` `rule-auditor`를 한 번 부른다. ``
   - 새 글: `` 1번 「찾기」 앞에 `rule-auditor`를 한 번 부른다. ``
   - 지금: `` `LOG` · `REPO`를 푸는 법은 `${CLAUDE_PLUGIN_ROOT}/skills/conductor/references/decisions.md` 「규칙 전체 감사」에 있다. ``
   - 새 글: `` `RULES` · `LOG` · `REPO`를 푸는 법은 `${CLAUDE_PLUGIN_ROOT}/skills/conductor/references/decisions.md` 「규칙 전체 감사」에 있다. ``
   - 지금: `결과는 후보와 같이 줄마다 묻는다. 「지울 후보」 줄은 마지막으로 쓰인 날을 같이 보인다.`
   - 새 글: `결과는 후보를 다 물은 뒤에 줄마다 묻는다. 감사 표의 행을 그대로 보이고, 표 아래 줄(「지울 후보: 못 잼」 · 「모름: 기록 없음」 · 「근거 없음」)도 같이 보인다. 4번의 일곱 칸은 감사 행에 쓰지 않는다.`
2. 같은 파일 4번 「묻기」의 목록
   - 지금: `   - 겪은 일 · 들어갈 파일 · 바뀔 글 · 추천과 이유`
   - 새 글: `   - 겪은 일 · 들어갈 파일 · 바뀔 글 · 추천과 이유. 겪은 일 · 생긴 까닭 · 일어난 횟수는 후보가 나온 PR의 회고에서 읽는다. 후보의 「이유」를 겪은 일로 옮기지 않는다`
   - 지금: `   - 반례: 바뀔 글의 낱말이 걸리면 안 되는데 걸리는 경우 하나. 그 레포의 실제 파일이나 지난 PR에서 찾는다. 못 찾으면 지어내지 않고 「반례 못 찾음: <찾아본 곳>」이라고 쓴다`
   - 새 글: `   - 반례: 바뀔 글을 글자대로 따르면 막히는데, 막히면 안 되는 일 하나. 바뀔 글의 낱말로 그 레포의 파일과 후보가 나온 PR을 찾는다. 예: 「강제 리셋을 하지 않는다」의 반례는 「자기가 방금 만든, 커밋하지 않은 변경을 버리는 리셋」이다. 못 찾으면 지어내지 않고 「반례 못 찾음: <찾아본 곳>」이라고 쓴다`
   - 지금: `   - 일어난 횟수: 겪은 일이 몇 번 있었는지와 후보가 나온 PR 번호. 셀 수 없으면 「모름」이라고 쓴다. 0으로 쓰지 않는다`
   - 새 글: `   - 일어난 횟수: 회고에 적힌 횟수와 후보가 나온 PR 번호. 회고에 횟수가 없으면 「모름」이라고 쓴다. 0으로 쓰지 않고, 스스로 세어 채우지 않는다`
   - 지금: `   - 규칙을 승인받는 다른 자리(`sdd` 마무리 · 규칙 감사의 결과)도 이 일곱 칸을 보인다. 칸은 이 줄에만 적고, 다른 글은 여기를 가리킨다`
   - 새 글: `   - 규칙 후보를 승인받는 다른 자리(`sdd` 마무리)도 이 일곱 칸을 보인다. 칸은 이 줄에만 적고, 다른 글은 여기를 가리킨다`
3. `plugins/claude-harness/agents/rule-auditor.md` 「절차」 6
   - 지금: `   - 가장 늦은 달 파일과 그 앞 달 파일에 그 id의 줄이 없고 그보다 앞 달 파일에는 있으면 「지울 후보」다.`
   - 새 글: `   - 센 달 파일을 달 차례로 놓는다. 가장 늦은 것과 그 바로 앞 것에 그 id의 줄이 없고 그보다 앞의 것에는 있으면 「지울 후보」다.`
4. `plugins/claude-harness/skills/conductor/references/decisions.md` 「규칙 전체 감사」 묶음
   - 지금: `worktree에서도 원래 레포 폴더의 이름이 나온다. 기록이 적는 이름과 같다(`rule_log.py`의 `Repo`)`
   - 새 글: `보통 레포와 worktree에서는 원래 레포 폴더의 이름이 나오고, 기록이 적는 이름과 같다(`rule_log.py`의 `Repo`). 그 밖의 꼴(공통 폴더 이름이 `.git`이 아님)이면 「없음」으로 넘긴다`
   - 지금: `결과는 규칙 후보 모으기처럼 사용자에게 줄마다 묻는다. 「지울 후보」 줄은 마지막으로 쓰인 날을 같이 보이고,`
   - 새 글: `결과는 감사 표의 행을 그대로 보이며 사용자에게 줄마다 묻고, 표 아래 줄(「지울 후보: 못 잼」 · 「모름: 기록 없음」 · 「근거 없음」)도 같이 보인다. 감사가 표 없이 끝나면 다시 부르지 않고 「감사 못 함: <이유>」 한 줄을 알린다. 「지울 후보」 줄은 마지막으로 쓰인 날을 같이 보이고,`

지금 글자가 파일과 다르면 고치지 않고 다른 곳을 끝 메시지에 적고 멈춘다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 가 실패 0으로 끝난다
- `grep -c '규칙 감사의 결과)도' plugins/claude-harness/skills/harness-gaps/SKILL.md` 가 0이다
- `grep -c '달 차례로' plugins/claude-harness/agents/rule-auditor.md` 가 1이다
- `grep -c '감사 못 함' plugins/claude-harness/skills/conductor/references/decisions.md` 가 1이다
- `grep -rn '반례:' plugins/claude-harness/skills plugins/claude-harness/docs | wc -l` 이 1이다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 판정 스크립트를 돌리지 않는다.
2. 결과는 검증 세션이 `phases/p6-rule-audit/index.json`의 이 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 금지. 위 여섯 곳 밖의 줄은 다듬지 않는다.
- 규칙 파일 · `phases/` · `docs/plans/` · 버전 파일은 고치지 않는다.
- `~/.claude` 아래를 읽지 않는다.
- 커밋 글과 고치는 글에 사람 이름 · 홈 경로 · 지휘 자리의 글을 쓰지 않는다.
