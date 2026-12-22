# Step 5: caller-heads

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/wf-2026-12-22/PRD.md: 「무엇을」 · 「수용 조건」의 AC-8
- docs/plans/wf-2026-12-22/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-5 · R-6 · 「코드 지도」의 스킬 `SKILL.md` 23개(옮긴 넷은 빠짐) 줄
- .claude/rules/non-obvious-patterns.md (이 레포의 함정 목록)

## 의도

- 채우는 수용 조건: AC-8 — 스킬마다 설명 끝에 부르는 주체 한 문장

## 작업

- tdd: false — 이 레포에는 테스트가 없다(ADR-072)
- 바꾸기 전 설명은 step 1이 `phases/wf-flow/descriptions-before.txt`에 떠 두었다(27줄). 다시 뜨지 않는다
- `plugins/claude-harness/skills/*/SKILL.md` 23개의 `description:` 한 줄 끝에 한 문장을 붙인다. 머리(YAML) 한 줄이라 콜론 뒤 띄어쓰기를 쓰지 않는다:
  - 모델이 부르는 6개(commit · conductor · notion-writing · pr-write · sdd · slack-writing): ` 부르는 쪽은 모델이다.`
  - changeset 1개: ` 부르는 쪽은 commit · sdd다.` 설명 안의 「사람이 `/changeset`으로 부른다 —」와 「`sdd` ⑤ 마무리(SHIP)와 `commit`이 이 파일을 경로로 읽어 따른다」는 그 한 문장과 겹치니 지우고 「사용자 영향이 있는 기능 변경·이슈 해결이면 쓴다(REFLECT 출구 조건 뒤).」를 남긴다. 「harness.json의 release.tool이 …」 문장은 그대로
  - 나머지 16개(absorb · explain · harness-doctor · harness-gaps · harness-init · harness-score · how · ledger-audit · no-comments · project-new · reframe · request-map · sharpen · statechart · tutorial · why): ` 부르는 쪽은 사람이다(`/<스킬 이름>`).` 설명 안에 이미 부르는 쪽을 말한 구절이 있으면 지운다. 예: ledger-audit 「사람이 `/ledger-audit`으로 부를 때만.」 · explain 「사람이 `/explain`으로 부를 때와 `sdd` 마무리가 PR 리뷰 카드의 재료로 읽을 때만.」. explain을 `sdd` 마무리가 경로로 읽는 줄(`plugins/claude-harness/skills/sdd/references/ship.md` 「카탈로그」)은 그대로 둔다
  - 설명이 큰따옴표로 싸인 것(harness-score · statechart)은 따옴표 안 끝에 붙인다
- frontmatter의 다른 키(`disable-model-invocation` 등)는 바꾸지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(이 레포 `verify`. 테스트는 없다, ADR-072)
- `python3 -c "import re,glob; fs=glob.glob('plugins/claude-harness/skills/*/SKILL.md'); bad=[f for f in fs if len(re.findall(r'부르는 쪽은 [^.]+[.]', open(f).read().split('---')[1]))!=1]; print(len(fs), bad); raise SystemExit(bool(bad) or len(fs)!=23)"` 종료 0(23개, 빠진 것 없음)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 문법 검사만 돌려도 된다.
2. 아키텍처 체크리스트 대조 — docs/plans/wf-2026-12-22/ARCHITECTURE.md 「불변 규칙」.
3. 결과는 검증 세션이 `phases/wf-flow/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/` · `docs/plans/wf-2026-12-22/` · `evals/results/` · `docs/absorb-log.md`의 옛 이름)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 훅 · 스크립트(`*.py` · `*.sh`) · 에이전트 글(`plugins/claude-harness/agents/*.md`) · 이 레포 자신의 `CLAUDE.md` · `.claude/rules/`는 고치지 않는다(R-1 · R-2). 예외는 step 8의 `evals/trigger/run_trigger.py` 하나다. 고쳐야 하면 blocked로 멈춘다.
- 커밋에 사람 이름 · 개인 컴퓨터 실제 경로를 쓰지 않는다. 지시문이 고른 두 낱말(step 4가 빼는 낱말과 그 짝)도 쓰지 않는다(R-5).
