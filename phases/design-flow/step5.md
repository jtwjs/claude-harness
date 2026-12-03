# Step 5: track-templates

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/design-flow-2026-12-02/{DESIGN-DOC,PRD,ARCHITECTURE,ADR}.md` (설계서 「10. 상세 설계」 step 5 행 · ADR-031 「결정」 2 · 4)
- 고칠 파일: `plugins/claude-harness/templates/.claude/references/track-brief.md` · `plugins/claude-harness/templates/.claude/references/tracks.md`
- `plugins/claude-harness/skills/sdd/SKILL.md` 「구현 세션 열기」 · `plugins/claude-harness/skills/conductor/references/dispatch.md` 「트랙 세션 열기」(step 3 · 4. 가리키기만 한다)

## 의도

- 채우는 수용 조건: AC-7(지시문 틀 · 트랙 틀 부분)
- 이유: 지휘가 채워 넘기는 지시문과 레포에 깔리는 트랙 표가 바뀐 흐름과 같은 말을 해야 한다.
- `tdd: false`: 글만 바뀐다. 리뷰에서 수용 조건과 대조한다.

## 작업

평범한 문장으로 쓴다. 특정 터미널 도구 이름을 쓰지 않는다. 값은 `ADR-031`을 가리킨다.

1. `track-brief.md`
   - 「설계서」 행: 「설계서의 레포 기준 상대 경로(`docs/<기능-날짜>/DESIGN-DOC.md`). 창구 세션이 쓴다. 설계 전이면 「이 세션이 쓴다」」로 바꾼다. 지휘 자리 절대 경로 문장을 지운다.
   - 「effort」 행의 「하네스 ADR-019 E1 참조」를 「하네스 ADR-031 참조」로.
   - 「세션 역할」 행: 나눔 모드면 지휘는 검증 세션에만 이 지시문을 넘기고, 검증 세션이 같은 지시문을 「세션 역할: 구현」으로 바꿔 구현 세션에 넘긴다.
   - 「effort」 행 아래 새 행 「구현 세션 여는 법」: 「나눔 모드에서 검증 세션이 구현 세션을 여는 명령. 지휘가 지금 환경에 맞게 채운다. 비우면 `sdd` 「구현 세션 열기」의 기본 명령을 쓴다」.
   - 「보고할 곳」 행: 구현 세션은 검증 세션에 보고한다는 구절을 더한다.
   - 「진행 방식」 첫 불렛: 「요구사항(설계서 최종본)은 끝난 상태로 온다 …」를 「설계서는 이 세션이 레포 기능 폴더에 처음부터 쓴다(나눔 모드는 검증 세션). 설계 결정(스키마 · API 계약 · 에러 처리 · 삭제 · 보안)은 혼자 정하지 않고 설계서 「9. 열린 질문」 표에 적어 지휘에 경로와 개수를 보고한다. 최종본 승인 전에는 구현 파일을 고치지 않고, 「정할 것」이 0이 돼야 구현을 시작한다(관문 둘, ADR-031)」로 바꾼다.
2. `tracks.md` 세션 종류 표: 검증 행 「언제 닫나」 = 「PR 병합 뒤 worktree와 같이(지휘가 닫는다)」, 구현 행 = 「검증 세션이 열고 닫는다」. 표 아래 문단 「검증은 계획 · 테스트 · 리뷰 · 회고 · PR을」을 「검증은 설계서 · 계획 · 테스트 · 리뷰 · 회고 · PR과 구현 세션 열고 닫기를」로.

## Acceptance Criteria

- `bash hooks/test.sh --since <브랜치 시작점>` 통과(`template-drift` 포함)
- `grep -n '지휘 자리). 경로는 비공개' plugins/claude-harness/templates/.claude/references/track-brief.md` 0건
- `grep -n '구현 세션 여는 법' plugins/claude-harness/templates/.claude/references/track-brief.md` 1건

## 검증 절차

1. 위 AC 명령을 실제 실행한다.
2. `docs/design-flow-2026-12-02/ARCHITECTURE.md` 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/design-flow/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래를 읽지 않는다.
- 끝 보고 다섯 값을 넣지 않는다.
- 레포에 사람 이름 · 실제 홈 경로 · 지휘 자리 내용을 쓰지 않는다.
- 멈춤 조건: 문서에 없는 설계 결정이 필요하면 멈추고 이유를 검증 세션에 보낸다.
