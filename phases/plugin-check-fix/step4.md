# Step 4: wait-for-review-text

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/plugin-check-fix-2026-12-26/PRD.md: 「무엇을」 · 「수용 조건」의 AC-8 · 「상황별 동작」
- docs/plans/plugin-check-fix-2026-12-26/ARCHITECTURE.md: 「상세 설계」의 「기다리는 절차」
- plugins/claude-harness/skills/sdd/references/review.md 「새 세션 리뷰」
- plugins/claude-harness/skills/sdd/references/ship.md 「⑤ 마무리(SHIP)」
- plugins/claude-harness/docs/merge-conditions.md(고치지 않는다)

## 의도

- 채우는 수용 조건: AC-8. 리뷰가 도는 중에 머지를 시켰더니 세션이 바로 불렀고, 가드가 확인 창을 냈다
- `tdd: false` 이유: 플러그인에는 테스트를 새로 쓰지 않는다(하네스 레포 ADR-072). 확인은 장면 모음과 직접 돌린 출력으로 한다

## 작업

- 판정 대상 낱말
  - 「머지하라는 말」: 사용자가 이 세션에 친 말이나 지휘가 넘긴 사용자의 머지 답
  - 「도는 중」: 이 세션이 Agent 도구로 부른 새 세션 리뷰의 끝 알림이 아직 안 왔다
  - 「남은 지적」: 고치지 않은 🔴 · 🟡 · 확인 필요
- `review.md`: 「새 세션 리뷰」 절에서 `**push를 마무리 멈춤 뒤에 하는 때**` 문단 바로 앞에 아래 글을 글자 그대로 넣는다. 지우는 줄은 없다

```markdown
**리뷰가 도는 중에 머지하라는 말을 받은 때** — 이 세션이 부른 새 세션 리뷰의 끝 알림이 아직 안 왔으면 머지를 바로 부르지 않는다. 「리뷰가 도는 중이라 끝나면 머지한다」고 한 줄로 말하고 기다린다. 머지하라는 말은 사용자가 이 세션에 친 말이나 지휘가 넘긴 사용자의 답이다.

1. 10분을 재는 배경 명령(`sleep 600`)을 건다. 그 명령이 리뷰보다 먼저 끝나면 아직 도는 중이라고 한 줄로 알리고 다시 건다. 리뷰가 끝날 때까지 되풀이한다.
2. 리뷰가 끝나면 남은 `sleep`을 먼저 멈춘다. 안 멈추면 끝난 리뷰를 아직 도는 중이라고 알리게 된다. 그다음 위 5번대로 스크립트를 다시 돌린다. 이어 부를 리뷰가 나오면 부르고 계속 기다린다.
3. 「부르지 않는다」가 나오고 남은 지적(🔴 · 🟡 · 확인 필요)이 없으면 다시 묻지 않고 머지를 부른다. 머지해도 되는지는 머지 가드가 정한다(`${CLAUDE_PLUGIN_ROOT}/docs/merge-conditions.md`).
4. 남은 지적이 있으면 머지를 부르지 않는다. 지적을 보이고, 고칠지 그대로 머지할지 묻는다. 나눔 모드면 지휘를 거친다.
5. 리뷰가 결과 없이 끝나면 위 「다시 부르는 때」대로 한 번만 더 부른다. 또 그러면 알리고 어떻게 할지 묻는다. 나눔 모드면 지휘를 거친다.

기다리는 중에 사용자가 「지금 머지」라고 하면 기다리지 않고 머지를 부른다. 가드가 확인을 물으면 그대로 따른다.
```

- `ship.md`: 「⑤ 마무리(SHIP)」 목록의 `- **카탈로그**` 줄 바로 앞에 아래 한 줄을 글자 그대로 넣는다. 지우는 줄은 없다

```markdown
- **머지하라는 말을 받은 때** — 새 세션 리뷰가 아직 도는 중이면 바로 부르지 않고 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/review.md` 「새 세션 리뷰」의 「리뷰가 도는 중에 머지하라는 말을 받은 때」를 따른다.
```

## Acceptance Criteria

- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 종료 0
- `git diff --numstat <넘긴 sha> -- plugins/claude-harness/skills/sdd/references`의 둘째 열이 모두 0
- 검증 세션이 새 맥락 에이전트에 바뀐 `review.md`만 주고 여섯 상황을 적게 해 AC-8을 본다. 리뷰가 먼저 끝났을 때 남은 `sleep`을 멈춘다고 적는지도 본다

## 검증 절차

1. 검증 세션이 위 명령을 실행한다. 구현 세션은 `python3 scripts/hook-scenes.py`와 판정 스크립트를 돌리지 않는다. `bash scripts/syntax-check.sh`는 돌려도 된다.
2. ARCHITECTURE의 「경계 · 의존 방향」과 「불변 규칙」에 대조한다.
3. 결과는 검증 세션이 `phases/plugin-check-fix/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 의존 방향 위반 · 요청 범위 밖 수정 · `scripts/hook-scenes.py`와 `dotfiles/tests/` 수정 금지. 장면이 틀렸다고 보면 고치지 않고 이유를 검증 세션에 보낸다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정 · 깔린 플러그인 폴더의 훅)를 고치지 않는다. 읽는 것은 스킬이 시키는 플러그인 문서만이다.
- 훅이 놓치는 꼴을 찾으면 코드 주석 · 커밋 · 문서에 내용을 쓰지 않는다. 개수만 쓰고 내용은 검증 세션에 메시지로 보낸다.
- 커밋에 사람 이름 · 개인 컴퓨터의 실제 경로를 넣지 않는다.
