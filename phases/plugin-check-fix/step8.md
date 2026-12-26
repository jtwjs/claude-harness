# Step 8: name-the-track

## 의도

- 채우는 수용 조건: AC-8. 글 리뷰의 🟡(1357e94-1): 지휘에 보고하라는 문장에 주어가 없어 지휘 없는 세션에도 걸린다
- `tdd: false` 이유: ADR-072

## 작업

- `plugins/claude-harness/skills/sdd/references/review.md`에서 「못 채웠으면 머지를」을 「못 채운 트랙은 머지를」로 바꾼다. 바뀐 문단은 아래와 같다. 다른 글자는 그대로 둔다

```markdown
기다리는 중에 사용자가 「지금 머지」라고 하면 남은 `sleep`을 멈추고, 기다리지 않고 머지를 부른다. 트랙이면 `${CLAUDE_PLUGIN_ROOT}/docs/track-common.md`대로 한다. 머지 조건을 하나라도 못 채운 트랙은 머지를 부르지 않고 바로 지휘에 보고한다. 가드가 확인을 물으면 그대로 따른다. 거절하면서 다시 부를 명령을 주면 그 명령을 그대로 다시 부르고, 명령 없이 거절하면 까닭을 알리고 멈춘다. 도는 리뷰는 그대로 두고, 끝나서 지적이 나오면 알린다.
```

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `git diff --numstat origin/main -- plugins/claude-harness/skills/sdd/references`가 review.md 10 / 0, ship.md 1 / 0이다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 의존 방향 위반 · 요청 범위 밖 수정 · `scripts/hook-scenes.py`와 `dotfiles/tests/` 수정 금지. 장면이 틀렸다고 보면 고치지 않고 이유를 검증 세션에 보낸다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정 · 깔린 플러그인 폴더의 훅)를 고치지 않는다. 읽는 것은 스킬이 시키는 플러그인 문서만이다.
- 훅이 놓치는 꼴을 찾으면 코드 주석 · 커밋 · 문서에 내용을 쓰지 않는다. 개수만 쓰고 내용은 검증 세션에 메시지로 보낸다.
- 커밋에 사람 이름 · 개인 컴퓨터의 실제 경로를 넣지 않는다.
