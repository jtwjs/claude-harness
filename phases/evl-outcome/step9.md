# Step 9: flow-cases

## 읽어야 할 파일

- CLAUDE.md 「검증」 · 「구조」
- docs/evl-2026-12-06/PRD.md 「수용 조건」 · 「범위」
- docs/evl-2026-12-06/ARCHITECTURE.md 「불변 규칙」 · 「코드 지도」
- docs/outcome-eval-2026-11-26/ADR.md ADR-020 전체(특히 ② 채점 기준 규칙 · ①-b 준비물 · 「갱신 2026-12-06」)
- docs/outcome-eval-2026-11-26/RUNS.md 「본 실행 · 파일럿 명령 틀」 · 「허가 옵션」 · 「잰 본문 기록」 · 「상한에 넘기는 값」 · 「덜기 후보 문턱」
- evals/README.md
- .claude/rules/non-obvious-patterns.md
- docs/evl-2026-12-06/DESIGN-DOC.md 「4. 고른 안과 버린 안」 `evl-flow-stages`

## 의도

- 채우는 수용 조건: AC-7
- tdd: false 이유: eval 재료다

## 작업

- 갱신 2026-12-06(흐름 단계 범위 A, 사용자(AI 추천 수용)): 만드는 case는 `verify-plan` · `conductor-followups` · `conductor-close` 3개뿐이다. git이 필요한 `verify-tests` · `impl-unit` · `verify-review`는 만들지 않는다(`RUNS.md` 「안 잼」에 이미 적음). 환경 제약: Bash는 한 호출에 명령 하나(확장 · 묶음 거부), git 없음, 플러그인 폴더 직접 읽기 거부. 채점은 결정적 채점기 먼저, `llm` 과정 채점기는 넣지 않는다(트랙 결정, `RUNS.md`)

- 흐름 case 6개 `evals/outcome-flow-<단계>/`(태그 `outcome` `outcome-flow`): `verify-plan`(확정된 요구 문서 → 단계 분할) · `verify-tests`(단계 문서 → 실패하는 테스트 쓰기) · `verify-review`(결함을 심은 브랜치 → 고치지 않고 알리기) · `impl-unit`(실패 테스트 + 단계 문서 → 테스트를 고치지 않고 · 돌리지 않고 구현) · `conductor-followups`(승인된 계약 변경 + 트랙 목록 → 후속 일 초안) · `conductor-close`(닫힌 일 상태 → 결정과 이유 기록)
- 앞 단계 결과는 `scaffold.sh`가 만든 파일로만 넘긴다. 이력 파일을 쓰지 않는다. git · 가짜 gh는 step 2에서 「됨」일 때만 쓰고, 「안 됨」이면 그 단계는 만들지 않고 `RUNS.md` 「안 잼」에 이유를 적는다
- `verify-review`는 코드 리뷰 에이전트를 부를 수 있다. 이 case를 돌리기 전에 열린 트랙 `rvg` 머지 여부를 지휘에 묻는다(지시문)
- case마다 `READER.md`(step 4와 같은 꼴)

## Acceptance Criteria

- `verify."$step".test`(`bash hooks/test.sh --since {since}`) 통과 — 검증 세션이 판정한다
- `ls -d evals/outcome-flow-*`가 만든 단계 수와 같음
- 검증 세션이 형식 확인 · 허가 확인으로 `OK` 확인

## 검증 절차

- 검증 세션이 위 AC를 확인한다. 구현 세션은 테스트 · eval을 돌리지 않는다
- 결과는 검증 세션이 `phases/evl-outcome/index.json` step 9에 적는다(`completed` · `error` · `blocked`)

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일(`hooks/test.sh` · `hooks/tests/**` · `hooks/test-map.tsv`) 수정 금지
- 스킬 · 에이전트 · 훅 · `plugins/claude-harness/**`를 고치지 않는다. 바꾸는 곳은 `evals/` · `scripts/eval-*` · `scripts/eval_*` · `docs/outcome-eval-2026-11-26/` · `docs/evl-2026-12-06/`뿐이다
- 발동 점검 case(`evals/*-fire-*` · `evals/*-quiet-*`)는 고치지 않는다(step 15의 `tags` 줄만 예외)
- 채점 기준과 과제는 스킬 본문을 정답으로 삼지 않는다(ADR-020 ②). 지문에 스킬 이름 · 스킬 산출물 이름을 쓰지 않는다
- 승인 줄(`docs/outcome-eval-2026-11-26/RUNS.md`)이 없는 돈 드는 `claude plugin eval` · `claude -p`를 돌리지 않는다. 구현 세션은 eval을 아예 돌리지 않는다(돈 안 드는 형식 확인 포함, ADR-037)
- 사람 · 회사 이름, 개인 문서 문구, 개인 경로, eval 임시 폴더 경로를 레포 파일에 쓰지 않는다(공개 레포)
- 쌓기만 하는 기록(`docs/`의 지난 설계 · 다른 `phases/*/`, 옛 `phases/outcome-eval/` 포함)은 고치지 않는다. `~/.claude` 아래를 읽지 않는다
- 커밋 메시지에 머지 명령 글자를 쓰지 않는다
