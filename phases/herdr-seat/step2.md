# Step 2: sdd-and-brief-text

브랜치 `feature/herdr-seat`. 검증 세션과 같은 worktree를 차례로 쓴다. step 1이 끝난 뒤 시작한다.

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `.claude/rules/non-obvious-patterns.md`
- `docs/herdr-seat-2026-12-05/{PRD,ARCHITECTURE,ADR}.md`
- `docs/herdr-seat-2026-12-05/DESIGN-DOC.md` 「10. 상세 설계」의 `sdd/SKILL.md:65` · `track-brief.md:17` · `track-brief.md:22` 항목 — 이 step의 정본이다
- `plugins/claude-harness/skills/sdd/SKILL.md` 「구현 세션 열기 (나눔 모드)」 절(60-70줄 근처)
- `plugins/claude-harness/templates/.claude/references/track-brief.md` 표(17줄 「세션 이름」 · 22줄 「구현 세션 여는 법」)

## 의도

- 채우는 수용 조건: AC-1(남은 몫) · AC-4
- 이유: `sdd`의 구현 세션 기본 명령은 숨은 세션 명령이라 지휘가 칸을 비우면 같은 멈춤이 되풀이된다. 기본 명령을 지우고 칸이 비면 지휘에 묻게 한다(ADR-036 결정 5). 템플릿 두 줄은 같은 이유로 고친다(지휘 §6 판정 승인)
- `tdd: false`인 이유: 스킬 · 템플릿 글 변경이고 이 글을 읽는 테스트가 없다(설계서 테스트 계획). 검증 세션이 AC-1 명령과 읽기 대조로 확인한다

## 작업

1. `sdd/SKILL.md` 「구현 세션 열기」의 「명령:」 줄을 이렇게 바꾼다: 지시문 「구현 세션 여는 법」 칸의 명령을 그대로 쓴다. 칸이 비었으면 열지 않고 지휘에 묻는다. 기본 명령은 없다. 근거로 「하네스 레포 ADR-036(트랙 세션은 사람이 보는 칸으로 열고, 하네스 글에는 여는 도구의 이름을 두지 않는다)」을 붙인다. 같은 절의 다른 줄(때 · 이름 · 실패 · 닫기 · 구현 세션은 열지 않음 · 불분명하면)은 고치지 않는다
2. `track-brief.md` 17줄 「세션 이름」 칸에서 「지휘가 `claude --bg -n`으로 열었으면」만 「지휘가 세션 이름을 넘겨 열었으면」으로 바꾼다. 그 줄의 나머지는 그대로 둔다
3. `track-brief.md` 22줄 「구현 세션 여는 법」 칸에서 끝 구절 「비우면 `sdd` 「구현 세션 열기」의 기본 명령을 쓴다」만 「비우면 검증 세션은 구현 세션을 열지 않고 지휘에 묻는다」로 바꾼다
4. 템플릿(`plugins/claude-harness/templates/**`) 안에서 같은 이유(없어진 `sdd` 기본 명령을 가리킴 · 숨은 세션 명령)로 고칠 줄이 더 보이면 같은 기준으로 그 구절만 고치고, 끝 메시지에 파일:줄 목록으로 적는다. 다른 이유의 고침은 하지 않는다
5. 하네스 글 규칙: 강조어 대신 평이한 문장으로 쓰고 뜻은 같게 둔다. 세션 여는 도구의 이름과 명령을 쓰지 않는다
6. 커밋은 하나. 메시지는 파일로 써서 `git commit -F`로 쓴다. 커밋 전에 `bash hooks/test.sh --since HEAD`를 돌린다

## Acceptance Criteria

- `grep -rnE "claude --bg|claude (attach|logs|stop|rm|agents)|backgrounded" plugins/claude-harness` 가 0줄이다(AC-1 전체)
- `grep -rnE "기본 명령을 쓴다|sdd. 기본 명령" plugins/claude-harness` 가 0줄이다(없어진 기본 명령을 가리키는 줄)
- `bash hooks/test.sh --since HEAD`(`verify.$step.test`) 통과. 스킬 · 템플릿 글이 바뀌면 표가 `@docs` 묶음을 고른다
- `verify.typecheck` · `verify.build`는 설정에 없다

## 검증 절차

1. 검증 세션이 `tests_unchanged.py <step 시작 sha>`와 `tests_pass.py`를 차례로 돌린다
2. 검증 세션이 위 grep 두 줄을 돌리고, `sdd` 「구현 세션 열기」를 AC-4와 대조한다. 템플릿 두 줄은 바뀐 구절 밖이 그대로인지 diff로 본다
3. 결과는 검증 세션이 `phases/herdr-seat/index.json`에 적는다. 구현 세션은 적지 않는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정(`hooks/tests/**` · `hooks/test.sh` · `hooks/test-map.tsv`) 금지
- 이 step에서 바꿀 파일은 `sdd/SKILL.md`와 템플릿 안 같은 이유의 줄뿐이다. 템플릿 고침은 구절 단위다(지휘 §6 판정 범위)
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다. `docs/herdr-seat-2026-12-05/`도 구현 세션은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다
- 공개 레포이므로 커밋하기 전에 더한 줄에서 사람 이름 · 실제 경로 · 개인 키 설정 · 띄우기 스크립트 경로를 찾아서 뺀다
