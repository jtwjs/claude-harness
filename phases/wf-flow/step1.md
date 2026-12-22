# Step 1: measure-before

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/wf-2026-12-22/PRD.md: 「무엇을」 · 「수용 조건」의 AC-5 · AC-9
- docs/plans/wf-2026-12-22/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-5 · 「코드 지도」의 (없음)
- .claude/rules/non-obvious-patterns.md (이 레포의 함정 목록)

## 의도

- 채우는 수용 조건: AC-5 · AC-9의 바꾸기 전 값 — 전과 후를 같은 방법으로 재려면 바꾸기 전 설치본으로 먼저 잰다

## 작업

- tdd: false — 이 레포에는 테스트가 없다(ADR-072)
- kind: measure. 바꿀 파일이 없다. 검증 세션이 돌린다
- 냄새 세션 전: 신뢰한 홈 아래 임시 레포(레포 밖)에 지금 템플릿 규칙과 CLAUDE.md 틀을 깔고, `claude -p`(훅 끔 · 세션 저장 안 함 · dontAsk · 세션 모델)로 「파일 · 도구 없이 실린 냄새 목록 id를 모두 적어라. 없으면 없음」을 한 번 묻는다. 답 · 턴 수 · 첫 턴 입력 토큰 합(input + cache_creation + cache_read)을 summary에 적는다
- 발동 전: `python3 -I evals/trigger/run_trigger.py --evals evals/trigger/evals.json --cwd <스크래치 대상 레포> --out <스크래치>/before.json --runs 1 --workers 4 --model claude-opus-5-5 --only sdd,conductor,slack-writing,notion-writing,pr-write,commit`. 대상 레포는 `bash evals/trigger/make_target_repo.sh`로 스크래치에 만든다. 채점은 `python3 evals/trigger/rescore.py <결과> evals/trigger/evals.json`. 스킬마다 맞게 불린 수를 summary에 적는다
- 설명 글자 합 전: 스킬 27개 합 · 옮기지 않는 23개 합 · 모델이 부르는 6스킬 합
- 바꾸기 전 설명 뜨기(step 2 앞): `for f in plugins/claude-harness/skills/*/SKILL.md; do printf '%s	' "$(basename $(dirname $f))"; grep -m1 '^description:' $f; done > phases/wf-flow/descriptions-before.txt` (27줄). 지시문 할 것 10의 낱말은 「<할 것 10 낱말>」로 가린다(커밋 기록에 남기지 않는다)
- 이 step의 발동 전 값은 설치본으로 잰 참고 값이다. 견줄 전 값은 step 10이 바꾼 뒤와 같은 길(플러그인 폴더 옵션)로 다시 잰다
- 원자료는 레포 밖 스크래치에만 둔다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(이 레포 `verify`. 테스트는 없다, ADR-072)
- 결과 값이 summary에 있다(명령과 숫자)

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
