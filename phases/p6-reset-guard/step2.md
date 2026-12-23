# Step 2: review-row-time

## 읽어야 할 파일

- CLAUDE.md
- docs/hook-authoring.md
- plugins/claude-harness/hooks/lib/review_status.py: `main()`에서 `reviews.append(...)` 하는 줄과 `mark()`
- plugins/claude-harness/hooks/lib/rule_log.py: `now()`와 `"t": now().isoformat(timespec="seconds")`(시각 꼴의 본)

## 의도

- 리뷰 장부의 리뷰 줄에 시각 칸을 더한다. 읽는 쪽은 나중의 관측 도구이고 지금 하네스 안에는 없다
- 채우는 수용 조건: AC-14. 불변 규칙 R-4(칸 하나만 더한다. 있는 칸 `sha` · `role` · `new` · `resolved` · `posted`의 이름과 뜻은 바꾸지 않는다)
- tdd: false — 이 레포에는 테스트가 없다(하네스 레포 ADR-072)

## 작업

판정 낱말

- 시각 칸: 리뷰 줄의 `t`. 값은 훅이 장부에 그 줄을 쓰는 때다. 꼴은 규칙 기록의 `t`와 같다: 지역 시간대가 붙은 초 단위 ISO 8601 글자
- 옛 줄: `t`가 없는 줄. 그대로 둔다. 채우지 않는다

1. `plugins/claude-harness/hooks/lib/review_status.py`에서 리뷰 줄을 붙이는 자리에 `t`를 더한다. `rule_log`를 불러오지 않는다(`rule_log`가 `review_status`를 불러와서 돈다). `datetime`으로 같은 꼴을 만든다
2. 그 파일 안에서 리뷰 줄을 읽는 곳(`mark()` 등)이 `t`가 없는 줄에서도 지금과 같이 도는지 본다. 고칠 것이 없으면 고치지 않는다
3. 리뷰 줄을 읽는 다른 파일을 찾는다: `reviews`를 읽는 곳을 `plugins` · `scripts`에서 찾는다. 줄의 칸을 모두 늘어놓고 모르는 칸에서 실패하는 곳이 있으면 보고에 적는다. 없으면 「없음」과 본 파일을 적는다
4. 파일 머리 설명에 장부 줄의 칸을 적은 곳이 있으면 `t` 한 구절을 더한다. 없으면 더하지 않는다

주의: 셸 명령 맨 앞을 이 파일 경로를 담은 변수로 시작하면 지금 깔린 리뷰 체크 가드가 잘못 막는다. 파일은 읽기 도구로 읽는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 가 실패 0으로 끝난다
- `python3 scripts/hook-scenes.py` 가 「어긋남 0」으로 끝난다
- `git diff --numstat HEAD~1` 에 `plugins/claude-harness/hooks/lib/review_status.py` 한 파일만 있고, 지운 줄이 3 이하다

## 검증 절차

1. 위 명령을 돌려 결과를 보고에 적는다
2. 커밋 하나로 담는다. push는 하지 않는다

## 금지사항

- 옛 줄에 시각을 채우지 않는다. 이유: 읽는 쪽이 없는 값을 지금으로 읽으면 틀린 기록이 된다
- 보고 글이나 명령 글을 장부에 쓰지 않는다. 이유: 장부 줄에 더하는 것은 시각뿐이다
