# Step 6: doc-review-fixes

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/docs/track-common.md
- plugins/claude-harness/skills/conductor/references/decisions.md
- plugins/claude-harness/skills/conductor/references/seat.md

## 의도

- 글 리뷰 1회차의 경고 둘을 고친다: 보고 틀에 「함께 고칠 자리」 칸이 없다 · 새 이름을 누가 정하는지 글마다 다르다(정함: 지휘(트랙 추천 수용) · 2026-12-25 · 범위: 아래 자리. 같은 말을 하는 글이 더 있으면 맞추는 것까지)

## 작업

- 자리마다 「지금」 글자를 「새로」 글자로 바꾼다. 줄의 나머지는 그대로 둔다. 경로 앞의 `plugins/claude-harness/`는 줄였다
- 「지금」 글자가 파일에 정확히 1번 나오지 않으면 고치지 않고 검증 세션에 알린다

### 1. 보고 틀
자리: `docs/track-common.md` 판정 재료 4번
지금: 소유 경로 밖 변경 요청(있으면) · 새 규칙(있으면)
새로: 소유 경로 밖 변경 요청(있으면) · 함께 고칠 자리(있으면 파일과 줄) · 새 규칙(있으면)

### 2. 트랙이 직접 정하는 것
자리: `docs/track-common.md` 「진행 방식」
지금: (범위 · 경로 · 구현 선택 등)은 직접 정하고
새로: (범위 · 경로 · 구현 선택 등. 새 스킬 · 용어 · 레포에 남는 새 폴더의 이름은 빼고, 이름은 설계서 「9. 열린 질문」 표에 적는다)은 직접 정하고

### 3. 지휘를 거치는 것
자리: `skills/conductor/references/decisions.md` 「트랙이 정함」 (소유 경로 밖, 위 허락)
지금: 하네스 템플릿의 스택 규칙 · 장부 틀 · `CLAUDE.md.tmpl`)다. 애매하면
새로: 하네스 템플릿의 스택 규칙 · 장부 틀 · `CLAUDE.md.tmpl`) · 새 스킬 · 용어 · 레포에 남는 새 폴더의 이름이다. 애매하면

### 4. 자리마다 하는 일
자리: `skills/conductor/references/seat.md` 62줄 (소유 경로 밖. 3과 같은 목록이라 같은 글자로 맞춘다)
지금: 되돌릴 수 없는 일 · 규칙 diff는 설계서
새로: 되돌릴 수 없는 일 · 규칙 diff · 새 스킬 · 용어 · 레포에 남는 새 폴더의 이름은 설계서

### 5. 지휘가 사용자와 정하는 것 (구현 세션이 찾아 더함)
자리: `skills/conductor/references/seat.md` 61줄 (3 · 4와 같은 목록)
지금: 규칙 diff를 사용자와 함께 정한다
새로: 규칙 diff · 새 스킬 · 용어 · 레포에 남는 새 폴더의 이름을 사용자와 함께 정한다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 「새로」 글자가 자리마다 1번씩 나온다
- 바뀐 파일이 위 셋뿐이다
- `tdd: false`인 까닭: 이 레포에는 테스트를 두지 않는다(ADR-072)

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 다른 줄 다듬기 금지
