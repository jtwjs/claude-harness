# Step 4: round-record-public

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/review-log-2026-12-25/PRD.md: 「무엇을」 · 「수용 조건」의 AC-10
- docs/plans/review-log-2026-12-25/ARCHITECTURE.md: 「불변 규칙」의 R-8 · 「코드 지도」의 `review.md` · `doorbell.md` · 「상세 설계」의 「회차 기록」
- docs/plans/review-log-2026-12-25/ADR.md: ADR-121의 「공개 레포의 회차 기록」
- plugins/claude-harness/skills/sdd/references/review.md (통째로)
- plugins/claude-harness/skills/conductor/references/doorbell.md (통째로)
- plugins/claude-harness/docs/principles/write-for-agents.md
- .claude/rules/non-obvious-patterns.md의 「정본 글이 내는 개수 · 꼴을 바꾸면」 줄

## 의도

- 채우는 수용 조건: AC-10. 공개 레포의 회차 기록에 안 고친 보안 지적의 내용(글 · 안 고친 이유 · 사용자의 답)이 남지 않고, 번호와 원문은 지휘에 간다. 비공개 레포는 지금 그대로다
- 이 step에서 「보안 지적」은 리뷰 기준(`review-criteria.md`) 「정확성과 보안」의 보안 줄에 걸려 낸 지적이다. 「가린 줄」은 `text`와 `fixed`에 아래 정해진 말만 든 회차 기록의 줄이다

## 작업

아래 글자를 줄째로 넣거나 바꾼다. 다른 줄은 고치지 않는다. 강조를 더하지 않는다.

- `plugins/claude-harness/skills/sdd/references/review.md` 「회차 기록」: 「이 목록이 PR 본문 「리뷰 결과」의 재료다. …」 목록 줄 바로 아래에 새 목록 줄(하위 줄 넷 포함)을 넣는다

  ```
  - 공개 레포면 안 고친 보안 지적은 이 목록에도 내용을 쓰지 않는다. 보안 지적은 리뷰 기준 「정확성과 보안」의 보안 줄에 걸려 낸 지적이다. 공개인지는 `gh repo view --json isPrivate -q .isPrivate`로 본다. 출력이 `true`일 때만 비공개다. `false`이거나 명령이 실패하거나 다른 출력이면 공개로 본다. 비공개면 이 줄과 아래 넷을 건너뛴다.
    - 그 줄의 `text`에는 `보안 지적 <새 세션 리뷰의 번호>`만 쓴다(예: `보안 지적 abc1234-2`). 체크리스트가 찾아 번호가 없으면 `보안 지적 체크-<그 회차에서의 차례>`다.
    - 그 줄의 `fixed`에는 `true` · `"아직 안 고침"` · `"안 고침"` · `"사용자가 빼기로 함"` 가운데 하나만 쓴다. 안 고친 이유와 사용자의 답은 쓰지 않는다.
    - 가릴 때 번호와 원문(지적 글 · 안 고친 이유 · 사용자의 답)을 지휘에 메시지로 보낸다. 지휘가 없으면 사용자에게 채팅으로 보인다. 원문은 이 레포의 글 · 커밋 · 이슈 · PR에 쓰지 않는다. 리뷰 보고 파일은 다음 리뷰가 덮어쓰니 원문을 둔 자리로 보지 않는다.
    - 가린 줄을 고치면 `fixed`만 `true`로 바꾸고 `text`는 그대로 둔다. 줄은 지적마다 하나다. `fixed`가 `true`가 아닌 가린 줄의 수가 PR 본문에 쓰는 안 고친 보안 지적의 개수다.
  ```

- 같은 파일 「회차」의 「검증이 반박한 🔴」 아래 첫 목록 줄을 바꾼다

  - 지금: `` - 빼라고 하면 그 답을 회차 기록에 적어 커밋하고 push한다. 다음 첫 리뷰의 `DECIDED`에 그 답을 실으면 첫 리뷰가 그 지적을 닫는다. ``
  - 새 글자: `` - 빼라고 하면 그 답을 회차 기록에 적어 커밋하고 push한다. 공개 레포의 보안 지적이면 「회차 기록」의 가린 줄대로 `"사용자가 빼기로 함"`만 적고, 답의 글은 지휘에 보낸다. 다음 첫 리뷰의 `DECIDED`에 그 답을 실으면 첫 리뷰가 그 지적을 닫는다. 가린 줄이면 `DECIDED`에 싣는 답의 글은 회차 기록이 아니라 이 세션이 받은 답에서 가져온다. ``

- `plugins/claude-harness/skills/conductor/references/doorbell.md` 메시지 표: 「트랙의 마지막 PR을 끝냈다 · PR 없이 작업을 끝냈다」 행 바로 아래에 새 행 하나를 넣는다

  ```
  | 공개 레포의 회차 기록에서 보안 지적을 가렸다 | 트랙 → 지휘 | 번호와 원문(지적 글 · 안 고친 이유 · 사용자의 답). 지휘는 받은 것을 공개되지 않는 지휘 자리에 번호와 함께 적는다. 레포 글 · 이슈 · PR에는 번호만 쓰고 그 자리의 경로를 적지 않는다. 가리는 법의 정본은 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/review.md` 「회차 기록」이다 |
  ```

- 고친 뒤 `grep -rn '보안 지적' plugins/claude-harness/skills plugins/claude-harness/docs plugins/claude-harness/templates`로 같은 것을 말하는 줄을 찾는다. 새 글자와 서로 다른 말을 하는 줄이 있으면 고치지 않고 그 줄을 검증 세션에 알린다. `ship.md` 17줄과 `body-template.md`의 「공개 레포」 주석은 PR 본문 쪽 규칙이라 그대로 둔다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `grep -c 'isPrivate' plugins/claude-harness/skills/sdd/references/review.md`가 1이다
- `grep -c '보안 지적을 가렸다' plugins/claude-harness/skills/conductor/references/doorbell.md`가 1이다
- `git diff --numstat <넘긴 커밋> -- plugins/`의 지운 줄 수가 모두 합쳐 1이다(「빼라고 하면」 한 줄)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다.
2. 넣은 글자가 위 「작업」의 글자와 같은지 검증 세션이 견준다. AC-10의 새 맥락 시험은 step 5에서 검증 세션이 한다.
3. 결과는 검증 세션이 `phases/review-log/index.json`의 이 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 버전 파일 셋 수정 금지. 위에 적지 않은 줄은 한 글자도 고치지 않는다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- tdd: false — 글만 고친다. 이 레포는 테스트 파일을 두지 않는다(하네스 레포 ADR-072).
