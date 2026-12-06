# Step 3: real-env-merge-guard

## 읽어야 할 파일

- docs/mrg-2026-12-06/PRD.md 「수용 조건」
- plugins/claude-harness/hooks/block-dangerous-bash.sh · lib/pr_merge_ok.py (step 1 뒤)

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-3 · AC-6 · AC-7 · AC-9 — 고친 훅에 실제 PR 번호로 여러 꼴의 머지 명령을 넣어 결정과 문구를 본다(리뷰 앞 실제 환경 step, 하네스 레포 ADR-037). 실제 머지는 하지 않는다

## 작업

- kind: measure · 검증 세션이 돈다. 레포 파일을 바꾸지 않는다
1. 훅 스크립트를 직접 부른다(stdin에 `{"tool_input":{"command":...}}`). gh는 진짜다. 명령 글자는 스크래치 파일 안 문자열로 둔다
2. 자리 둘: 트랙 쪽(이 worktree, 진짜 지휘 설정) · 지휘 자리(임시 지휘 설정 `CLAUDE_CONDUCTOR_CONFIG`의 seat를 임시 폴더로 두고 그 폴더에서)
3. PR 둘: 이미 머지된 PR 하나(#193) · 열린 PR 하나(이 트랙 PR, 없으면 다른 열린 PR)
4. 꼴: head 옵션 없는 merge 방식(#193 꼴) · 거절 문구의 명령 다시 넣기 · 바른 꼴 · 머리 다름 · 번호 없음
5. 결과마다 종료 코드 · 표준 출력 · 표준 오류를 `summary`에 적는다. 실패를 찾으면 수정 step을 만든다

## Acceptance Criteria

- 꼴마다 결과가 summary에 있다. 실패 0이면 completed
- tdd: false 이유: 측정 step이다

## 금지사항

- 실제 머지 금지(훅 스크립트만 부른다). 레포 파일 수정 금지
- `~/.claude` 아래를 읽지 않는다(지휘 설정은 훅이 읽는다)
