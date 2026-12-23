# Step 3: hook-scenes

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/p7-decision-material-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1 · AC-2 · AC-3 · AC-4 · AC-5 · AC-7 · AC-9 · AC-14 · AC-15
- docs/plans/p7-decision-material-2026-12-23/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · 「코드 지도」의 `scripts/hook-scenes.py` · 「상세 설계」
- docs/plans/p7-decision-material-2026-12-23/ADR.md: 없음
- .claude/rules/non-obvious-patterns.md
- docs/hook-authoring.md(훅을 고치는 step만)

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-3 · AC-4 · AC-5 · AC-7 · AC-9 · AC-14 · AC-15

## 작업

- `scripts/hook-scenes.py` 한 파일만 고친다. 이 레포의 장면 표가 테스트 자리다(ADR-072)
- 리뷰 끝 훅 장면: 있는 `rvw` 꼴과 준비 함수(`setup_rules`의 `book`)를 써서 수용 조건마다 장면을 더한다. 장부 글자는 `has(...)`로 본다. 옛 줄 장면은 `closed` 없는 리뷰 줄이 그대로 남는지 본다
- 작업 폴더 훅 장면: 준비 함수 `setup_sweep`(본 클론 · 연결된 작업 폴더 둘 · 다른 레포)을 쓴다. 장면의 환경에 임시 폴더 면제를 끄는 값(`CLAUDE_WORKTREE_GUARD_TEMP`)과 빈 `TMPDIR`을 준다. 장면 폴더가 임시 폴더 아래라 안 끄면 모두 통과한다
- 막는 예외를 더한 것이 아니라 거절문만 더했다. 그래도 견주는 장면 둘을 둔다: 새 폴더와 본 클론에 같이 쓰는 한 줄 · `git worktree add`가 있지만 본 클론에만 쓰는 줄
- 가린 샘플(훅 입력): `{"tool_name": "Bash", "tool_input": {"command": "git worktree add ../wt-new -b n1 && echo x > ../wt-new/a.txt"}, "cwd": "{wt}", "session_id": "s-0001"}`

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
