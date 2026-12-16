# Step 3: real-env-plugin-dir

## 읽어야 할 파일

- docs/fep-2026-12-16/{PRD,ARCHITECTURE}.md 「테스트 전략」

## 의도

- 채우는 수용 조건: AC-1 · AC-4를 실제 Claude Code 세션에서 한 번 — 테스트는 사본 폴더 · 글자만 본다. 실제 세션 Bash에서 바뀐 줄이 그대로 도는지는 이 step이 본다

## 작업

- 검증 세션이 돈다(구현 세션에 넘기지 않는다). 작은 유료 실측 1회(haiku, 원격 없는 임시 레포, 이슈당 3회 안. 설계 때 1회 썼다)
- 순서:
  1. scratchpad에 새 이름 임시 폴더를 만들고 `git init`(원격 없음)
  2. 그 폴더에서 `claude -p --model haiku --plugin-dir <트랙 worktree>/plugins/claude-harness --allowedTools Bash --output-format json` 으로, 바뀐 줄 하나 `bash "$(claude-harness root)/scripts/base-branch.sh"` 와 `claude-harness root` 를 그대로 Bash로 부르게 한다
  3. 출력에서 `claude-harness root`가 worktree 플러그인 폴더를 냈는지, `base-branch.sh`가 돌았는지(종료 0, 기본 가지 이름 한 줄) 본다
- `summary`에 실행 명령(백틱) · 출력 · 비용을 적는다. 실패하면 수정 step을 만든다

## Acceptance Criteria

- 측정 step이라 코드 변경 0이 정상이다. `summary`에 명령과 결과가 있다

## 검증 절차

1. 검증 세션이 위 순서를 돈다.
2. 결과를 `phases/fep/index.json` step 3에 적는다.

## 금지사항

- 테스트 · 구현 파일을 고치지 않는다.
- 임시 폴더를 `rm -rf`로 지우지 않는다(훅이 막는다. 남긴다).
- 실제 사용자 레포에서 돌리지 않는다.
