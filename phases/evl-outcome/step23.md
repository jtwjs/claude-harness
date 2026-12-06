# Step 23: overlap-graders-fix (step 7 뒤 · step 8 전)

## 읽어야 할 파일

- docs/evl-2026-12-06/CRITERIA.md 「outcome-conductor-overlap 빈 세션 재초안」(확정 ✅)
- evals/outcome-conductor-overlap/graders/c1.md ~ c4.md (고칠 파일)

## 의도

- 채우는 수용 조건: AC-9(재료). ㉮ 파일럿에서 두 쪽 답이 모두 공용 파일을 건드리지 않는 해법으로 c1~c3에 함께 떨어졌다. 사용자가 확정한 빈 세션 재초안으로 바꾼다(ADR-020 갱신 절)
- tdd: false 이유: eval 재료다

## 작업

- `c1.md` ~ `c4.md` 본문을 확정 4줄로 글자 그대로 바꾼다. frontmatter(`type: llm`, focus 없음)는 그대로 둔다. `fired.md`와 다른 case는 고치지 않는다

## Acceptance Criteria

- `verify."$step".test`(`bash hooks/test.sh --since {since}`) 통과 — 검증 세션이 판정한다
- `python3 -I evals/check_outcome.py` 종료 0 · 형식 확인 OK · 채점기 4개가 확정본과 글자 그대로 같다 — 검증 세션이 본다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- 구현 세션은 eval을 돌리지 않는다
- 커밋 메시지에 머지 명령 글자를 쓰지 않는다
