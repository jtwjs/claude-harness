# Step 2: repo-rule-ids

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/plugin-stage-log-2026-12-30/PRD.md: 「무엇을」 · 「수용 조건」의 AC-68 · AC-71
- docs/plans/plugin-stage-log-2026-12-30/ARCHITECTURE.md: 「코드 지도」의 `.claude/rules/` 줄
- docs/plans/plugin-stage-log-2026-12-30/ADR.md: D10
- .claude/rules/non-obvious-patterns.md

## 의도

- 채우는 수용 조건: AC-68, AC-71의 이 파일. 이 레포에 id가 하나도 없어 지침 판정이 늘 비었다.

## 작업

바뀐 코드나 글만 보고 지킴과 어김을 가를 수 있는 줄 23개에만 id를 단다. 나머지 13줄은 절차나 읽는 법이라 그대로 둔다. id는 굵은 첫 문장 앞에 붙이고, 굵은 표시와 문장은 그대로 둔다.

1. `.claude/rules/non-obvious-patterns.md`의 제목 줄 뒤, 빈 줄 하나를 두고 아래 한 줄을 넣고 다시 빈 줄을 둔다

   ```
   바뀐 코드나 글만 보고 지켰는지 가를 수 있는 줄에는 앞에 `**[local-<영역>-<뜻>]**`을 붙인다. 붙은 줄만 규칙 판정이 본다. 한 번 붙인 이름은 바꾸지 않는다.
   ```

2. 23줄의 머리만 바꾼다. 「지금 머리」는 모두 `- `이고, 그 뒤에 굵은 첫 문장이 온다

| 지금 머리 | 새 머리 | 그 뒤의 글(앞부분, 안 바뀜) |
|---|---|---|
| `- ` | `- **[local-scene-call-limit]** ` | **훅의 시간 제한을 보는 테스트나 장면에서 전체 마감을 호출 하나의 제… |
| `- ` | `- **[local-git-test-files-diff]** ` | **테스트 파일 변경은 `git diff --name-only` 기본값으… |
| `- ` | `- **[local-shell-no-case-in-subst]** ` | **셸 스크립트의 `$(...)` 안에서는 `case`를 쓰지 않는다.*… |
| `- ` | `- **[local-git-no-private-lines]** ` | **커밋하기 전에 더한 줄을 확인하고, 사람 이름 · 개인 컴퓨터의 실제… |
| `- ` | `- **[local-docs-merge-conditions-same-pr]** ` | **머지 조건을 바꾸면 코드와 `plugins/claude-harness… |
| `- ` | `- **[local-git-count-deleted-numstat]** ` | **지운 줄 수를 `git diff (막대) grep -c '^-[^-]'` … |
| `- ` | `- **[local-path-symlink-pair]** ` | **저장 폴더 안 링크를 막을 때는 후보 파일만이 아니라 그 파일에서 이… |
| `- ` | `- **[local-docs-moved-rule-paths]** ` | **규칙 줄을 다른 파일로 옮길 때는 글자뿐 아니라 받는 파일의 `pat… |
| `- ` | `- **[local-css-number-unit]** ` | **CSS가 단위 없는 숫자로 받는 변수(`calc(var(--w) * … |
| `- ` | `- **[local-css-step-svg-transform]** ` | **넘기기 틀(`plugins/claude-harness/skills/t… |
| `- ` | `- **[local-eval-denied-not-absent]** ` | **`claude -p --permission-mode dontAsk`로… |
| `- ` | `- **[local-git-isolate-credentials]** ` | **`GIT_TERMINAL_PROMPT=0` · 빈 전역 설정만으로는 … |
| `- ` | `- **[local-docs-report-frame-same-pr]** ` | **정본 글이 내는 개수 · 꼴(카드 장수 · 결과 줄 수 등)을 바꾸면… |
| `- ` | `- **[local-docs-old-path-in-plugin]** ` | **개발 쪽 파일을 옮기거나 지우면 플러그인 글에서도 옛 경로를 찾는다.… |
| `- ` | `- **[local-path-repo-marker]** ` | **하네스 레포에서만 도는 점검은 흔한 파일 이름으로 가르지 않는다.**… |
| `- ` | `- **[local-path-unknown-cwd]** ` | **경로를 판정하는 가드에서 지금 폴더를 풀 수 없으면 앞 값을 이어 쓰… |
| `- ` | `- **[local-hook-literal-not-parsed]** ` | **「이 명령이 push인가」처럼 명령이 하는 일로 막는 훅은 셸 명령을… |
| `- ` | `- **[local-scene-two-per-exception]** ` | **막거나 세는 규칙에 예외를 더하면, 고치기 전과 후를 견주는 장면을 … |
| `- ` | `- **[local-git-ask-remote]** ` | **추적 브랜치(`refs/remotes/*`)를 「이미 나갔다」의 근거… |
| `- ` | `- **[local-record-after-start]** ` | **이름으로 다른 곳의 기록을 찾을 때는 그 일을 시작한 시각 뒤의 것만… |
| `- ` | `- **[local-docs-example-with-ban]** ` | **에이전트에게 「원문을 옮기지 않는다」고만 시키지 않는다.** 바꿔 쓴… |
| `- ` | `- **[local-path-git-top]** ` | **「대상 레포 안」은 받은 폴더가 아니라 git 최상위 폴더로 판정한다… |
| `- ` | `- **[local-path-double-extension]** ` | **확장자로 글 · 코드를 가를 때는 이중 확장자(`.md.tmpl` 대… |

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `python3 plugins/claude-harness/scripts/rule_index.py check` 종료 0, 오류 0 · 알림 0
- `python3 plugins/claude-harness/scripts/rule_index.py for plugins/claude-harness/hooks/hooks.json` 의 마지막 줄에 id 23개
- `python3 plugins/claude-harness/scripts/rule_index.py for dotfiles/herdr/seat/seat.py` 의 마지막 줄에 id 28개
- `tdd: false`(사유: ADR-072. 규칙 글이다)

## 검증 절차

1. 검증 세션이 위 명령을 실행한다. 구현 세션은 테스트와 판정 스크립트를 돌리지 않는다. `verify.test`(문법 검사)와 `rule_index.py`는 돌려도 된다.
2. 결과는 검증 세션이 `phases/rule-ids/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정(`scripts/hook-scenes.py` 포함) 금지.
- 규칙 줄의 문장을 고치지 않는다. 띄어쓰기 · 낱말 · 날짜도 그대로다. 고치고 싶은 문장이 보이면 고치지 않고 검증 세션에 한 줄로 알린다.
- 쌓기만 하는 기록(`docs/plans/` · `docs/adr/` · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래를 읽지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
