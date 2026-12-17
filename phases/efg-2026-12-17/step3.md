# Step 3: version-0-80-0

## 읽어야 할 파일

- `docs/changes/0.79.0.md`(꼴) · `plugins/claude-harness/.claude-plugin/plugin.json` · `.claude-plugin/marketplace.json` · `.claude/harness.json`

## 의도

- 채우는 수용 조건: AC-4의 앞 반쪽(릴리스 준비) — 나눔 모드라 검증 세션이 직접 한다

## 작업

- 버전 파일 셋의 0.79.0을 0.80.0으로 올린다. `marketplace.json`은 플러그인 항목만 올린다
- `docs/changes/0.80.0.md`를 쓴다: 정석 배치 · 런타임 순서 줄 · 렌더 점검 잘림 고침

## Acceptance Criteria

- 버전 파일 셋의 값이 같다 · PR 전 `bash scripts/local-verify.sh`에서 전체 테스트가 통과한다
- tdd: false — 이유: 버전 글자와 변경 기록만 바뀐다

## 검증 절차

1. 검증 세션이 고치고 확인한다. 결과를 `phases/efg-2026-12-17/index.json`에 적는다.

## 금지사항

- `marketplace.json`의 마켓플레이스 자체 버전은 고치지 않는다.
