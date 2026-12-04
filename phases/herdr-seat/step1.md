# Step 1: conductor-pane-text

브랜치 `feature/herdr-seat`. 검증 세션과 같은 worktree를 차례로 쓴다.

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `.claude/rules/non-obvious-patterns.md`
- `docs/herdr-seat-2026-12-05/{PRD,ARCHITECTURE,ADR}.md`
- `docs/herdr-seat-2026-12-05/DESIGN-DOC.md` 「10. 상세 설계」 — 이 step의 정본이다. 파일마다 새 글이 담을 것과 지울 것이 적혀 있다
- `plugins/claude-harness/skills/conductor/references/dispatch.md` 「트랙 세션 열기」 절(35-57줄 근처)
- `plugins/claude-harness/skills/conductor/references/session-end.md` 5번 항목(11줄)

## 의도

- 채우는 수용 조건: AC-1(conductor 글 몫) · AC-2
- 이유: 지휘가 숨은 세션으로 트랙을 열면 승인 창이 안 보여 트랙이 멈춘다. 지휘 글을 「사람이 보는 칸으로 연다, 명령은 지휘 자리 문서」로 바꾼다(ADR-036)
- `tdd: false`인 이유: 스킬 글 변경이고 이 글을 읽는 테스트가 없다(설계서 테스트 계획). 검증 세션이 AC-1 명령과 읽기 대조로 확인한다

## 작업

1. `dispatch.md` 「트랙 세션 열기」 절을 설계서 「10. 상세 설계」의 `dispatch.md` 항목대로 다시 쓴다.
   - 절 제목은 「트랙 세션 열기」로 시작하게 둔다. 다른 글이 `§5 「트랙 세션 열기」`로 가리킨다
   - 담을 것: 범위(지휘는 창구 세션만, 나눔 모드는 검증만, 구현은 검증이 연다, 검증이 못 열면 지휘가 같은 명령으로 대신) · 순서 ①~④ · 넘길 값 넷(폴더 · 세션 이름 · effort · 지시문) · 명령이 없을 때 · 재시도 0회 · 폴더 신뢰 거절 · worktree 기능 안 씀 · 「구현 세션 여는 법」 칸 · 연락(`ListAgents` · `SendMessage` · `notify_when_idle`) · 대기 알림 · 애매할 때 기본값
   - `git -C <레포> worktree add ...` 줄은 그대로 둔다(세션 여는 도구가 아니라 git이다)
   - 지울 것: 숨은 세션 명령이 든 코드 블록 두 개 · 출력 줄과 id 하위 명령 줄 · `· bg` 표시 · 「화면이 없다」 · attach · logs 명령
   - effort를 늘 넘기는 이유 줄(지금 44줄)과 FE · BE 줄(지금 51줄 뒤 절반)은 뜻을 그대로 옮긴다
2. `session-end.md` 5번 항목을 설계서 「10. 상세 설계」의 `session-end.md:11` 항목대로 고친다. 세션 목록은 `ListAgents`로 쓰고, 닫는 방법은 지휘 자리 문서가 정한다고 쓴다. worktree 잠금 문장은 그대로 둔다
3. 하네스 글 규칙(사용자 결정):
   - 범위 · 보고 형식 · 재시도 상한 · 애매할 때 기본값이 글에 있어야 한다
   - 강조어(대문자 경고 · 굵은 글씨 남발 · 🔴) 대신 평이한 문장으로 쓴다. 뜻은 같게 둔다
   - 세션 여는 도구의 이름과 명령(숨은 세션 플래그 · attach · logs · stop · rm · agents 하위 명령 · 터미널 도구 이름 · 띄우기 스크립트 경로)을 쓰지 않는다
   - 탭 이름(트랙 · 뒤)을 쓰지 않는다
   - 다른 하네스 ADR을 가리킬 때 「하네스 레포 ADR-NNN」으로 쓰고, 처음 나올 때 괄호로 무엇을 정했는지 한 줄 붙인다. 이 step에서 새로 가리킬 ADR은 ADR-036(트랙 세션은 사람이 보는 칸으로 열고, 하네스 글에는 여는 도구의 이름을 두지 않는다)이다
4. ADR이 정한 값(effort 값 등)은 옮겨 적지 않고 하네스 레포 ADR-031 참조만 둔다
5. 커밋은 하나. 메시지는 파일로 써서 `git commit -F`로 쓴다. 커밋 전에 `bash hooks/test.sh --since HEAD`를 돌린다

## Acceptance Criteria

- `grep -rnE "claude --bg|claude (attach|logs|stop|rm|agents)|backgrounded" plugins/claude-harness/skills/conductor` 가 0줄이다
- `grep -n "· bg\|화면이 없다" plugins/claude-harness/skills/conductor/references/dispatch.md` 가 0줄이다
- `bash hooks/test.sh --since HEAD`(`verify.$step.test`) 통과. 스킬 글이 바뀌면 표가 `@docs` 묶음을 고른다
- `verify.typecheck` · `verify.build`는 설정에 없다

## 검증 절차

1. 검증 세션이 `tests_unchanged.py <step 시작 sha>`와 `tests_pass.py`를 차례로 돌린다
2. 검증 세션이 위 grep 두 줄을 돌리고, 새 「트랙 세션 열기」를 설계서 「10. 상세 설계」 항목과 하나씩 대조한다(AC-2)
3. 결과는 검증 세션이 `phases/herdr-seat/index.json`에 적는다. 구현 세션은 적지 않는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정(`hooks/tests/**` · `hooks/test.sh` · `hooks/test-map.tsv`) 금지
- 이 step에서 바꿀 파일은 `dispatch.md`와 `session-end.md` 둘뿐이다. `dispatch.md`의 다른 절(§5 앞부분 · scout · 이슈 묶음 · §6)은 고치지 않는다
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다. `docs/herdr-seat-2026-12-05/`도 구현 세션은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다
- 공개 레포이므로 커밋하기 전에 더한 줄에서 사람 이름 · 실제 경로 · 개인 키 설정 · 띄우기 스크립트 경로를 찾아서 뺀다
