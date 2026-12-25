# Step 3: drop-get-exception

## 읽어야 할 파일

- docs/plans/plugin-tmp-small-fix-2026-12-25/PRD.md: AC-12 · 「상황별 동작」의 감싼 gh 줄들
- docs/plans/plugin-tmp-small-fix-2026-12-25/ADR.md: 「ADR-123 감싼 gh 쓰기」의 3번
- plugins/claude-harness/hooks/lib/identifier_check.py: `WRAPPED_*` 상수 · `has_body_option` · `wrapped_gh_write` · `BODY_WRAPPED_TODO`

## 의도

- 채우는 수용 조건: AC-11 · AC-12. 감싼 `gh api`의 방법을 읽는 예외를 지운다. 이 예외가 리뷰마다 다르게 틀렸고, 실제 명령에서는 쓰인 적이 없다

## 작업

- 바꿀 파일은 하나다: `plugins/claude-harness/hooks/lib/identifier_check.py`
- `wrapped_gh_write`의 `api` 갈래에서 `methods` · `plain`과 그 주석을 지운다. 남는 조건은 `if not WRAPPED_API_PATH.search(text): continue` 하나다
- 쓰는 곳이 없어지는 상수 `WRAPPED_METHOD` · `WRAPPED_QUOTED`를 지운다. 다른 곳에서 쓰지 않는지 grep으로 먼저 본다
- `wrapped_gh_write`의 설명 글에 한 문장을 더한다: `gh api 의 방법은 읽지 않는다. GET 이어도 본문 파일 옵션이 있으면 막는다.`
- `BODY_WRAPPED_TODO`의 새 글자
  - 지금: `본문 파일이 없는데 막혔으면 뒤 명령의 -F 를 본문 파일로 센 것이다. 이것도 따로 부르면 지나간다`
  - 새로: `읽기(gh api -X GET)도 본문 파일 옵션이 있으면 막힌다. 본문 파일이 없는데 막혔으면 뒤 명령의 -F 를 본문 파일로 센 것이다. 둘 다 따로 부르면 지나간다`
- (더함) 보는 글자를 다음 시작 자리에서 끊지 않는다. `ends`와 `zip`을 지우고, 시작 자리마다 `orig[m.end():]`를 본다. 끊는 코드가 막을 것 하나를 놓쳤다. 실제 명령 4,866개에서 달라지는 것은 0개다
- 다른 판정은 넓히지도 좁히지도 않는다. 새 우회를 찾았으면 코드 · 주석에 적지 않고 보고에만 적는다

## Acceptance Criteria

- `verify.test`(`bash scripts/syntax-check.sh`) 통과
- 장면 `idc-*` 어긋남 0(검증 세션이 돌린다)
- `git grep -nE 'WRAPPED_METHOD|WRAPPED_QUOTED' -- plugins scripts`가 0줄
- `tdd: false`인 까닭: 이 레포에는 테스트를 두지 않는다(ADR-072)

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · `scripts/hook-scenes.py` 수정 금지
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서는 예외다
- 이름 검사가 못 보는 길을 주석에 풀어 적지 않는다
