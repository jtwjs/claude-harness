# Step 5: conductor-merge-question-effort

## 읽어야 할 파일

- CLAUDE.md, docs/flow-2026-12-05/{PRD,ADR}.md (ADR-037 결정 6)
- `plugins/claude-harness/skills/conductor/SKILL.md` (15줄 · 45줄 근처)
- `plugins/claude-harness/skills/conductor/references/decisions.md` (「트랙이 머지」 · 「한 곳」 절, 16~22줄 근처)
- `plugins/claude-harness/skills/conductor/references/dispatch.md` (62줄 근처 effort)
- `plugins/claude-harness/skills/conductor/references/seat.md` (25줄 근처 effort, 39~40줄 세 자리 역할 표)

## 의도

- 채우는 수용 조건: AC-6(하네스 글 쪽) · AC-8(conductor 쪽) · AC-9

## 작업

1. 머지 결정 한 곳: `conductor` SKILL.md 45줄 근처 · `decisions.md` 「트랙이 머지」 · 「한 곳」의 권한 확인 창 줄 · `seat.md` 세 자리 역할 표에서, 자동 머지 조건을 못 채운 PR은 이렇게 읽히게 한다 — 트랙은 머지하지 않고 보고만 한다. 지휘가 채팅에 머지 질문 줄을 쓰고 머지 명령을 직접 불러, 머지 가드 확인 창에서 사용자가 한 번 정한다. 트랙이 승인을 받은 뒤 머지하는 것으로 읽히는 줄이 없게 한다. 조건을 채운 PR을 트랙이 직접 머지하는 줄은 그대로다
2. 질문 자리: `decisions.md` 「한 곳」의 「Inbox에 질문 n개」(20줄 근처)와 「지금 한 곳은 `plannotator` Inbox다 … 이 줄만 되돌린다」(22줄 근처)를 도구 이름 없이 「지휘 자리 문서가 정한 질문 자리」로 바꾼다. 지휘의 결정 질문은 그 질문 자리에 쓰고 사용자는 터미널 보는 칸에서 본다. 근거는 `하네스 레포 ADR-036(하네스 글에 도구 이름을 두지 않는다)`와 같은 이유로 적는다. `conductor/**`의 다른 Inbox · `plannotator` 언급도 같은 뜻이면 같이 바꾼다
3. effort: `dispatch.md` 62줄 근처와 `seat.md` 25줄 근처의 「하네스 레포 ADR-031(역할 effort)」를 「하네스 레포 ADR-037(역할 effort, ADR-031을 바꿈)」로 바꾼다. 값은 옮겨 적지 않는다. `conductor/**`에서 ADR-031을 effort 근거로 가리키는 다른 줄이 있으면 같이 바꾼다(설계서 담당 · 세션 열기 근거로 가리키는 ADR-031은 그대로)
4. `conductor` SKILL.md에 범위 · 보고 형식 · 재시도 상한 · 애매할 때 기본값 중 빠진 것이 있으면 지금 본문이 하는 일에서 뽑아 한 줄씩 더한다(새 규칙을 지어내지 않는다)
- 글 규칙: 평이한 문장. 새로 쓰는 줄에 대문자 경고 · 굵은 글씨 · 🔴 강조를 더하지 않는다
- 머지 명령 글자를 새로 쓰지 않는다. `decisions.md`에 이미 있는 명령 줄은 그대로 둔다

## Acceptance Criteria

- 검증 세션이 판정한다. 구현 세션은 아래 명령을 돌리지 않는다
- `verify."$step".test` 통과
- grep: `plugins/claude-harness/skills/conductor`에서 `Inbox` · `plannotator` 0건, 「ADR-031(역할 effort)」 0건, 「ADR-037」이 `dispatch.md` · `seat.md`에 있다
- `tdd: false` 사유: 글만 바뀐다

## 검증 절차

1. 구현 세션은 테스트 · 판정 스크립트를 돌리지 않는다. 구현을 커밋하고 끝 메시지(커밋 sha 한 줄)를 검증 세션에 보낸다
2. 검증 세션이 판정 스크립트 둘과 위 grep을 돌리고 `phases/flow/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서는 예외다
- 공개 레포다. 사람 이름 · 개인 경로를 쓰지 않는다
