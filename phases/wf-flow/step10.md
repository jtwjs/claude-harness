# Step 10: measure-after

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/wf-2026-12-22/PRD.md: 「무엇을」 · 「수용 조건」의 AC-3 · AC-4 · AC-5 · AC-8 · AC-9
- docs/plans/wf-2026-12-22/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-5 · 「코드 지도」의 (없음)
- .claude/rules/non-obvious-patterns.md (이 레포의 함정 목록)

## 의도

- 채우는 수용 조건: AC-3 · AC-4 · AC-5 · AC-9(그리고 AC-8의 문장 뺌 판정) — 실제 환경 step. 바꾼 틀과 바꾼 설명으로 실제 세션을 돌린다

## 작업

- tdd: false — 이 레포에는 테스트가 없다(ADR-072)
- kind: measure. 바꿀 파일은 PR 본문에 실을 전후 글뿐이다. 검증 세션이 돌린다
- 냄새 세션 후: step 1과 같은 꼴의 새 임시 레포(신뢰한 홈 아래)에 바뀐 템플릿 규칙과 틀을 깔고 같은 질문을 한 번 묻는다. 통과: 도구 호출 0회 · 냄새 파일의 id 36개를 빠짐없이 글자 그대로 답한다
- 압축 뒤: 같은 세션을 저장해 두고 압축한 뒤 같은 질문을 다시 한다(세션 하나). 같은 기준. 압축을 돌리지 못하면 미확인으로 적는다
- 상시 비용: 두 세션의 첫 턴 입력 토큰 합과, 늘 실리는 규칙 파일(머리에 `paths:` 없는 것) 글자 합의 전 · 후
- 발동: step 8의 `--plugin-dir`로 둘을 잰다. 같은 문항 · 같은 모델(`claude-opus-5-5`) · `--runs 1` · `--only sdd,conductor,slack-writing,notion-writing,pr-write,commit`
  - 전: 기준 커밋 `adfbd430`의 플러그인을 스크래치에 풀어(`git archive adfbd430 plugins/claude-harness | tar -x -C <스크래치>/base`) 그 폴더로 잰다(120호출)
  - 후: 이 브랜치의 `plugins/claude-harness` 절대 경로로 잰다(120호출)
  - step 1의 설치본 값은 참고로만 적는다
  - 한 스킬이라도 전 · 후 맞게 불린 수가 2문항 넘게 갈리면, 그 스킬만 전 · 후 둘 다 `--runs 3`으로 다시 잰다. 3회 평균으로도 후가 전보다 2문항 넘게 떨어지면, 그 스킬의 주체 문장을 빼는 수정 step을 만든다(지휘 판정)
- 설명 전후 글: 바꾼 스킬마다 고치기 전 설명(`phases/wf-flow/descriptions-before.txt`) · 고친 뒤 설명 · 바꾼 이유 한 줄을 나란히 보인 표. 설명 글자 합은 같은 23개로 전 · 후를 견준다. 문장을 뺀 스킬은 「문장 뺌: 3회 평균 전 n · 후 m」. PR 본문에 싣는다. absorb의 고치기 전 설명은 떠 둔 파일처럼 지시문 할 것 10의 낱말을 「<할 것 10 낱말>」로 가린 채 싣는다(PR 본문에 그 낱말 0건)
- 횟수: 발동은 참고 120(끝남) · 전 120 · 후 120으로 모두 360호출, 냄새 세션 3(실패 때 1 더)이다. 위 3회 재측정은 그 스킬마다 240호출을 더한다. 이 밖으로 넘으면 멈추고 지휘에 보고한다
- 원자료는 레포 밖 스크래치에만, PR에는 숫자와 지운 출력만

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(이 레포 `verify`. 테스트는 없다, ADR-072)
- 결과 값이 summary와 PR 본문 초안에 있다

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
