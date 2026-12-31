# Step 1: trap-form

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/plugin-stage-log-2026-12-30/PRD.md: 「무엇을」 · 「수용 조건」의 AC-69 · AC-70 · AC-71
- docs/plans/plugin-stage-log-2026-12-30/ARCHITECTURE.md: 「코드 지도」의 `.claude/rules/` 줄
- docs/plans/plugin-stage-log-2026-12-30/ADR.md: D10
- plugins/claude-harness/templates/.claude/rules/non-obvious-patterns.md · plugins/claude-harness/templates/.claude/rules/rule-writing.md · .claude/rules/dotfiles-non-obvious-patterns.md

## 의도

- 채우는 수용 조건: AC-70, AC-71의 이 세 파일, AC-69의 앞 절반. 함정 파일의 줄도 다른 규칙처럼 id로 읽혀야 판정이 본다.

## 작업

꼴 `[영역]`을 적은 글은 레포에 셋뿐이다(`git grep -nF '[영역]'`, `docs/plans/` 빼고 3줄). 셋을 같이 바꾼다.

1. `plugins/claude-harness/templates/.claude/rules/non-obvious-patterns.md`와 `.claude/rules/dotfiles-non-obvious-patterns.md`의 「형식」 코드 블록 안의 한 줄
   - 지금: `- **[영역]** 무엇을 하면 안 되는가 — 왜(어떤 사고가 났는가). (`파일:라인`)`
   - 새 글: `- **[id]** 무엇을 하면 안 되는가 — 왜(어떤 사고가 났는가). (`파일:라인`)`
2. 같은 두 파일에서 그 코드 블록을 닫는 줄 뒤에 빈 줄 하나를 두고 아래 한 줄을 더한다

   ```
   id는 `local-<영역>-<뜻>`이다(예: `local-shell-exit-code`). 지켰는지가 코드에 안 남으면 id 뒤에 `(사람)`을 붙인다. 옛 `[영역]` 꼴의 줄은 그대로 둔다. 새 줄부터 이 꼴로 쓴다.
   ```

3. `plugins/claude-harness/templates/.claude/rules/rule-writing.md`의 「쓰는 것」 첫 줄 끝 문장
   - 지금: `함정 파일(`non-obvious-patterns.md`)의 줄은 id 대신 그 파일 「형식」의 `[영역]` 꼴로 쓴다.`
   - 새 글: `함정 파일(`non-obvious-patterns.md`)의 줄은 그 파일 「형식」의 꼴로 쓴다.`
4. `plugins/claude-harness/templates/.claude/rules/non-obvious-patterns.md`의 시드 다섯 줄의 머리만 바꾼다

| 지금 머리 | 새 머리 | 그 뒤의 글(앞부분, 안 바뀜) |
|---|---|---|
| `- **[셸 · 검증]** ` | `- **[shell-pipe-exit-code]** ` | 검증 명령을 `(막대) grep`·`(막대) tail`에 물린 채 `$?`로 통과를… |
| `- **[셸 · zsh]** ` | `- **[shell-zsh-no-split]** ` | 변수에 담은 여러 단어 명령(`TASKS="compileKotlin co… |
| `- **[셸 · 검증]** ` | `- **[shell-subst-exit-code]** ` | `cmd "$(스크립트)"`처럼 다른 명령의 출력을 인자로 바로 넣지 않… |
| `- **[CI]** ` | `- **[ci-missing-check]** (사람) ` | 머리 커밋에 체크가 없는 것을 통과로 읽지 않는다. 경로별로 도는 CI는… |
| `- **[찾기]** ` | `- **[search-zero-scope]** (사람) ` | 찾기 결과로 「없다」 · 「0건」이라고 적을 때는 찾은 글자와 찾은 범위… |

5. `.claude/rules/dotfiles-non-obvious-patterns.md`의 다섯 줄의 머리만 바꾼다. `**[동기화]**` 줄은 그대로 둔다(절차라 코드로 못 가른다)

| 지금 머리 | 새 머리 | 그 뒤의 글(앞부분, 안 바뀜) |
|---|---|---|
| `- **[셸 · 검증]** ` | `- **[shell-pipe-exit-code]** ` | 검증 명령을 `(막대) grep`·`(막대) tail`에 물린 채 `$?`로 통과를… |
| `- **[셸 · zsh]** ` | `- **[shell-zsh-no-split]** ` | 변수에 담은 여러 단어 명령(`TASKS="compileKotlin co… |
| `- **[터미널 · 보안]** ` | `- **[local-terminal-strip-c1]** ` | 바깥 글(문서 · 대화 · 파일 이름)을 터미널에 그릴 때 C0(U+00… |
| `- **[셸 · 터미널]** ` | `- **[local-terminal-write-all]** ` | 큰 출력을 `os.write` 한 번으로 쓰지 않는다. SIGWINCH가… |
| `- **[터미널 화면]** ` | `- **[local-terminal-new-text]** ` | 화면이 바뀌었는지를 글로 판정할 때는 바꾸기 전 화면에 없던 글을 찾는다… |

- 머리 칸(`paths:` · `checked:`)은 안 고친다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `python3 plugins/claude-harness/scripts/rule_index.py --template check` 종료 0, 오류 0 · 알림 0
- `python3 plugins/claude-harness/scripts/rule_index.py check` 종료 0, 오류 0 · 알림 0
- `git grep -nF '[영역]' -- ':!docs/plans' ':!phases' ':!scripts/hook-scenes.py'` 가 새로 더한 한 줄씩 두 줄만 낸다
- `tdd: false`(사유: ADR-072. 규칙 글이고, 섞인 파일의 장면은 검증 세션이 `scripts/hook-scenes.py`에 넘기기 전에 커밋한다)

## 검증 절차

1. 검증 세션이 위 명령을 실행한다. 구현 세션은 테스트와 판정 스크립트를 돌리지 않는다. `verify.test`(문법 검사)와 `rule_index.py`는 돌려도 된다.
2. 결과는 검증 세션이 `phases/rule-ids/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정(`scripts/hook-scenes.py` 포함) 금지.
- 규칙 줄의 문장을 고치지 않는다. 띄어쓰기 · 낱말 · 날짜도 그대로다. 고치고 싶은 문장이 보이면 고치지 않고 검증 세션에 한 줄로 알린다.
- 쌓기만 하는 기록(`docs/plans/` · `docs/adr/` · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래를 읽지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
