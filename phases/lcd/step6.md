# Step 6: review-fix-3

## 읽어야 할 파일

- `plugins/claude-harness/scripts/catalog_card.py` 개념 블록 파싱(「name 줄 없이」 검사)
- `hooks/tests/catalog-card.sh` — 새 케이스 `cc-summary-field-word-pass`. 고치지 않는다

## 의도

- 채우는 수용 조건: AC-1(새 맥락 리뷰 3회차 86c35d7-1) — step 5가 넣은 「name 줄 없이」 검사가 작업 요약 · 목적 줄까지 훑어서, 요약 줄이 `slug` · `tech` · `area` · `keywords` 낱말로 시작하는 맞는 카드를 거절한다(회귀). 이 검사를 개념 블록 구간에만 건다

## 작업

- `catalog_card.py`: 「name 줄 없이 <칸>」 검사는 `목적` 줄 다음 줄부터만 본다. 작업 요약 줄 · `목적` 줄은 개념 칸으로 읽지 않는다
- 그 밖 줄은 고치지 않는다

## Acceptance Criteria

- `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: `cc-summary-field-word-pass`
  - 비정상 입력: 해당 없음: 새 입력 꼴 없음
  - 실패 경로: 해당 없음: `cc-first-block-no-name`이 그대로 지킨다
  - 상태 전이: 해당 없음: 상태 없음
  - 동시성: 해당 없음: 파일을 쓰지 않는다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트를 돌리지 않는다.
2. 결과는 검증 세션이 판정 스크립트 뒤 `phases/lcd/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · **테스트 파일 수정** 금지.
- 쌓기만 하는 기록(`docs/` 의 지난 설계 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
