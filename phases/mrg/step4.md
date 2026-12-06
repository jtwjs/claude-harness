# Step 4: template-wording

## 읽어야 할 파일

- phases/mrg/index.json step 3 summary(찾은 것)
- plugins/claude-harness/hooks/lib/pr_merge_ok.py `main()`의 꼴 틀 `fix` 자리와 조건 충족 `fix` 자리
- plugins/claude-harness/hooks/block-dangerous-bash.sh 머지 자리의 트랙 쪽 `fix` 문구
- hooks/test.sh 「트랙 쪽 머지(ADR-042)」 케이스 (읽기만)

## 의도

- 채우는 수용 조건: AC-4 — 실제 환경 step에서 PR 번호를 모르는 꼴의 거절 문구가 「조건은 채웠다」고 했다. 그 꼴은 조건을 보지 않았다. 트랙이 이 문구를 보고 지휘에 「조건 충족」으로 보고할 수 있다

## 작업

1. `block-dangerous-bash.sh` 트랙 쪽 `fix` 첫 줄을 `🚫 차단됨: 머지 명령 꼴이 다르다 — <why>`로 바꾼다(지금 고정 글 「조건은 채웠다」 대신 판정기 둘째 줄). 둘째 줄(다시 부른다)은 그대로다
2. `pr_merge_ok.py` 조건을 다 채운 뒤의 `fix` 이유 끝에 ` (조건은 채웠다)`를 붙인다. PR 번호를 못 뽑은 꼴 틀 `fix` 이유 끝에는 ` (조건은 아직 보지 않았다)`를 붙인다
3. 그 밖은 바꾸지 않는다

## Acceptance Criteria

- `verify."$step".test` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: `트랙 꼴 틀: 번호 없는 머지 문구는 조건을 채웠다고 하지 않는다`
  - 비정상 입력: 해당 없음: step 1 테스트가 덮는다
  - 실패 경로: 해당 없음: 문구만 바뀐다
  - 상태 전이: `트랙 고칠 꼴: head 옵션 없는 merge 방식(#193 꼴)은 바른 명령 전체로 거절`(조건은 채웠다 문구)
  - 동시성: 해당 없음

## 금지사항

- 테스트 파일 수정 금지. 두 파일의 그 자리 밖 수정 금지
- 파일은 Edit/Write로만 고친다. 셸로 파일을 쓰지 않는다. 셸 명령 · 커밋 메시지에 머지 명령 글자를 쓰지 않는다
- `~/.claude` 아래를 읽지 않는다
