# Step 5: review-docs-lines

`tdd: false` — 글만 바뀐다. 동작은 step 1~3 테스트가 덮고, 이 step은 글 확인(AC-14)과 문서 정합 테스트(@docs) 통과로 판정한다.

## 읽어야 할 파일

- CLAUDE.md, docs/rvg-2026-12-06/{PRD,ARCHITECTURE,ADR}.md (ADR-044 결정 1 · 4 · 5), docs/rvg-2026-12-06/DESIGN-DOC.md 「10. 상세 설계」 「글」
- `plugins/claude-harness/agents/code-reviewer.md` — 「절차」 · 「출력 형식」
- `plugins/claude-harness/skills/sdd/SKILL.md` — 「③ REVIEW」 절
- `plugins/claude-harness/skills/pr-write/SKILL.md` — 「4.6단계」의 심각도 줄 · 머지 가드 줄

## 의도

- 채우는 수용 조건: AC-14 — 리뷰어 · 트랙이 새 꼴과 순서를 글에서 읽는다

## 작업

- `agents/code-reviewer.md`
  - 「절차」 1 앞에 0을 더한다: 리뷰한 커밋 = 시작할 때의 `git rev-parse HEAD`. 장부(`git rev-parse --git-path claude-review.json`, 지금 브랜치 키의 `open`)가 있으면 읽고, 이번 diff에서 번호마다 고쳐졌는지 본다. 장부는 읽기만 한다
  - 「출력 형식」 4 발견 사항: 🔴 · 🟡 · 확인 필요 항목 줄 머리에 `- [<리뷰한 커밋 7자>-<n>]`을 단다(n은 1부터). 🟢는 번호를 달지 않는다
  - 「출력 형식」에 6을 더한다: 마지막 줄 `REVIEW-RESULT <리뷰한 커밋 40자> resolved=<고쳐진 앞 번호를 쉼표로, 없으면 ->`. 끝 훅이 이 줄과 번호 줄만 읽어 `code-review` 상태를 올린다. 줄이 없으면 실패 상태다
- `skills/sdd/SKILL.md` 「③ REVIEW」에 줄을 더한다
  - `code-reviewer` 결과는 끝 훅이 커밋 상태 `code-review`로 올린다(하네스 레포 ADR-044(리뷰 결과는 끝 훅이 커밋 상태로 남긴다)). 결과 알림을 받기 전에 판정하지 않는다. 판정 재료에 결과 원문 첫 줄을 붙인다
  - 상태는 리뷰한 커밋에만 붙는다. 머지 조건이 걸린 마지막 리뷰는 push 뒤 PR 머리에서 부른다. 리뷰 뒤 커밋을 올리면 고친 곳만 보는 리뷰를 다시 부른다(앞 지적은 장부가 든다)
  - 리뷰 체크는 손으로 올리지 않는다(가드가 막는다)
- `skills/pr-write/SKILL.md` 4.6단계
  - 심각도 줄: 심각도는 PR 머리 커밋의 `code-review` 상태 설명에서 읽는다. 상태가 없으면 `미실행`이다
  - 머지 가드 줄: 조건에 「리뷰 체크(`code-review`) 성공」을 더한다(하네스 레포 ADR-044). 없거나 실패면 트랙 쪽 거절 · 지휘 자리 확인 창이다
- 다른 ADR을 가리킬 때 처음 나오는 곳에 괄호로 무엇을 정했는지 한 줄 붙인다. 강조어 대신 평이한 문장으로 쓴다

## Acceptance Criteria

- `verify."$step".test` = `bash hooks/test.sh --since {since}` 통과 — 검증 세션이 판정한다(@docs 묶음)
- 검증 세션이 세 파일을 읽어 위 줄이 다 있는지 대조한다(AC-14)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행하고 세 파일을 읽어 대조한다. 구현 세션은 테스트를 돌리지 않는다.
2. 결과는 검증 세션이 `phases/rvg/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지.
- 세 파일에서 이 일에 닿는 줄 밖은 고치지 않는다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서는 예외다.
- 커밋 메시지 · 셸 명령 · 스킬 글에 머지 명령 글자를 새로 쓰지 않는다.
