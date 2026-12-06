# Step 2: open-texts

## 읽어야 할 파일

- CLAUDE.md, docs/opn-2026-12-06/{PRD,ARCHITECTURE,ADR}.md, docs/opn-2026-12-06/DESIGN-DOC.md 「10. 상세 설계」 「글 넷」
- plugins/claude-harness/skills/sdd/SKILL.md 「구현 세션 열기 (나눔 모드)」 절(「- 명령:」 줄)
- plugins/claude-harness/skills/conductor/references/dispatch.md 「트랙 세션 열기」 절(범위 셋째 불렛 · 순서 2~3 · 넘길 값 넷 · 「지시문 「구현 세션 여는 법」 칸은」 단락 · 못 열 때)
- plugins/claude-harness/templates/.claude/references/track-brief.md 표의 「구현 세션 여는 법」 행
- plugins/claude-harness/skills/harness-init/SKILL.md 「지휘 자리 모드」 1번
- plugins/claude-harness/scripts/session_open.py — step 1이 만든 스크립트(부르는 꼴 · 종료 코드)

## 의도

- 채우는 수용 조건: AC-7 — 지휘 · 검증 세션 · 사용자가 글에서 스크립트로 여는 법과 칸을 채우는 법을 읽는다. 지시문에는 여는 명령이 없다

## 작업

플러그인 글이라 스크립트는 `"${CLAUDE_PLUGIN_ROOT}/scripts/session_open.py"`로 적는다. 하네스 레포 문서를 가리킬 때는 「하네스 레포」를 붙인다. 결정 근거는 「하네스 레포 ADR-043(세션 여는 명령은 사용자 설정 칸 하나)」로 단다. 여는 도구 이름 · 실제 명령 값은 쓰지 않는다.

1. `sdd/SKILL.md` 「- 명령:」 줄을 바꾼다: `session_open.py render`를 역할 `impl` · 그 구현 세션이 쓸 worktree(`{cwd}`) · 「이름」 줄의 이름 · 지시문 effort 칸의 구현 값 · `<레포>-<트랙>`(`{track}`) · 「<지시문 경로>를 읽고 세션 역할: 구현으로 실행」(`{prompt}`)으로 부르고, 나온 한 줄을 Bash로 부른다. 종료 1(설정 없음)이나 2(틀 틀림)면 열지 않고 출력과 함께 지휘에 묻는다. 기본 명령은 없다는 말은 남긴다. 같은 절의 「불분명하면(지시문과 이 절이 다르거나…)」 줄에서 지시문 언급은 「때가 맞는지 모르면」만 남긴다
2. `dispatch.md` 「트랙 세션 열기」
   - 범위 셋째 불렛 「지시문의 같은 명령으로 대신 연다」 → 「같은 스크립트로 대신 연다」
   - 순서 2 → `session_open.py render`로 명령 한 줄을 얻는다. 순서 3 → 그 줄을 Bash로 불러 사람이 보는 칸을 연다
   - 「넘길 값 넷」 → 「넘길 값」: 기존 넷(폴더 `{cwd}` · 세션 이름 `{name}` · effort `{effort}` · 지시문 `{prompt}`)에 `{track}`(`<레포>-<트랙>`) · `{role}`(나눔 모드 검증 `verify`, 그 밖의 트랙 세션 `solo`)을 더한다. 자리 이름 정본은 하네스 레포 ADR-043이라고 적는다
   - 「지시문 「구현 세션 여는 법」 칸은 지휘가 …」 단락에서 그 칸 문장 둘을 지운다. FE · BE 층마다 · 층 사이 계약 문장은 남긴다
   - 못 열 때 첫 불렛 → 스크립트가 종료 1이면 열지 않고 사용자에게 묻고, `/harness-init` 지휘 자리 모드로 칸을 채우라고 안내한다. 숨은 세션으로 대신 열지 않는다. 종료 2면 이유와 함께 사용자에게 알린다. 「애매할 때 기본값」 불렛 → 스크립트 종료 코드가 0이 아니면 열지 않는다
3. `track-brief.md` 표에서 「구현 세션 여는 법」 행 한 줄을 지운다. 다른 행은 고치지 않는다
4. `harness-init/SKILL.md` 「지휘 자리 모드」 1번 뒤에 단계를 하나 끼운다(뒤 번호를 하나씩 민다. 본문 안 번호 참조 「2번의 종료 1처럼」 · 「5번으로 간다」 등도 같이 고친다)
   - `session_open.py show`가 종료 0이면 지금 틀을 보여 주고 묻지 않는다
   - 종료 1이면 「세션 여는 명령 틀」을 한 줄로 묻는다. 같이 보일 것: 사람이 보는 칸에 Claude 세션을 여는 명령이다 · 자리 여섯과 꼭 있을 셋(하네스 레포 ADR-043) · 자리를 따옴표로 감싸지 않는다
   - 받은 틀을 그대로 보여 주고 🙋 쓰기 승인을 받아 `session_open.py set "<틀>"`로 쓴다. 종료 2면 이유를 알리고 다시 묻는다(같은 이유로 두 번이면 멈춘다 — 이 절의 재시도 상한). 안 쓴다고 하면 쓰지 않고 보고의 「연결 안 함」에 적는다
   - 종료 2(설정의 틀이 틀림)면 이유를 알리고, 파일을 사용자가 고치게 한다(덮어쓰지 않는다)
   - 첫 단락의 「파일은 아래 스크립트만 쓴다. … 지휘 설정(`~/.claude/conductor.json`) …」 목록에 세션 여는 명령 설정도 이 스크립트로만 쓴다는 것을 맞춘다

## Acceptance Criteria

- `verify."$step".test` 통과(문서 묶음) — 검증 세션이 판정한다
- tdd: false 이유: 스킬 글 · 템플릿만 바뀐다. 「필요한 테스트」 (가)~(바)에 드는 동작이 없다(스크립트 동작은 step 1 테스트가 본다)
- AC-7 글 확인: 검증 세션이 `grep -rn '구현 세션 여는 법' plugins/` 0건 · 네 글에 `session_open.py`가 있다 · 도구 이름 없음을 읽어 대조한다

## 검증 절차

1. 검증 세션이 판정 스크립트 둘을 돌리고 AC-7을 대조한다
2. 결과는 검증 세션이 `phases/opn/index.json` step 2에 적는다

## 금지사항

- 테스트 파일 수정 금지. 위 네 파일의 지정한 절 밖 수정 금지(`seat.md` · `session-end.md` · `doorbell.md` 등은 고치지 않는다)
- 쌓기만 하는 기록(`docs/changes/` · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다. 「옛 칸 이름 grep 0」은 `plugins/` 안만 센다
- `~/.claude` 아래를 읽지 않는다
- 파일은 Write/Edit로 고친다. 셸 heredoc을 쓰지 않는다. 머지 명령 글자는 커밋 메시지 · 셸 입력에 쓰지 않는다
