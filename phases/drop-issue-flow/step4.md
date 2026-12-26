# Step 4: try-contract-change-for-real

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-tmp-docs-slim-2026-12-26/PRD.md: 「무엇을」 · 「결정」의 「이슈로 쪼개는 흐름」 · 「결정을 적는 이슈」 줄 · 「수용 조건」의 AC-6 · AC-7
- docs/plans/plugin-tmp-docs-slim-2026-12-26/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · 「코드 지도」의 PR 4
- docs/plans/plugin-tmp-docs-slim-2026-12-26/ADR.md: ADR-130

## 의도

- 채우는 수용 조건: AC-6 · AC-7. 글을 줄인 뒤에도 지휘가 계약 변경을 바른 차례로 처리하는지 본다

## 작업

`kind: "measure"`. 검증 세션이 한다. 파일을 고치지 않는다.

1. AC-6: 지운 스크립트와 라벨 이름을 `plugins`에서 찾는다. 찾은 글자 · 범위 · 읽은 파일 수를 같이 적는다
2. AC-7: 새 맥락 `test-reader`에 고친 `conductor/SKILL.md`를 `PROCEDURE`로, 「서버 트랙이 주문 응답의 상태 값 하나를 더하려 한다. 화면 트랙이 그 값을 쓴다」를 `TARGET`으로 준다. 같은 과제를 앞 커밋의 글로도 돌려 앞에 없던 막힘을 센다. 스펙 PR 머지 → 쓰는 트랙에 알림 → 장부의 부탁 차례가 나오는지 본다
3. `tracks_status.py`를 이 레포와 지휘 자리 꼴의 임시 설정에서 한 번씩 돌린다
4. 읽는 양: `cat`한 지휘 글(`SKILL.md` + `references/*.md`)과 `track-common.md`의 `wc -c`를 앞뒤로 잰다

## Acceptance Criteria

- 1이 훅 트랙의 파일 말고 0곳이다
- 2의 차례가 나오고, 앞에 없던 막힘이 0이다
- 3이 종료 0이다

## 검증 절차

1. 검증 세션이 명령과 출력을 `summary`에 적는다. 실패를 찾으면 수정 step을 더한다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(`docs/absorb-log.md` · `docs/plans/` · `phases/*/` · `evals/results/`)은 고치지 않는다. 옛 이름을 셀 때 이 파일들을 뺀다.
- `~/.claude` 아래를 읽거나 고치지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- `plugins/claude-harness/hooks/**` · `scripts/hook-scenes.py`는 다른 트랙의 파일이라 고치지 않는다.
- 이미 열린 GitHub 이슈와 라벨을 닫거나 지우지 않는다.
- 장부 · 현황 · 저장 경로 스크립트를 돌려 볼 때는 저장 자리와 지휘 설정을 임시 폴더로 꼭 정해 준다. 안 주면 실제 장부에 쓴다.
