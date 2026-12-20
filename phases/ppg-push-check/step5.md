# Step 5: real-run

## 읽어야 할 파일

- docs/plans/ppg-2026-12-20/PRD.md: 「수용 조건」의 AC-10 · AC-11 · AC-12
- docs/plans/ppg-2026-12-20/ARCHITECTURE.md: 「불변 규칙」의 R-2 · 「테스트 전략」

## 의도

- 채우는 수용 조건: AC-11, 그리고 모든 AC의 마지막 확인. 진짜 훅으로 실제 Claude 세션을 돈다

## 작업

- `tdd: false` 사유: 재기만 하고 바꿀 파일이 없다
- worktree의 플러그인을 `--plugin-dir`로 띄운 실제 세션에서 시작 · 서브에이전트 · 다시 연 세션 · 줄인 뒤 · 비운 뒤 push한다. 세션 안의 git은 임시 홈 · 임시 bare 레포 · 지어낸 목록만 쓴다
- 장면 전체와 749개 명령 재실행 · 전후 비교를 한 번 더 돌려 출력을 `summary`에 남긴다

## Acceptance Criteria

- 나쁜 push가 다섯 자리 모두에서 막히고 깨끗한 push는 통과한다

## 금지사항

- 실제 원격에 push하지 않는다. 사용자의 git 설정을 바꾸지 않는다
