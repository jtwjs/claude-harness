# Step 8: impl-mark-after-cli-command

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/reload-2026-12-24/ARCHITECTURE.md: 「불변 규칙」의 R-1 · 「ADR 문턱을 넘지 않은 기술 결정」의 「구현 세션」 줄
- plugins/claude-harness/hooks/lib/stage_reread.py 의 `first_input` · `current`
- plugins/claude-harness/hooks/lib/stop_gate.py 의 `impl_session` (같은 표시를 찾는 함수. 건너뛰는 줄의 꼴과 `CMD_SKIP`을 본다)

## 의도

- 채우는 수용 조건: AC-8 · AC-25 — 첫 입력 앞에 CLI가 남긴 명령 줄이 있는 구현 세션도 구현 세션으로 알아본다(새 맥락 코드 리뷰 1회차 🟡)
- tdd: false — 이 레포에는 테스트가 없다(ADR-072). 확인은 검증 세션이 먼저 커밋한 장면의 실행 출력으로 한다.

## 작업

- `stage_reread.first_input`이 CLI가 남긴 명령 줄(`<command-` · `<local-command-`로 시작하는 user 글)을 건너뛰고 그다음 user 글을 첫 입력으로 본다. 건너뛰는 줄의 꼴과 개수 상한은 `stop_gate.impl_session`과 같게 한다
- 건너뛰는 규칙은 한 곳에 두고 두 함수가 같이 쓴다. `stop_gate.impl_session`의 결과는 바꾸지 않는다(기록을 못 읽으면 True). `stage_reread`는 못 읽으면 통과다(R-1). 그래서 `impl_session`을 그대로 부르지 않는다
- 명령 줄 다음의 첫 사람 글에 표시가 없으면 구현 세션이 아니다. 뒤에 온 글의 표시는 세지 않는다
- 가린 샘플: `{"type":"user","message":{"role":"user","content":"<command-name>/effort</command-name>\n<command-args>medium</command-args>"}}` · `{"type":"user","message":{"role":"user","content":"<local-command-stdout>Set effort</local-command-stdout>"}}`

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `python3 scripts/hook-scenes.py` 종료 0 — 검증 세션이 돌린다. 더한 장면 넷(`srr-block-impl-after-cli-command` · `srr-pass-mark-not-in-first-prompt` · `acn-path-line-impl-after-cli-command` · `acn-none-mark-not-in-first-prompt`)과 끝 훅 장면이 모두 통과한다

## 금지사항

- `scripts/hook-scenes.py`를 고치지 않고 돌리지 않는다. 요청 범위 밖(코드 블록 안 단계 줄 · `git commit --dry-run`)은 고치지 않는다
- hook 우회(`--no-verify`) 금지. 커밋하기 전에 더한 줄에 사람 이름 · 개인 컴퓨터의 실제 경로가 없는지 본다
