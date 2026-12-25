# Step 3: block-unsplit-quotes

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/hooks/lib/identifier_check.py: `words_of` · `read_gh` · `scan_segments` · `report`
- docs/plans/plugin-tmp-small-fix-2026-12-25/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-3 · R-5

## 의도

- 채우는 수용 조건: AC-1 · AC-2. 리뷰 지적 7222ab5-1을 고친다. 못 나누는 따옴표를 다시 읽어 맞히지 않고 막는다(정함: 지휘, 2026-12-25)

## 작업

- 바꿀 파일은 `plugins/claude-harness/hooks/lib/identifier_check.py` 하나다
- step 2에서 더한 다시 읽기를 지운다
- 보는 `gh` 쓰기 조각이 `shlex`로 안 나뉘고, 원문 조각에 그 명령의 본문 파일 옵션 글자(명령 표에서 종류가 BODY · FIELD · JSON_BODY인 이름)가 있으면 막는다. 글자가 있는지만 보고 옵션으로 읽지 않는다
- 알림은 「따옴표를 풀 수 없어 본문 파일을 고르지 못했다」와, 바로 따라 할 예(`--title "it's done"`처럼 큰따옴표로 싼 제목)를 말한다. 「개인 식별자가 있다」고 말하지 않는다
- 읽기 명령과 본문 파일 옵션이 없는 쓰기는 이 까닭으로 막지 않는다

## Acceptance Criteria

- `verify.test`(`bash scripts/syntax-check.sh`) 통과
- 장면 `idc-*ansi-quote*` · `idc-unsplit-*` 어긋남 0
- `tdd: false`인 까닭: 이 레포에는 테스트를 두지 않는다(ADR-072)

## 금지사항

- `scripts/hook-scenes.py`와 `mask_quotes`는 고치지 않는다. 이름 검사가 못 보는 길을 주석 · 커밋에 풀어 적지 않는다
