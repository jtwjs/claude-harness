# Step 11: review-fix-keyword-quote

## 읽어야 할 파일

- CLAUDE.md, `docs/tpf-2026-12-10/PRD.md`(AC-2)
- `plugins/claude-harness/skills/tutorial/scripts/page_api.py`(`scan`의 따옴표 앞 글자 규칙 · `occurrences`의 뒤로 세기 반복)
- 검증 세션이 넘긴 테스트 `hooks/tests/tutorial-page-api.sh` 끝의 `page_api_keyword_quote_is_string`

## 의도

- 새 맥락 리뷰 2회차(리뷰한 커밋 aa8ff6e)의 🟡 하나를 고친다. step 10의 「따옴표 앞이 이름 글자면 문자열 시작이 아니다」가 키워드 뒤 문자열(`case'x'` · `return'x'`)까지 놓친다. 검증 세션이 옛 코드와 비교해 회귀를 재현했다.

## 작업

1. `scan`에서 따옴표 바로 앞이 이름 글자일 때, 그 앞 이름 글자 묶음을 뒤로 세어 낱말 하나를 얻는다(`occurrences`의 뒤로 세기와 같은 방식).
2. 그 낱말이 `return case typeof void in of instanceof throw yield await delete else do new` 중 하나면 문자열 시작으로 본다. 아니면 지금처럼 문자열 시작이 아니다(`Don't`).
3. page-map.md 규칙 7 「한계:」 줄에 한 구절을 더한다: 「주소를 변수로 넘기는 감싸기 안에서 부르는 API는, API 함수를 거쳐 가면 빠질 수 있다」(리뷰 🟢, 동작은 바꾸지 않는다).

## Acceptance Criteria

- `bash hooks/test.sh --since <step 11 시작 sha>` 통과 — 검증 세션이 판정한다. 앞 10케이스도 그대로 통과해야 한다
- 엣지 5축:
  - 빈 값·경계: 해당 없음
  - 비정상 입력: `page_api_keyword_quote_is_string`
  - 실패 경로: 해당 없음
  - 상태 전이: 해당 없음
  - 동시성: 해당 없음

## 검증 절차

1. 검증 세션이 위 AC 명령과 판정 스크립트 둘을 돌리고, 견본 앱에 다시 돌려 연관 수가 그대로인지 본다.
2. 결과는 검증 세션이 `phases/tpf/index.json` step 11에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(`phases/*/` 등)은 고치지 않는다. `~/.claude` 아래를 읽지 않는다.
- 견본 레포 이름 · 경로 · 견본 안 이름을 코드 · 주석에 쓰지 않는다.
