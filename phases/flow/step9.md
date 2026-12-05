# Step 9: review-fix-merge-any

리뷰 2회차 수정 step이다(`sdd` 「③ REVIEW」). step 8에서 고친 머지 문장의 기준을 뒤집는다.

## 읽어야 할 파일

- `plugins/claude-harness/skills/conductor/SKILL.md` 47줄 근처(「사용자에게 올리는 현황」 머지 줄)
- `plugins/claude-harness/skills/conductor/references/decisions.md` 15줄(「트랙이 머지」) · 21줄(「한 곳」 머지 줄) 근처
- `plugins/claude-harness/skills/conductor/references/seat.md` 39줄(지휘 행)
- `plugins/claude-harness/templates/.claude/references/track-brief.md` 44줄(머지 줄) · 68줄(판정 재료 7번) 근처

## 의도

- 채우는 수용 조건: AC-8 — 승인 경계가 새지 않게
- 리뷰 지적(🟡): 지금 글은 「리뷰 지적 · `code-reviewer` 조건만 못 채웠으면 채팅 답 먼저」라서, 세 조건(규칙 파일 · Risk · CI)도 같이 못 채운 PR은 바로 머지 명령으로 간다. 보고와 머지 사이에 CI가 통과하면 가드가 확인 창 없이 통과시켜, 리뷰 지적이 남은 PR이 사용자 답 없이 머지된다

## 작업

1. 다섯 곳의 기준을 이 뜻으로 바꾼다: 남은 리뷰 지적(🟢 아님)이나 새 맥락 `code-reviewer` 미실행 중 하나라도 있으면(세 조건과 상관없이) 지휘는 채팅의 머지 질문 줄에 사용자 답을 받은 뒤 머지 명령을 부른다. 그 둘은 채웠고 세 조건 중 하나만 못 채웠으면 머지 명령을 불러 확인 창에서 사용자가 정한다. 어느 쪽이든 사용자가 정하는 것은 한 번이다
   - 「만 못 채웠으면」 · 「만 못 채운」 · 「으로만 못 채운」 같은 「만」 기준 문장이 다섯 곳에 남지 않게 한다
   - 「머지 가드 확인 창은 규칙 파일 · Risk · CI 세 조건만 본다」 문장은 그대로 둔다
- 훅(`pr_merge_ok.py`)은 고치지 않는다. 머지 명령 글자를 새로 쓰지 않는다
- 글 규칙: 평이한 문장. 새로 쓰는 줄에 대문자 경고 · 굵은 글씨 · 🔴 강조를 더하지 않는다. 플러그인 글의 ADR 번호는 「하네스 레포 ADR-NNN」으로 쓴다

## Acceptance Criteria

- 검증 세션이 판정한다. 구현 세션은 테스트를 돌리지 않는다
- `verify."$step".test` 통과
- grep: 다섯 곳에 「하나라도」 뜻의 줄이 있고, 머지 문맥의 「만 못 채」 0건
- `tdd: false` 사유: 글만 바뀐다

## 검증 절차

1. 구현 세션은 테스트 · 판정 스크립트를 돌리지 않는다. 구현을 커밋하고 끝 메시지(커밋 sha 한 줄)를 검증 세션에 보낸다
2. 검증 세션이 판정 스크립트 둘과 위 grep을 돌리고 `phases/flow/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- `plugins/claude-harness/hooks/**` · `plugins/claude-harness/skills/commit/**`는 고치지 않는다
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- 공개 레포다. 사람 이름 · 개인 경로를 쓰지 않는다
