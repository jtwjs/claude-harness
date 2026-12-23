# Step 3: review-reverted-docs

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/p6-structure-rules-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-13
- docs/plans/p6-structure-rules-2026-12-23/ARCHITECTURE.md: 「상세 설계」의 「다. 문서와 되돌리기」의 리뷰 체크리스트 줄
- plugins/claude-harness/docs/principles/write-for-agents.md (스킬 · 에이전트 글을 고칠 때의 작성 기준)
- plugins/claude-harness/skills/sdd/references/review.md: 「체크리스트」 절의 「대조할 축」 표

## 의도

- 채우는 수용 조건: AC-13 — 동작을 되돌린 PR에서 그 동작을 적은 글을 찾고, 찾은 명령과 결과를 리뷰 결과에 적게 한다
- tdd: false — 이 레포에는 테스트가 없다(하네스 레포 ADR-072)

## 작업

판정 낱말 (이 step의 새 글자가 쓰는 낱말의 뜻이다. 새 글자가 이 뜻과 다르게 읽히면 멈추고 알린다)

- 되돌린 PR: 되돌리는 커밋이 있거나, 앞서 머지된 기능 · 선택지 · 명령을 지운 PR. 동작을 고치기만 한 PR은 아니다
- 남은 줄: 없어진 것을 아직 있는 것처럼 말하는 줄. 이름이 나온 줄 전부가 아니다
- 지켰나: 리뷰 결과에 찾은 명령과 남은 줄의 `파일:줄`(없으면 0줄)이 있다

1. `plugins/claude-harness/skills/sdd/references/review.md` 「대조할 축」 표에서 `| 시스템 문서 |`로 시작하는 행 바로 아래에 아래 한 행을 더한다. 표의 다른 행과 칸 너비를 맞추려고 다른 행을 고치지 않는다.

   ```markdown
   | 되돌린 동작의 글 | PR에 되돌리는 커밋이 있거나, 앞서 머지된 기능 · 선택지 · 명령을 지웠을 때 본다. 동작을 고치기만 한 PR과 지운 것이 없는 PR은 「해당 없음」이다. 지운 것의 이름(함수 · 설정 키 · 명령 · 파일)을 diff의 지운 줄에서 뽑아, 문서(`.md`) · 코드 주석 · 규칙(`.claude/rules/`와 틀의 규칙)에서 찾는다. 쌓기만 하는 기록(`docs/plans/` · `phases/` · 변경 기록)은 뺀다. 찾은 명령과, 없어진 것을 아직 있는 것처럼 말하는 줄의 `파일:줄`을 적는다. 그런 줄이 없으면 「0줄」이라고 적는다. 남았으면 🟡이고 `CHECKED`에는 `위반`으로 싣는다. 이름을 못 뽑았으면 `확인 필요`다 |
   ```

2. `grep -rn '아키텍처 준수' plugins/ --include='*.md'` 로 축 이름을 따로 늘어놓은 글이 있는지 찾는다. 축을 모두 늘어놓은 줄이 있으면 그 줄에 「되돌린 동작의 글」을 같은 차례(시스템 문서 뒤)로 더하고 끝 메시지에 `파일:줄`을 적는다. 예로 한두 축만 든 줄은 그대로 둔다. 없으면 「없음」이라고 적는다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 가 실패 0으로 끝난다(`.claude/harness.json`의 `verify.test`)
- `grep -c '^| 되돌린 동작의 글 |' plugins/claude-harness/skills/sdd/references/review.md` 가 1이다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 판정 스크립트를 돌리지 않는다. `bash scripts/syntax-check.sh`는 돌려도 된다.
2. 결과는 검증 세션이 `phases/p6-design-recommend/index.json`의 이 step에 적는다. 구현 세션은 적지 않는다.

## 금지사항

- 「작업」에 적지 않은 줄을 고치지 않는다. 옆 줄의 글투나 꼴을 다듬지 않는다
- 규칙 파일(`CLAUDE.md` · `.claude/rules/**` · `plugins/claude-harness/templates/**`)을 고치지 않는다
- 새 글자는 「작업」에 적힌 그대로 넣는다. 글자를 바꿔야 풀리는 문제를 보면 고치지 않고 검증 세션에 알린다
- 「판정 낱말」의 낱말을 쓰는 다른 줄이 옛 뜻으로 남은 것을 보면 고치지 않고 끝 메시지에 `파일:줄`로 알린다
- 커밋은 이 step에서 고친 파일만 경로를 적어 담는다. push하지 않는다
