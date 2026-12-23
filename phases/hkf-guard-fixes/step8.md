# Step 8: pr-write-merge-line

`tdd: false`(사유: 글 한 줄과 장면 검사의 목록 한 줄이다. 이 레포는 테스트를 두지 않는다, ADR-072). step 5 판정에서 찾은 수정 step이다. step 7(실제 환경)보다 먼저 돈다.

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/hkf-guard-fixes-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-10
- .claude/rules/non-obvious-patterns.md: 「머지 조건을 바꾸면 조건을 따로 적은 글도 같은 PR에서 고친다」 줄
- plugins/claude-harness/skills/pr-write/SKILL.md: 아래 닻 글자가 든 줄 하나만
- scripts/hook-scenes.py: `MERGE_DOCS` · `check_merge` · `paragraph`

## 의도

- 채우는 수용 조건: AC-10. 머지 가드의 조건을 따로 적은 글이 한 곳 더 있다(PR 쓰기 스킬). 그 줄에도 리뷰 기록 조건을 적고, 장면 검사의 사본 목록에 넣어 다음에 빠지지 않게 한다

## 작업

판정 대상의 뜻: 「리뷰 기록 조건을 적었다」는 그 줄에 아래 「넣을 구절」이 글자 그대로 있는 것이다.

1. `plugins/claude-harness/skills/pr-write/SKILL.md`에서 닻 글자 `` - `gh pr merge`는 `block-dangerous-bash`가 그 PR을 읽어 ``로 시작하는 줄을 찾는다. 그 줄의 `글은 `doc-review`) 성공일 때만`을 아래처럼 바꾼다. 「성공」과 「일 때만」 사이에 구절을 넣는 것이다.

   - 지금 글자: ``글은 `doc-review`) 성공일 때만``
   - 새 글자: ``글은 `doc-review`) 성공 · 그 리뷰 체크마다 이 컴퓨터의 리뷰 기록이 있음(리뷰 장부에 PR 머리 커밋을 리뷰하고 체크를 올린 줄이 있고 남은 지적이 없다. 다른 컴퓨터에서 리뷰한 PR은 기록이 없어 저절로 머지되지 않는다, 하네스 레포 ADR-112)일 때만``

   넣는 구절은 step 5에서 글 셋에 넣은 것과 글자가 같다. 그 줄의 다른 글자는 바꾸지 않는다.

2. `scripts/hook-scenes.py`의 `MERGE_DOCS` 목록에 한 항목을 더한다: 파일 `plugins/claude-harness/skills/pr-write/SKILL.md`, 닻은 그 줄의 머리 글자(위 닻 글자)다. 목록 위 주석이 글의 수를 말하면(「글 넷」) 수를 맞춘다. 사본 검사가 내는 글의 수를 적은 다른 줄(자체 점검의 글 등)이 있으면 같이 맞춘다. 장면은 더하거나 바꾸지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `grep -c '그 리뷰 체크마다 이 컴퓨터의 리뷰 기록이 있음' plugins/claude-harness/skills/pr-write/SKILL.md`가 1이다
- `git diff --name-only <넘김 sha>`가 위 두 파일뿐이다. PR 쓰기 스킬 파일은 더한 줄 1 · 지운 줄 1이다
- `python3 scripts/hook-scenes.py` 종료 0이고 끝 줄의 사본 짝 수가 하나 늘었다. 검증 세션이 돌린다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다.
2. 검증 세션이 PR 쓰기 스킬의 그 줄에서 구절을 뺀 사본으로 장면 검사를 돌려 어긋남이 나는지 본다.
3. 결과는 검증 세션이 `phases/hkf-guard-fixes/index.json`의 이 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 금지. PR 쓰기 스킬의 다른 줄(「누가 머지하나」 줄 포함)은 고치지 않는다. 그 줄은 트랙이 스스로 보는 조건이고 머지 가드의 조건 목록이 아니다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 규칙 파일(`CLAUDE.md` · `.claude/rules/**`)은 고치지 않는다.
