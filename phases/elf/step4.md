# Step 4: render-repeat

## 읽어야 할 파일

- docs/elf-2026-12-12/DESIGN-DOC.md 「맥락」 마지막 줄(anl의 원인 못 찾은 실패)

## 의도

- 채우는 수용 조건: AC-6. `kind: measure` — 검증 세션이 돈다
- anl의 커밋 전 부분 실행 첫 회 「실패 1」(출력 없음, 리뷰어 추정: Aside 첫 호출이 느려 종료 3)을 재현해 본다

## 작업

1. 렌더 테스트 파일만 test.sh와 같은 셋업으로 여러 번 돌리고, 회마다 출력 · 걸린 시간을 스크래치에 남긴다(설계 중 3회 + 구현 뒤 회차)
2. 커밋 전 부분 실행(`bash hooks/test.sh --since HEAD`)도 같은 조건으로 한 번 이상 돌려 출력을 남긴다
3. 실패가 나오면 그 출력의 rc · stdout · stderr로 원인부터 본다(`root-cause-debugger`). 안 나오면 「재현 안 됨: N회」로 적는다

## Acceptance Criteria

- 회차마다 출력 파일이 남고, summary에 N과 결과가 있다
