# Step 2: drop-followup-column

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-tmp-docs-slim-2026-12-26/PRD.md: 「무엇을」 · 「결정」의 「이슈로 쪼개는 흐름」 · 「결정을 적는 이슈」 줄 · 「수용 조건」의 AC-6 · AC-7
- docs/plans/plugin-tmp-docs-slim-2026-12-26/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · 「코드 지도」의 PR 4
- docs/plans/plugin-tmp-docs-slim-2026-12-26/ADR.md: ADR-130
- plugins/claude-harness/skills/conductor/scripts/tracks_status.py
- plugins/claude-harness/skills/conductor/references/progress.md · decisions.md

## 의도

- 채우는 수용 조건: AC-6. 후속 이슈를 더 만들지 않으니 세는 칸도 없앤다

## 작업

- `tracks_status.py`에서 `followups()` · 「후속 이슈」 열 · `--no-gh` 자리 · `use_gh` 인자를 뺀다. 머리 글의 「후속 이슈 →」 줄, Usage의 `[--no-gh]`, `--compact` 설명의 「gh 안 부름」, `collect()` 설명의 칸 목록도 맞춘다
- 뒤에서 세는 자리(`r[-3]` · `r[-2]` · `r[-1]`)와 환경 파일 칸(`r[9]`)은 그대로 맞는다. 표의 머리와 구분 줄의 칸 수를 하나씩 줄인다
- `references/progress.md` 명령 줄의 주석에서 「· --no-gh」를 뺀다
- `references/decisions.md` 「계약 먼저」 2번의 「(위 표의 후속)」 → 「(위 표의 할 일)」. 표의 머리가 「쓰는 트랙에 시킬 것」으로 바뀌었다
- `--no-gh`를 준 옛 명령은 오류 없이 돈다. 장면 검사가 아직 그 인자를 준다

`tdd: false` 까닭: 이 레포에는 새 테스트를 쓰지 않는다(하네스 레포 ADR-072).

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- 앞 커밋과 견줘 표에서 「후속 이슈」 칸만 빠진다. `--compact` 출력은 같다. 인자 없이와 `--no-gh`가 모두 종료 0이다
- `git grep -nE 'followups|use_gh|후속 이슈' -- plugins/claude-harness/skills/conductor`가 0줄이다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다.
2. 결과는 검증 세션이 `phases/drop-issue-flow/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(`docs/absorb-log.md` · `docs/plans/` · `phases/*/` · `evals/results/`)은 고치지 않는다. 옛 이름을 셀 때 이 파일들을 뺀다.
- `~/.claude` 아래를 읽거나 고치지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- `plugins/claude-harness/hooks/**` · `scripts/hook-scenes.py`는 다른 트랙의 파일이라 고치지 않는다.
- 이미 열린 GitHub 이슈와 라벨을 닫거나 지우지 않는다.
- 장부 · 현황 · 저장 경로 스크립트를 돌려 볼 때는 저장 자리와 지휘 설정을 임시 폴더로 꼭 정해 준다. 안 주면 실제 장부에 쓴다.
