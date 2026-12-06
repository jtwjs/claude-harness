# Step 5: text-not-merge

## 읽어야 할 파일

- phases/mrg/index.json `reviews` 1회차 🟡
- plugins/claude-harness/hooks/lib/pr_merge_ok.py `main()`의 꼴 틀 `fix` 자리(`target()`이 None일 때)
- plugins/claude-harness/hooks/block-dangerous-bash.sh 머지 자리 트랙 쪽 분기
- hooks/test.sh 「트랙 글자만」 케이스 (읽기만)

## 의도

- 채우는 수용 조건: AC-4 보강 — 리뷰 1회차에서 여러 줄 heredoc 커밋 메시지 · PR 본문 안 머지 글자가 트랙 쪽에서 머지 꼴 틀 문구로 거절됐다. 커밋하려던 트랙에게 머지를 시키는 문구다. 지휘 결정(2026-12-06): 이번에 고친다

## 작업

1. `pr_merge_ok.py`: `target()`이 None일 때, 명령을 줄바꿈 · `&&` · `||` · `;` · `|`로 나눈 조각 가운데 앞 공백을 뺀 머리가 `gh pr merge`(낱말 경계)로 시작하는 조각이 하나라도 있으면 지금처럼 꼴 틀 `fix`다. 하나도 없으면 새 kind `text`를 낸다: 첫 줄 `text`, 둘째 줄 `머지 명령이 아닌 글에 머지 글자가 있다`. gh를 부르지 않는다. 종료 1
2. `block-dangerous-bash.sh` 트랙 쪽: kind가 `text`면 표준 오류 두 줄 `🚫 차단됨: 머지 명령이 아닌 글에 머지 글자가 있다` / `   긴 글은 파일(Write · -F/--body-file)로 넘긴다`. `HOOK_RESULT=blocked HOOK_DETAIL=pr-merge-text; exit 2`. 지휘 자리 · 설정 없음은 지금처럼 ask(이유 칸은 둘째 줄)
3. 판정기 docstring과 머지 자리 주석에 `text`를 한 줄씩 더한다. 그 밖은 바꾸지 않는다

## Acceptance Criteria

- `verify."$step".test` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: 해당 없음: step 1 테스트가 덮는다
  - 비정상 입력: `트랙 글자만: 여러 줄 커밋 메시지의 머지 글자는 머지를 시키지 않고 파일로 넘기라고 거절`
  - 실패 경로: 해당 없음
  - 상태 전이: `트랙 꼴 틀: 머지 명령 둘을 이으면 꼴 틀로 거절`(조각 머리가 머지면 꼴 틀 그대로)
  - 동시성: 해당 없음

## 금지사항

- 테스트 파일 수정 금지. 두 파일의 그 자리 밖 수정 금지
- 파일은 Edit/Write로만 고친다. 셸로 파일을 쓰지 않는다. 셸 명령 · 커밋 메시지에 머지 명령 글자를 쓰지 않는다
- `$(...)` 안에서 `case`를 쓰지 않는다(macOS bash 3.2)
- `~/.claude` 아래를 읽지 않는다
