# Step 1: ask-structure-reason

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/p6-structure-rules-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1
- docs/plans/p6-structure-rules-2026-12-23/ARCHITECTURE.md: 「상세 설계」의 「가. 추천과 설계」의 질문 원칙 줄
- plugins/claude-harness/docs/principles/write-for-agents.md (스킬 · 에이전트 글을 고칠 때의 작성 기준)
- plugins/claude-harness/docs/principles/ask-questions.md: 파일 전체(짧다)

## 의도

- 채우는 수용 조건: AC-1 — 안을 고르는 추천의 이유를 구조로 쓰고 비용 · 위험 · 영향 범위는 근거 줄에 따로 쓰게 한다
- tdd: false — 이 레포에는 테스트가 없다(하네스 레포 ADR-072)

## 작업

판정 낱말 (이 step의 새 글자가 쓰는 낱말의 뜻이다. 새 글자가 이 뜻과 다르게 읽히면 멈추고 알린다)

- 안을 고르는 추천: 고칠지 다시 만들지, 설계 대안 가운데 무엇을 고를지의 추천. 범위 · 경로 · 문구를 고르는 추천은 아니다
- 구조 이유: 그 안이 일을 맡기는 자리(누가 · 어디서 · 무엇으로 하나)가 앞으로 만들 것에 맞는지를 말하는 문장. 비용 · 위험 · 영향 범위를 말하는 문장은 구조 이유가 아니다
- 지켰나: 이유 체인의 첫 줄이 구조 이유이고, 그 안을 골랐을 때의 비용 · 위험 · 영향 범위가 `근거:` 줄에만 있다. `궁극:` 줄의 「안 하면 생기는 일」은 위험으로 세지 않는다

1. `plugins/claude-harness/docs/principles/ask-questions.md`에서 「회의에서 "왜 이렇게?"를 받을 결정」으로 시작하는 하위 줄과 「이유는 한 단계로 멈추지 않는다」로 시작하는 하위 줄 사이에, 같은 들여쓰기(공백 둘 + `- `)로 아래 한 줄을 더한다.

   ```markdown
     - **안을 고르는 추천의 이유는 구조다.** 고칠지 다시 만들지, 설계 대안 가운데 무엇을 고를지를 추천할 때 지킨다. 범위 · 경로 · 문구를 고르는 추천은 해당 없다. 이유 체인의 첫 줄에는 그 안이 일을 맡기는 자리(누가 · 어디서 · 무엇으로 하나)가 앞으로 만들 것에 맞는지를 쓴다. 앞으로 만들 것은 설계서의 목표와 이미 정한 다음 작업이다. 그 안을 골랐을 때의 비용 · 위험 · 영향 범위는 체인 아래 `근거:` 한 줄에 따로 쓰고, 이유 체인에는 쓰지 않는다(`궁극:`의 「안 하면 생기는 일」은 여기서 말하는 위험이 아니다). 설계서 「9. 열린 질문」 표에서는 「추천 + 이유 체인」 칸의 끝에 그 줄을 둔다. 구조로 더 나은 안이 따로 있는데 추천하지 않았으면 `물러선 곳: <그 안> · <물러선 이유>` 한 줄을 붙인다. 없으면 붙이지 않는다
   ```

2. 다른 줄은 바꾸지 않는다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 가 실패 0으로 끝난다(`.claude/harness.json`의 `verify.test`)
- `grep -c '안을 고르는 추천의 이유는 구조다' plugins/claude-harness/docs/principles/ask-questions.md` 가 1이다
- `git diff --numstat HEAD~1 -- plugins/claude-harness/docs/principles/ask-questions.md` 의 첫 열이 1, 둘째 열이 0이다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 판정 스크립트를 돌리지 않는다. `bash scripts/syntax-check.sh`는 돌려도 된다.
2. 결과는 검증 세션이 `phases/p6-design-recommend/index.json`의 이 step에 적는다. 구현 세션은 적지 않는다.

## 금지사항

- 「작업」에 적지 않은 줄을 고치지 않는다. 옆 줄의 글투나 꼴을 다듬지 않는다
- 규칙 파일(`CLAUDE.md` · `.claude/rules/**` · `plugins/claude-harness/templates/**`)을 고치지 않는다
- 새 글자는 「작업」에 적힌 그대로 넣는다. 글자를 바꿔야 풀리는 문제를 보면 고치지 않고 검증 세션에 알린다
- 「판정 낱말」의 낱말을 쓰는 다른 줄이 옛 뜻으로 남은 것을 보면 고치지 않고 끝 메시지에 `파일:줄`로 알린다
- 커밋은 이 step에서 고친 파일만 경로를 적어 담는다. push하지 않는다
