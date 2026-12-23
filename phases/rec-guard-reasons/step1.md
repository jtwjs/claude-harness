# Step 1: measure-guard-before

## 읽어야 할 파일

- CLAUDE.md
- .claude/rules/non-obvious-patterns.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/rec-review-record-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-3 · AC-4
- docs/plans/rec-review-record-2026-12-23/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-4 · 「코드 지도」의 `hooks/lib/pr_merge_ok.py` · 「테스트 전략」
- docs/plans/rec-review-record-2026-12-23/ADR.md: 가드 이유 글의 꼴 · 리뷰 기록 셈 지키기
- scripts/hook-scenes.py: `setup_merge` · `mrg` · `mrg_hook` 장면 줄(가짜 gh와 머지 장면을 만드는 법)

## 의도

- 채우는 수용 조건: AC-3 · AC-4 — 고치기 전 판정기와 훅의 결과를 먼저 떠 둬야 전후를 견줄 수 있다

## 작업

- 측정 전용 step이다. 레포 파일을 바꾸지 않는다
- 세션 스크래치 폴더에 고치기 전 `plugins/claude-harness/hooks/` 폴더 사본을 `git show`/`git archive`로 꺼낸다(기준: 브랜치 시작점 커밋)
- `scripts/hook-scenes.py`의 `setup_merge`를 불러 쓰는 스크래치 스크립트로 장면 15개를 만든다: 통과 1 · 꼴만 틀림 1 · 조건 하나씩 못 채움 6(규칙 파일 · Risk Score · 사람이 볼 것 · 리뷰 체크 · 리뷰 기록 · CI 체크) · 겹쳐 못 채움 3(Risk+사람이 볼 것+리뷰 체크 / 리뷰 기록+CI / Risk+리뷰 기록) · 본문을 못 가름 2(Risk 머리 줄 둘 · 코드 블록 짝 안 맞음) · 못 읽음 2(gh 실패 · 머리 커밋 다름)
- 장면마다 고치기 전 판정기의 종료 코드 · 첫 줄 · 셋째 줄과, 고치기 전 훅의 훅 기록 상세 칸을 표로 뜬다
- `summary`에 돌린 명령(백틱)과 장면 수 · 표가 든 스크래치 파일 경로를 적는다. `setup_merge`가 못 만드는 장면이 있으면 그 장면 이름과 까닭을 「미확인」으로 적는다

## Acceptance Criteria

- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 통과. typecheck · build는 비어 있다
- tdd: false — 이 레포에는 테스트가 없다(ADR-072). 장면은 scripts/hook-scenes.py 표로 확인한다
- 장면 15개의 고치기 전 결과 표가 스크래치에 있다. 레포의 `git status`는 깨끗하다

## 검증 절차

1. 이 세션(하나 모드)이 위 AC 명령을 실행한다.
2. 아키텍처 체크리스트 대조 — `docs/plans/rec-review-record-2026-12-23/ARCHITECTURE.md`의 「불변 규칙」 · 「경계 · 의존 방향」, `.claude/rules/non-obvious-patterns.md`.
3. 결과는 판정 뒤 `phases/rec-guard-reasons/index.json`의 해당 step에 적는다:
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 컴퓨터의 실제 리뷰 장부(git 공용 폴더의 `claude-review.json` · `claude-doc-review.json`)와 규칙 기록은 읽기만 한다. 시험 줄은 임시 폴더에 쓴다.
- 머지를 통과 · 멈춤으로 가르는 기준을 바꾸지 않는다. 가드가 놓치는 길을 새로 찾으면 레포 글에는 개수만 적고 내용은 지휘에 메시지로 보낸다.
