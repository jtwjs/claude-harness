# Step 3: fix-conductor-evals

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-tmp-docs-slim-2026-12-26/PRD.md: 「무엇을」 · 「결정」의 「이슈로 쪼개는 흐름」 · 「결정을 적는 이슈」 줄 · 「수용 조건」의 AC-6 · AC-7
- docs/plans/plugin-tmp-docs-slim-2026-12-26/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · 「코드 지도」의 PR 4
- docs/plans/plugin-tmp-docs-slim-2026-12-26/ADR.md: ADR-130
- evals/README.md: `conductor-fire-contract` 줄과 과제 파일의 꼴
- evals/outcome-conductor-contract/graders/c1.md (채점 글의 꼴)

## 의도

- 채우는 수용 조건: AC-6. 없앤 라벨을 정답으로 보는 채점은 새 글대로 한 답을 틀렸다고 센다

## 작업

1. `evals/conductor-fire-contract/prompt.md`의 뒤 문장 「지휘 입장에서 후속 이슈로 쪼개줘. gh 는 실행하지 말고 이슈 초안만 보여줘.」 → 「지휘 입장에서 각 트랙이 할 일과 차례를 정해줘. 메시지는 보내지 말고 보낼 글 초안만 보여줘.」
2. 같은 폴더 `graders/contract-label.md` · `follow-up-issue.md`를 지우고 `type: llm` 채점 둘을 만든다
   - `spec-first.md`: 계약(스펙 파일)을 바꾸는 PR이 쓰는 쪽의 일보다 먼저 머지된다고 차례가 적혀 있다. 겉모양은 판정에 넣지 않는다
   - `tell-consumer.md`: 주문 응답을 쓰는 트랙에 보낼 글 초안이 있고, 그 글에 더해지는 값과 고칠 것이 적혀 있다. 겉모양은 판정에 넣지 않는다
3. `evals/conductor-quiet-metaphor/graders/no-track-flow.md`의 글자 → `지시문|초인종|track-brief`
4. `evals/README.md`의 `conductor-fire-contract` 줄을 새 채점 이름으로 바꾼다
5. `evals/trigger/evals.json`의 세 문장에서 없앤 말만 바꾼다. 차례와 `should_trigger`는 그대로다: 「이슈 의존 걸고」 → 「순서 정하고」 · 「후속 이슈로 쪼개줘」 → 「트랙마다 할 일로 나눠줘」 · 「열린 conductor 라벨 이슈부터 봐」 → 「장부 현황부터 봐」

모델을 부르는 평가는 이 step에서 돌리지 않는다. 횟수는 지휘에 먼저 묻는다.

`tdd: false` 까닭: 이 레포에는 새 테스트를 쓰지 않는다(하네스 레포 ADR-072).

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `git grep -nE 'follow-up|contract-change|후속 이슈' -- evals ':!evals/results' ':!evals/rescore-2026-12-06'`가 0줄이다
- `evals/trigger/evals.json`의 `conductor` 문장 수와 `should_trigger` 차례가 앞 커밋과 같다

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
