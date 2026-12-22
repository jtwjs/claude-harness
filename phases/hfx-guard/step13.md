# Step 13: review-fix-3

## 의도

- 검증 리뷰의 🟡 하나(알림이 사실과 다른 말을 한다)와 🟢 하나를 고친다. 장면은 검증 세션이 먼저 더해 두었다

## 작업

- `plugins/claude-harness/hooks/lib/identifier_check.py`: 원문 낱말의 gh 안전망으로 걸렸을 때 붙는 알림에서 「(gh 쓰기 명령은 없다)」 단정을 뺀다. 두 경우를 다 안내한다: 「gh 쓰기 명령을 따로 찾지 못했지만 글 안의 gh 낱말 때문에 내보내는 명령으로 봤다. 진짜 gh 쓰기면 걸린 글자를 고치고, 검색이면 검색 도구로 하고 경로는 상대 경로로 적어 다시 부른다」. 판정은 바꾸지 않는다
- `plugins/claude-harness/hooks/lib/identifier_check.py`와 `identifier-check.sh`의 머리 주석에 남는 구멍 하나를 더 적는다(사용자 결정, 질문 18): `$(…)`로 감싼 gh 쓰기(예: `URL=$(gh pr create --body-file <파일>)`)는 조각 읽기가 못 골라 본문 파일을 검사하지 않고 통과한다. 다시 볼 조건: 그 꼴로 본문의 식별자가 나간 일이 한 번이라도 날 때. 코드는 바꾸지 않는다
- `plugins/claude-harness/hooks/lib/commit_sweep.py`: 머리 주석의 남는 구멍 줄에, 주석이 뒤에 붙은 줄은 주석 속 글자로 막히기도 한다고 적는다(예: `git commit -m x # -a`). 코드는 바꾸지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과 · `python3 scripts/hook-scenes.py` 종료 0 (검증 세션이 판정한다)
- `tdd: false`(하네스 레포 ADR-072)

## 금지사항

- step 1 ~ 9의 금지사항과 같다. `scripts/hook-scenes.py`는 고치지 않는다. 올리지 않는다
