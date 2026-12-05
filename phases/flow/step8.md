# Step 8: review-fix-merge-gate

리뷰 1회차 수정 step이다(`sdd` 「③ REVIEW」).

## 읽어야 할 파일

- CLAUDE.md, docs/flow-2026-12-05/{PRD,ADR}.md
- `plugins/claude-harness/hooks/lib/pr_merge_ok.py` 머리 주석(읽기만, 고치지 않는다) — 머지 가드는 다섯 자동 머지 조건 중 셋(규칙 파일 0 · Risk 30 이하 · CI 통과)만 본다
- 머지 줄: `plugins/claude-harness/skills/conductor/SKILL.md` 47줄 근처 · `conductor/references/decisions.md` 15줄(「트랙이 머지」) · 21줄(「한 곳」 머지 줄) 근처 · `conductor/references/seat.md` 39줄(지휘 행) · `templates/.claude/references/track-brief.md` 44줄 근처
- 전체 테스트 줄: `plugins/claude-harness/skills/sdd/SKILL.md` 115줄 근처(「PR 전 전체 테스트」) · `templates/.claude/references/track-brief.md` 14줄(「완료 조건」) · `plugins/claude-harness/skills/sdd-review/SKILL.md` 29줄(「빌드·테스트」 축, 기준 문장)
- `plugins/claude-harness/skills/sdd/SKILL.md` ② IMPLEMENT 4번 · 판정 범위 줄(90줄 근처)
- `plugins/claude-harness/templates/.claude/references/track-brief.md` 21줄(effort 칸)

## 의도

- 채우는 수용 조건: AC-8(승인 경계를 지키게) · AC-1(구현 세션이 다른 길로 테스트를 돌리지 않게) · AC-3(전체 테스트 문장을 하나로) · AC-5(실제 환경 step을 누가 도는지) · AC-6(effort 근거)
- 리뷰 지적: 🔴 머지 가드 확인 창이 안 뜨는 PR이 있다 · 🟡 `commit` 스킬이 구현 세션에서 테스트를 돌린다 · 🟡 전체 테스트를 언제 누가 돌리는지 글마다 다르다

## 작업

1. 머지(🔴): 아래 다섯 곳의 「조건을 못 채운 PR」 문장을 같은 뜻으로 맞춘다. 머지 가드 확인 창은 규칙 파일 · Risk · CI 세 조건만 본다. 그래서 남은 리뷰 지적(🟢 아님)이나 새 맥락 `code-reviewer` 미실행으로 조건을 못 채운 PR이면, 지휘는 채팅의 머지 질문 줄에 사용자 답을 받은 뒤 머지 명령을 부른다. 세 조건 중 하나를 못 채운 PR이면 지금 글대로 머지 명령을 불러 확인 창에서 사용자가 정한다. 어느 쪽이든 사용자가 정하는 것은 한 번이다
   - 위치: `conductor/SKILL.md` 「사용자에게 올리는 현황」 머지 줄 · `decisions.md` 「트랙이 머지」 · `decisions.md` 「한 곳」의 머지 줄 · `seat.md` 지휘 행 · `track-brief.md` 머지 줄과 판정 재료 7번
   - 훅(`pr_merge_ok.py`)은 고치지 않는다. 머지 명령 글자를 새로 쓰지 않는다
2. 구현 세션 커밋(🟡): `sdd/SKILL.md` ② IMPLEMENT 4번에 「구현 세션이 `commit` 스킬로 커밋해도 `verify`의 `test`는 돌리지 않는다(타입 검사 · 린트 · 빌드만)」를 한 문장 더한다. `commit` 스킬 파일은 고치지 않는다(소유 경로 밖)
3. 전체 테스트(🟡): 기준은 `sdd-review` 「빌드·테스트」 축 문장이다(하네스 레포 ADR-025: 전체는 PR CI가 한 번 돈다, CI가 없는 레포면 PR을 열기 직전에 로컬에서 한 번). `sdd/SKILL.md` 「PR 전 전체 테스트」 줄과 `track-brief.md` 「완료 조건」의 전체 테스트 문장을 이 뜻으로 맞춘다. 로컬에서 돌리는 쪽은 검증 세션(하나 모드면 그 세션)이다. 레포가 따로 정한 PR 전 검증이 있으면 그것을 따른다는 문장은 남긴다
4. 실제 환경 step: `sdd/SKILL.md` ② IMPLEMENT 끝(「`tdd: false` step은 …」 줄 근처)에 「`kind: "measure"` step(실제 환경 step 포함)은 구현 세션에 넘기지 않고 검증 세션이 돈다. 실패를 찾으면 수정 step을 만든다」를 한 줄 더한다
5. effort 근거: `track-brief.md` 21줄 effort 칸의 「하네스 레포 ADR-031 참조」를 「하네스 레포 ADR-037(역할 effort, 하네스 레포 ADR-031을 바꿈) 참조」로 바꾼다
- 글 규칙: 평이한 문장. 새로 쓰는 줄에 대문자 경고 · 굵은 글씨 · 🔴 강조를 더하지 않는다. 플러그인 글의 ADR 번호는 매번 「하네스 레포 ADR-NNN」으로 쓴다(`adr-prefix` 테스트가 본다)

## Acceptance Criteria

- 검증 세션이 판정한다. 구현 세션은 테스트를 돌리지 않는다
- `verify."$step".test` 통과
- grep: 다섯 머지 위치에 「답을 받은 뒤」 뜻의 줄이 있다. `sdd/SKILL.md`에 `commit` 스킬 줄 · measure step 줄이 있다. `track-brief.md`에 「ADR-031 참조만」 0건
- `tdd: false` 사유: 글만 바뀐다

## 검증 절차

1. 구현 세션은 테스트 · 판정 스크립트를 돌리지 않는다. 구현을 커밋하고 끝 메시지(커밋 sha 한 줄)를 검증 세션에 보낸다
2. 검증 세션이 판정 스크립트 둘과 위 grep을 돌리고 `phases/flow/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- `plugins/claude-harness/hooks/**` · `plugins/claude-harness/skills/commit/**`는 고치지 않는다
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서는 예외다
- 공개 레포다. 사람 이름 · 개인 경로를 쓰지 않는다
