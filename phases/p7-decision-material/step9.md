# Step 9: real-run

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/p7-decision-material-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-6 · AC-8 · AC-10 · AC-11
- docs/plans/p7-decision-material-2026-12-23/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · 「코드 지도」의 없음(측정) · 「상세 설계」
- docs/plans/p7-decision-material-2026-12-23/ADR.md: 없음
- .claude/rules/non-obvious-patterns.md
- docs/hook-authoring.md(훅을 고치는 step만)

## 의도

- 채우는 수용 조건: AC-6 · AC-8 · AC-10 · AC-11

## 작업

- 기준 브랜치의 리뷰 끝 훅 파일과 작업 폴더 훅 파일을 임시 폴더에 꺼낸다(`git show origin/main:<경로>`). 같은 입력 묶음을 옛 훅과 새 훅에 넣어 남은 지적 · 체크 판정과 막음 · 통과 · 걸린 종류를 견준다. 리뷰 끝 훅은 장면 스크립트의 준비 꼴(원격 없는 임시 레포)에서 돈다
- 임시 레포에서 옛 현황 스크립트와 새 현황 스크립트를 돌려 색인 파일이 바뀌는지와 표를 견준다. 뒤처진 폴더와 안 뒤처진 폴더는 남은 step이 있게 만든다
- 냄새 하나가 나오게 만든 원격 없는 임시 레포에서 새 리뷰어 글을 붙인 리뷰어를 유료로 1회 돌린다. 돌리기 전에 스크립트에 모델을 부르는 줄이 어디인지 본다. 나온 지적 글을 손대지 않고 `summary`와 PR 「사람이 볼 것」에 싣는다. 냄새가 안 나왔으면 안 나왔다고 쓴다. 더 돌리지 않는다
- 실행한 명령과 출력 끝부분을 `summary`에 남긴다

## Acceptance Criteria

- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 통과
- `python3 scripts/hook-scenes.py` 종료 0(훅이나 장면을 고친 step)
- tdd: false — 이 레포는 테스트 파일을 두지 않는다(ADR-072)

## 검증 절차

1. 이 세션이 위 AC 명령을 실행한다.
2. `docs/plans/p7-decision-material-2026-12-23/ARCHITECTURE.md`의 경계 규칙과 불변 규칙을 대조한다.
3. 결과를 `phases/p7-decision-material/index.json`의 이 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 맥의 실제 리뷰 장부와 규칙 기록은 읽기만 한다. 시험 줄은 임시 폴더에 쓴다.
- 소유 경로 밖을 고쳐야 하면 멈추고 지휘에 보고한다.
