# Step 4: start-hook

## 읽어야 할 파일

- docs/plans/ldg-2026-12-20/PLAN.md: 3절
- docs/hook-authoring.md
- plugins/claude-harness/hooks/conductor-context.sh

## 의도

- 완료 조건 7

## 작업

- 현황 맨 위에 `track_ledger.py state`의 글을 넣는다. 훅의 `run()`으로 부르고 제한은 10초다. 훅은 글을 고치거나 다시 판정하지 않는다. 실패 · 시간 초과면 `[지휘 장부] 못 읽음` 한 줄을 내고 나머지 현황은 그대로 낸다
- 손댈 것이 없는 레포(트랙 신호 없음 · 릴리스와 템플릿 꼬리 없음 · 열린 지휘 이슈 0)는 `[레포] 손댈 것 없음: a · b` 한 줄에 모은다. 나머지 레포와 조회 실패는 지금처럼 두 줄로 낸다
- 「판정 전에 그 레포 CLAUDE.md · tracks.md를 읽는다」는 안내와 학습용 결과 줄은 남긴다
- 훅 머리 주석을 고친 동작에 맞춘다. 지휘 자리가 아니면 지금처럼 아무것도 내지 않는다
- 셸 `$(...)` 안에서 `case`를 쓰지 않는다(macOS bash 3.2)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 임시 지휘 폴더에서 훅을 돌린 출력: 장부 있음 · 장부 없음 · state가 실패 · 지휘 자리 아님(출력 0)
- `tdd: false` 사유: ADR-072

## 검증 절차

검증 세션이 다시 돌리고 전체 시간을 잰다.

## 금지사항

- step 1의 금지사항과 같다.
