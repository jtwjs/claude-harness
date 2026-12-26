# Step 7: remove-commit-guard

## 읽어야 할 파일

- docs/plans/plugin-check-fix-2026-12-26/DESIGN-DOC.md: 「기준선」 · 「4. 고른 안과 버린 안」
- plugins/claude-harness/skills/sdd/references/review.md 「리뷰가 도는 중에 머지하라는 말을 받은 때」
- plugins/claude-harness/docs/track-common.md 「진행 방식」의 머지 두 줄

## 의도

- 채우는 수용 조건: AC-7 · AC-8. 사용자가 커밋에서 막기를 빼기로 했다(2026-12-27). 같이 글 리뷰의 🟡 하나를 고친다
- `tdd: false` 이유: ADR-072

## 작업

1. 커밋 하나: 아래 넷을 `origin/main`과 글자까지 같게 돌리고(`git checkout origin/main -- <파일>`), `plugins/claude-harness/hooks/lib/tdd_guard.py`를 지운다. 지난 커밋을 고쳐 쓰지 않는다
   - plugins/claude-harness/hooks/tdd-guard.sh
   - plugins/claude-harness/hooks/hooks.json
   - plugins/claude-harness/hooks/lib/shared_commit.py
   - docs/after-install.md
2. 다른 커밋 하나: `review.md`의 「기다리는 중에 …」 문단을 아래 글로 바꾼다. 다른 줄은 그대로 둔다

```markdown
기다리는 중에 사용자가 「지금 머지」라고 하면 남은 `sleep`을 멈추고, 기다리지 않고 머지를 부른다. 트랙이면 `${CLAUDE_PLUGIN_ROOT}/docs/track-common.md`대로 한다. 머지 조건을 하나라도 못 채웠으면 머지를 부르지 않고 바로 지휘에 보고한다. 가드가 확인을 물으면 그대로 따른다. 거절하면서 다시 부를 명령을 주면 그 명령을 그대로 다시 부르고, 명령 없이 거절하면 까닭을 알리고 멈춘다. 도는 리뷰는 그대로 두고, 끝나서 지적이 나오면 알린다.
```

## Acceptance Criteria

- `git diff origin/main -- plugins/claude-harness/hooks docs/after-install.md scripts`의 출력이 없다
- `git grep -n "tdd_guard"`가 `docs/plans/`와 `phases/` 밖에서 0줄이다
- `bash scripts/syntax-check.sh` 종료 0
- 전체 장면 모음이 어긋남 0이다(검증 세션이 돌린다)

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 의존 방향 위반 · 요청 범위 밖 수정 · `scripts/hook-scenes.py`와 `dotfiles/tests/` 수정 금지. 장면이 틀렸다고 보면 고치지 않고 이유를 검증 세션에 보낸다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정 · 깔린 플러그인 폴더의 훅)를 고치지 않는다. 읽는 것은 스킬이 시키는 플러그인 문서만이다.
- 훅이 놓치는 꼴을 찾으면 코드 주석 · 커밋 · 문서에 내용을 쓰지 않는다. 개수만 쓰고 내용은 검증 세션에 메시지로 보낸다.
- 커밋에 사람 이름 · 개인 컴퓨터의 실제 경로를 넣지 않는다.
