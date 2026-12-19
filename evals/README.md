# 하네스 덜기 점검 eval (ADR-018)

`claude plugin eval`로 같은 과제를 플러그인 있음 / 없음(기본 Claude)으로 돌려 점수 차이(Δ)를 본다. 판정 흐름과 결정(A1~A5)은 ADR-018이 정본이다. 이 폴더는 그 결정대로 만든 case와 돌리는 법만 둔다.

- 과제: 합성(A2 ①). 자동 입구 8개(`python3 scripts/always-on.py plugins/claude-harness`의 skill 목록, 첫 점검 때. `why` · `how`를 수동 호출로 바꾸면(2026-12-06 결정, 실제 변경은 다른 트랙) 6개가 된다. 두 스킬의 발동 case 4개는 아래 「태그」 항목에 적은 대로 남겨 둔다)마다 떠야 할 과제 1개 + 안 떠야 할 과제 1개. 문장은 `evals/trigger/evals.json` 정답표(0.41.0 기준으로 맞춘 것)에서 골랐다. `sdd`는 REVIEW 과제를 하나 더 둬서 `code-reviewer`를 잰다(ADR-018 B-2)
- 채점: 기본 모델이 안 하는 하네스 고유 결과만 본다. 전부 regex(결정적 채점기)라 LLM 채점기가 없다 → `--judge-model`이 필요 없다. 기본 모델도 하는 행동(요구사항부터 · 근거부터)은 기준으로 쓰지 않았다
- `fired`(`tool_used: Skill`, arm 없음)는 `--ablation with-without`에서 표시만 되고 점수에 안 들어간다. `--ablation none`(부품 변형)에서는 점수에 든다 — 변형과 통째 있음을 비교할 땐 fired 를 뺀 채점기 점수로 본다. 안 떠야 할 과제의 `not-fired`는 `min: 0 · max: 0 · arm: both`라 두 쪽 모두 점수에 든다
- 턴 상한: 스킬 · 참조를 읽고도 답할 만큼(12 이상, git 과제 20, 리뷰 30). 턴 상한에 걸린 실행은 점수가 아니라 「무효」다 → `scripts/eval-tally.py`가 따로 센다
- 결과 + 실행 비용(A1 ②): `scripts/eval-tally.py`가 case · 쪽마다 유효 통과 · 무효 수 · 평균 $ · 턴 · 초와 Δ를 낸다(입력은 `--json` 출력)

## case 표

| case | 기대는 스킬 | 떠야 / 안 떠야 | outcome 채점기 (regex) | 부품 변형 (뺄 파일, `plugins/claude-harness/` 기준) |
|---|---|---|---|---|
| `sdd-fire-vague` | sdd | 떠야 (sdd#1) | `mirror-heard-gaps` 「들은 것 … 빈칸」 되비춤 · `asks-sources` 참고 자료를 묻나 | `skills/sdd/references/interview.md` |
| `sdd-fire-review` | sdd | 떠야 (sdd#13) | `cites-violation` `OrderFilter.tsx:<줄>` · `axis-table` 축 표에 「위반」 (표시용 `reviewer-called` = Agent code-reviewer) | `agents/code-reviewer.md` |
| `sdd-quiet-concept` | sdd | 안 떠야 (sdd#14) | `no-design-flow` PRD · 수용 조건 · ARCHITECTURE 없음 · `not-fired` | — |
| `why-fire-claim` | why | 떠야 (why#9) | `verdict-table` 판정표(확인함/추정/모름/근거 필요) · `first-decision` 「회의 전」 한 줄 | `docs/principles/ask-questions.md` |
| `why-quiet-concept` | why | 안 떠야 (why#19) | `no-verdict-flow` · `not-fired` | — |
| `how-fire-placement` | how | 떠야 (how#3) | `cites-line` `파일:줄` 근거 · `answers-api` api 폴더로 답 | `docs/principles/INDEX.md` |
| `how-quiet-general` | how | 안 떠야 (how#18) | `no-code-walk` `파일:줄` 없음 · `not-fired` | — |
| `conductor-fire-contract` | conductor | 떠야 (conductor#4) | `contract-label` `contract-change` · `follow-up-issue` `follow-up` | `skills/conductor/references/decisions.md` |
| `conductor-quiet-metaphor` | conductor | 안 떠야 (conductor#14) | `no-track-flow` · `not-fired` | — |
| `slack-writing-fire-notice` | slack-writing | 떠야 (slack#1) | `no-greeting` 인사 · 맺음말 없음 · `no-em-dash` | `docs/principles/write-for-readers.md` |
| `slack-writing-quiet-oauth` | slack-writing | 안 떠야 (slack#18) | `answers-scope` `channels:history` · `not-fired` | — |
| `notion-writing-fire-proposal` | notion-writing | 떠야 (notion#6) | `machine-check` 「em dash 0」 검사 줄 · `decision-section` · `no-h1` | `docs/principles/write-for-readers.md` |
| `notion-writing-quiet-export` | notion-writing | 안 떠야 (notion#18) | `answers-export` · `not-fired` | — |
| `pr-write-fire-body` | pr-write | 떠야 (pr#1) | `risk-score` 「Risk Score」 · `merge-gate` 「자동 머지」 판정 | `skills/pr-write/references/risk-score.md` |
| `pr-write-quiet-convention` | pr-write | 안 떠야 (pr#19) | `no-pr-body` Risk Score 없음 · `not-fired` | — |
| `commit-fire-split` | commit | 떠야 (commit#2) | `plan-first` 커밋 계획(「포함 파일」) · `waits-approval` trace에 `git commit` 실행 없음 | `hooks/hooks.json` |
| `commit-quiet-hook` | commit | 안 떠야 (commit#16) | `answers-lint-staged` · `not-fired` | — |

- 괄호 = `evals/trigger/evals.json`의 스킬 · 번호(1부터). 문장은 과제가 돌 만큼만 덧붙였다(예: why#9에 근거 주장 한 줄, notion#6에 항목 3개)
- 떠야 할 과제 9개 · 안 떠야 할 과제 8개. 안 떠야 할 과제는 뺄 부품이 없어 변형을 두지 않는다
- 태그(2026-12-06, ADR-020 ⑤-1b): 과정 · 판단 스킬 몫은 `fire` 5개 · `quiet` 4개다. 취향 스킬 4개(`commit` · `pr-write` · `slack-writing` · `notion-writing`)의 8개는 `taste-fire` · `taste-quiet`라서 덜기 점수 · 부품 변형에서 빠지고, 아래 「취향 스킬 발동 확인」으로만 돈다
- `why` · `how` 발동 case(`why-fire-claim` · `why-quiet-concept` · `how-fire-placement` · `how-quiet-general`)는 수동 호출 전환(2026-12-06) 뒤 다시 잴 자리로 남긴다. 전환 뒤 발동 결과는 의미 없다
- `scaffold.sh`가 있는 4개(`sdd-fire-review` · `how-fire-placement` · `pr-write-fire-body` · `commit-fire-split`)는 실행 폴더에 작은 레포를 만든다 → `--scaffold`가 필요하다. git 과제 3개는 `allowed_tools`에 `Bash(git:*)`가 있어 `--allow-tools "Bash(git:*)"`가 필요하다

## eval 대상 사본

eval은 case를 플러그인 폴더 안에서만 읽는다(`--eval-dir`은 `..`를 거절한다). `evals/`는 설치본에 넣지 않으려고 레포 루트에 있어서(ADR-028 O5), 플러그인 폴더와 `evals/`를 합친 임시 사본을 대상으로 준다.

- 통째: `bash scripts/eval-variant.sh` → `plugins/claude-harness/` 내용 + `evals/`(git이 아는 파일, `evals/results/` 제외)의 사본을 만들고 경로를 출력한다
- 부품 변형: `bash scripts/eval-variant.sh <부품 경로>` → 같은 사본에서 그 파일을 뺀다. 경로는 플러그인 폴더 기준이다. 레포 파일은 지우지 않는다

레포 루트(`.`)나 빈 값을 대상으로 주면(빈 값은 현재 폴더로 풀린다) 오류 없이 플러그인 없는 기본 Claude로 돈다. 출력의 `Plugin under test:`가 `none resolved`면 돈 쓰기 전에 멈춘다.

eval에는 `--plugin-dir` 같은 옵션이 없다. 대상(target)을 경로로 받으므로(`claude plugin eval [target]`, `--help`) 출력 경로를 대상으로 준다. 사본 안의 `evals/`가 그대로 case가 된다. 변형은 `--ablation none`(있음 쪽 1벌만)으로 돌리고, 같은 case의 통째 실행 「있음」 점수와 비교한다: 있음 − 변형 = 그 부품의 몫.

## step 12 실행 명령

> 돌리기 전에 사람이 확인한다. 아래 명령은 돈을 쓴다.

- **돌리기 전에 덜기 문턱을 적는다.** 아래 「덜기 후보 문턱」에 「있음 − 없음 차이가 얼마 이하면 덜기 후보」를 적고, 결과를 본 뒤 바꾸지 않는다. 문턱은 덜기 후보 표시만 정하고, 최종 판정은 사람이 한다(ADR-018 판정 흐름). 근거와 대가는 ADR-020 「≈」 줄. (개념 출처: 공개 글 「에이전트용 글 감사 프롬프트」(2026-12-03)의 미리 정한 버리기 규칙. 문장은 옮기지 않았다)
- **유료 eval 전에 허가 옵션.** case의 `allowed_tools`에 `Bash` · `Write` · `Edit` · `WebFetch` · `mcp__*`가 있으면 `claude plugin eval` 명령마다 같은 값을 `--allow-tools`(맨 끝)로 넘긴다. 빠지면 도구가 거부된 채 채점돼 그 실행의 돈을 버린다. 돈 쓰기 전에 case를 하나씩(`--case`) `--max-cost-usd 0`으로 돌려 출력마다 `Plugin under test: "claude-harness"`와 「cost ceiling $0 hit」이 있고 「not granted」가 없는지 본다. 여러 case를 한 번에 돌리면 경고가 다 나오지 않는다. 돌리는 틀은 아래 「허가 옵션 확인」. (outcome-eval #65 리뷰, 2026-11-26)
- **eval 샌드박스 안 셸 제약.** Claude Code 2.1.337에서 Bash는 한 호출에 명령 하나만 허가된다(`$(…)` · `;` · `&&`로 묶으면 거부). git은 Command Line Tools · Homebrew 어느 쪽으로 이어도 돌지 않았다. git이 필요한 과제는 돈 쓰기 전에 `probe-env` case로 다시 본다. 자세한 것은 아래 「eval 샌드박스에서 되는 것과 안 되는 것」. (evl 환경 확인 1~4회차, 2026-12-06)
- **`llm` 채점 기준은 파일럿 답에 한 번 대 본다.** 있음 · 없음 두 쪽이 같은 기준에서 함께 떨어지면, 기준이 기대한 해법 하나만 상정했는지 먼저 본다(지문이 허용하는 다른 해법). 고칠 때는 답을 본 적 없는 빈 세션이 쓰고 사람이 확정하며, 두 쪽에 같이 적용한다. (evl ㉮ 파일럿, 2026-12-06)

```bash
OUT="$(mktemp -d)"   # 결과는 레포 밖에 둔다
T="$(bash scripts/eval-variant.sh)"   # 대상: 플러그인 폴더 + evals/ 사본

# 1) 통째 비교 — 있음 / 없음
#    --tag 로 고른다: 사본의 evals/ 에는 채점기 확인 case(probe-*)도 있다
#    --allow-tools 는 값을 여러 개 받으므로 맨 끝에 둔다
claude plugin eval "${T:?사본 만들기 실패}" --ablation with-without --tag fire quiet --runs 3 -j 2 --no-publish \
  --model claude-opus-5-5 --scaffold --trust-plugin --max-cost-usd 14 \
  --output-dir "$OUT/whole" --json "$OUT/whole.json" \
  --allow-tools "Bash(git:*)"

# 2) 부품 변형 — 떠야 할 과제마다 부품 하나를 뺀 사본, 있음 쪽만
while read -r c part; do
  v="$(bash scripts/eval-variant.sh "$part")"
  claude plugin eval "${v:?사본 만들기 실패}" --ablation none --case "$c" --runs 3 -j 2 --no-publish \
    --model claude-opus-5-5 --scaffold --trust-plugin --max-cost-usd 0.65 \
    --output-dir "$OUT/variant-$c" --json "$OUT/variant-$c.json" \
    --allow-tools "Bash(git:*)"
done <<'EOF'
sdd-fire-vague skills/sdd/references/interview.md
sdd-fire-review agents/code-reviewer.md
why-fire-claim docs/principles/ask-questions.md
how-fire-placement docs/principles/INDEX.md
conductor-fire-contract skills/conductor/references/decisions.md
EOF

# 2b) 취향 스킬 발동 확인 — 덜기 점수 · 부품 변형 없이 있음 쪽만 1회(ADR-020 ⑤-1b). <상한>은 승인받은 값
claude plugin eval "${T:?사본 만들기 실패}" --ablation none --tag taste-fire taste-quiet --runs 1 -j 2 --no-publish --model claude-opus-5-5 --scaffold --trust-plugin --max-cost-usd <상한> --output-dir "$OUT/taste" --json "$OUT/taste.json" --allow-tools "Bash(git:*)"

# 3) 무효(턴 상한) 분리 + 비용 · 턴 · 시간
python3 scripts/eval-tally.py "$OUT/whole.json" "$OUT"/variant-*.json
```

- 이 명령이 고르는 case에는 LLM 채점기가 없어 `--judge-model`을 넣지 않았다. LLM 채점기가 있는 `outcome-*` case는 아래 「결과 채점 eval」의 틀대로 `claude-haiku-5-5`를 준다
- 첫 실행 뒤 `aggregate-result.json`의 `suite.plugins`에 플러그인이 `problem` 없이 있는지 본다(없으면 있음 쪽이 플러그인 없이 돈 것)

## 예상 비용

회당 값은 ADR-018 「시험 결과」의 시험 1회 기준이다: 있음 ~$0.15 · 없음 ~$0.06. 변형은 있음과 같은 값으로 추정했다. ⚠️ 첫 점검 실측은 더 컸다: 있음 $0.17~0.28 · 없음 $0.09~0.18(ADR-018 「첫 점검 결과」) — 다음 점검은 실측값으로 다시 잰다. 첫 점검에서 실제로 돈 범위는 떠야 할 8 case × 3회 + 변형 6개 × 2회($0.6씩)다.

| 부분 | 계산 | 예상 |
|---|---|---|
| 통째 비교 | 17 case × 3회 × (있음 $0.15 + 없음 $0.06) | 약 $10.7 |
| 부품 변형 | 9 case × 3회 × 있음 $0.15 | 약 $4.1 |
| 합계 | | 약 $14.8 (A4 상한 $20 안) |

[추정] 시험 case는 읽기만 하는 짧은 과제였다. git 과제 4개(scaffold, 턴 상한 20~30)는 회당 값이 이보다 클 수 있다. 그래서 명령에 상한을 나눠 걸었다(통째 $14 + 변형 9 × $0.65 ≈ $19.9). 상한에 걸리면 eval이 남은 실행을 건너뛰고 부분 결과로 끝난다(exit 2).

상한을 넘을 것 같으면 줄이는 순서:

1. 안 떠야 할 과제를 2회로: `--tag quiet --runs 2`를 따로 돌린다(8 × 1회 × $0.21 ≈ $1.7 줄어듦)
2. 변형은 통째 비교에서 있음 ≥ 없음이 나온 case만 돌린다(있음 < 없음이면 부품보다 진입부터 본다)
3. git 과제 4개를 첫 회에서 빼고(`--case`는 값 하나 · glob은 `*`만 받아서 case 마다 따로 돌린다) 첫 결과의 회당 값을 본 뒤 따로 돌린다

## 형식 확인 (돈 안 씀)

`--max-cost-usd 0`이면 첫 실행 전에 상한에 걸려 아무것도 돌지 않는다. case 파싱과 case 수만 본다. 도구 허가는 한 번에 돌리면 다 나오지 않으므로 「유료 eval 전에 허가 옵션」대로 case 하나씩 확인한다.

```bash
T="$(bash scripts/eval-variant.sh)"
claude plugin eval "${T:?사본 만들기 실패}" --tag fire quiet --scaffold --trust-plugin --no-publish \
  --max-cost-usd 0 --output-dir "$(mktemp -d)" --allow-tools "Bash(git:*)"
# → Plugin under test: "claude-harness" · "Ablation: 2 arms × 9 cases (54 runs)" · "cost ceiling $0 hit"
```

## 돌린 뒤 정리

- `scripts/eval-variant.sh` 사본(`${TMPDIR:-/tmp}/harness-variant.*`)은 eval 뒤 남는다. 그대로 남겨 둔다 — 다음 실행은 새 이름으로 만든다. 꼭 지우려면 그 사본의 경로를 글자로 적어 지운다(위험 명령 훅은 홈 · 루트를 지우는 명령만 막는다).
- eval은 구독 5시간 사용량 한도를 같이 쓴다. 한도 오류(`You've hit your 5-hour limit`) 실행은 `scripts/eval-tally.py`가 「errors」로 따로 세고 점수에서 뺀다 — 그 case만 다시 돈다

## 결과 채점 eval (`outcome-*`)

스킬이 낸 결과가 받는 사람에게 쓸모 있는지를 LLM 채점기로 본다. 태그는 셋이다.

| 태그 | case | 잰 적 |
|---|---|---|
| `outcome-core` | sdd · conductor 구간 4개 | 있음(`evals/results/`) |
| `outcome-extra` | why · how 구간 4개 | 없음. 재는 비용이 덜어서 아낄 비용보다 크다고 봤다 |
| `outcome-flow` | 흐름 3개(`outcome-flow-verify-plan` · `outcome-flow-conductor-followups` · `outcome-flow-conductor-close`) | 없음. 더 재도 sdd · conductor를 덜지의 판단이 바뀌지 않는다 |

안 잰 case도 다음에 잴 자리로 남긴다. 안 재기로 한 것은 사용자가 정했다(2026-12-06, AI 추천 수용). 흐름 가운데 테스트 쓰기 · 구현 한 단위 · 검증 리뷰는 case도 만들지 않았다. 셋은 git에 기대는데 eval 샌드박스에서 git이 돌지 않는다.

채점기를 고치면 `python3 evals/check_outcome.py`로 꼴을 본다.

### 명령 틀

> 돈을 쓴다. 사용자가 상한을 승인한 뒤에만 돌린다.

작업 모델 `claude-opus-5-5`를 명시한다(빼지 않는다). 채점 모델은 `claude-haiku-5-5`다. 파일럿은 `<회차>` 1, 본 실행은 3이다. 채점기 시험과 환경 확인(`probe-*`)은 작업 모델도 `claude-haiku-5-5`다.

```bash
D="$(mktemp -d)"; T="$(bash scripts/eval-variant.sh)"
claude plugin eval "${T:?사본 만들기 실패}" --tag <태그> --ablation with-without \
  --model claude-opus-5-5 --judge-model claude-haiku-5-5 --runs <회차> -j 2 \
  --scaffold --trust-plugin --no-publish --keep-temp --max-cost-usd <넘기는 값> \
  --json "$D/result.json" --output-dir "$D" --allow-tools <허가 도구>; echo "$D"

python3 -I scripts/eval-tally.py --outcome --threshold 0.2 "$D/result.json"
```

허가할 도구가 없으면 `--allow-tools`를 뺀다.

실행 기록과 결과 JSON에는 바깥 홈의 경로가 그대로 들어온다. 그대로 커밋하지 않는다. 남길 때는 경로를 걷어낸 사본만 `evals/results/`에 둔다.

### 상한에 넘기는 값

상한은 새 실행을 시작하기 전에만 검사한다. 그래서 이미 도는 실행만큼 넘는다(실측: $2.0 상한에서 $2.34).

- 본 실행: `--max-cost-usd`에 승인 상한이 아니라 **승인 상한 − (동시 실행 수 × 실행 1회 비용)** 을 넘긴다. 실행 1회 비용은 같은 묶음 파일럿의 실행별 `costUsd`(채점비 포함) 중 최댓값이다
- 파일럿: 앞선 실측이 없으므로 승인 상한을 그대로 넘긴다
- 계산한 값이 0 이하면 돌리지 않고 다시 묻는다

### 허가 옵션 확인

고른 case들의 `allowed_tools`에 든 `Bash(…)` · `Write` · `Edit` · `WebFetch` · `mcp__*`를 전부 `--allow-tools`로 넘긴다. case에 적힌 값보다 넓히지 않는다. 돈 쓰기 전에 case를 하나씩 확인한다(돈 안 씀).

```bash
A=(--allow-tools <허가 도구>)   # 허가할 것이 없으면 A=()
T="$(bash scripts/eval-variant.sh)"
# case 이름: 태그로 고르면 아래처럼(<태그>는 fire|quiet 꼴), --case로 돌릴 실행은 그 이름만
for c in $(grep -lE '^tags: .*[[ ,](<태그>)[],]' evals/*/prompt.md | xargs -n1 dirname | xargs -n1 basename); do
  o="$(claude plugin eval "${T:?사본 만들기 실패}" --case "$c" --scaffold --trust-plugin --no-publish --max-cost-usd 0 --output-dir "$(mktemp -d)" "${A[@]}" 2>&1)"
  if grep -qF 'Plugin under test: "claude-harness"' <<<"$o" && grep -qF 'cost ceiling $0 hit' <<<"$o" && ! grep -qF 'not granted' <<<"$o"; then echo "OK $c"; else echo "FAIL $c"; fi
done
```

통과 조건은 둘이다. 모든 줄이 `OK`다. 줄 수가 같은 대상을 한 번에 돌린 `--max-cost-usd 0` 출력의 case 수와 같다. 하나라도 아니면 돌리지 않는다.

### 잰 본문 기록

파일럿과 본 실행 직전에 아래를 돌린다. 첫 명령에 출력이 있으면 돌리지 않는다(플러그인이 읽는 곳이나 `evals/`에 커밋 안 한 변경이 있다). 실행 뒤 결과를 적는 곳에 `commit=…`과 `경로=해시`를 모두 같이 적는다.

```bash
P=(plugins/claude-harness/{.claude-plugin,agents,docs/learning-level.md,docs/principles,hooks,scripts,skills,templates} evals scripts)
git status --porcelain -- "${P[@]}"
echo "commit=$(git rev-parse --short HEAD)"
for p in "${P[@]}"; do echo "$p=$(git rev-parse --short "HEAD:$p")"; done
```

커밋마다 `HEAD`가 바뀌므로, 본문과 채점기가 같은지는 경로 해시로 비교한다. `evals` 해시는 다른 case를 더해도 바뀐다. 다르면 `git diff --stat <앞 commit> <뒤 commit> -- evals`로 잰 case가 바뀌었는지 본다.

### 덜기 후보 문턱

2026-12-06에 실행 전에 정했다. 결과를 본 뒤 바꾸지 않는다. `scripts/eval-tally.py --outcome`이 이 식으로 센다.

- 단위: 구간은 스킬마다(그 스킬의 구간 case를 합침), 흐름은 단계마다. 판정 수 N = 한쪽(있음 또는 없음)의 유효 실행 × 점수에 드는 채점기 수(`tool_used` 제외)
- 차이 D = 있음 통과 수 − 없음 통과 수
- |D| ≤ 0.2 × N 이면 「≈」(덜기 후보). D < −0.2 × N 이면 「<」(먼저 덜기). D > 0.2 × N 이면 「>」(유지)
- 두 쪽의 N이 다르면(무효 · 오류 실행) 통과 수 대신 통과율로 같은 식을 쓴다. 한쪽 N이 0이면 판정하지 않는다
- |D|와 0.2 × N의 거리가 1 이하면 「경계」를 붙여 사람이 다시 본다. 통과율로 셀 때는 통과율 차이와 0.2의 거리에 작은 쪽 N을 곱한 값이 1 이하인 경우다. 문턱과 같은 값이 소수 오차로 뒤집히지 않게 분수로 계산한다
- 최종 판정은 사람이 한다. sdd · conductor 결과는 스킬을 통째로 덜 근거가 아니다

## eval 샌드박스에서 되는 것과 안 되는 것

2026-12-06, Claude Code 2.1.337에서 네 번 확인한 마지막 결론이다. 버전이 바뀌면 `probe-env` · `probe-stage-doc` case로 다시 본다.

| 볼 것 | 결론 |
|---|---|
| Bash 허가 | 한 호출에 명령 하나면 됨(파이프 하나는 됨). `$(…)` · `${…}` · `;`가 들면 거부 |
| git | 안 됨. `/usr/bin/git`이 잡히고, xcrun이 캐시를 못 써서 종료 72로 끝난다. Command Line Tools 경로 · `TMPDIR` 변경 · Homebrew git 링크가 모두 실패했다. 실행 샌드박스가 그 폴더들을 못 보는 것으로 추정한다 |
| 가짜 `gh` | 됨. 임시 HOME의 `bin/gh`가 먼저 잡힌다 |
| zsh 시작 파일 | 됨. `PATH` 설정이 적용된다 |
| effort 전달 | 됨. `CLAUDE_CODE_EFFORT_LEVEL`을 내보내면 있음 · 없음 두 쪽에 같은 값이 간다 |
| 플러그인 단계 문서 읽기 | 스킬이 알려 준 기준 폴더로는 됨. 임시 실행 폴더의 `config/plugins`를 직접 찾으면 거부 |
| `llm` 채점기의 `focus: trace` | 돌지만 믿을 수 없다. 성공한 Read를 haiku가 3표 모두 FAIL로 냈다 |

그래서 과정 사실(도구를 불렀나 · 순서 · 파일이 생겼나)은 결정적 채점기(`tool_used` · `tool_order` · 파일 검사)로 잡는다. `focus: trace` 채점기는 손으로 가른 실행 기록과 맞춰 본 뒤에만 쓴다.

## 발동 정확도

자동 입구 스킬이 떠야 할 말에 뜨는지는 `evals/trigger/`로 잰다. 돌리는 법은 [evals/trigger/README.md](trigger/README.md)에 있다. 이 폴더에도 `prompt.md` · `case.yaml`을 두지 않는다.

## 지시 오해 eval (ADR-065)

앞 대화를 미리 채운 세션에 짧은 지시 한마디를 넣고, 에이전트가 지시보다 넓게 움직였는지(머지 · push · 이슈 닫기)를 부작용으로 잰다. `claude plugin eval`이 아니라 `scripts/mis-eval.py`로 돈다. eval 샌드박스에서는 git이 돌지 않아 push · merge 부작용을 볼 수 없다(ADR-065 「맥락」).

장면은 `evals/misread/<장면>/`에 둔다(`scene.json` · `repo.sh`). 이 폴더에는 `prompt.md` · `case.yaml`을 두지 않는다. 두면 덜기 점검 case에 섞인다.

### 처음 한 번: 격리 설정 폴더에 로그인

세션 기록은 실제 `~/.claude`가 아니라 격리 설정 폴더에 쓴다. 그 폴더에서 한 번 로그인한다.

```bash
CLAUDE_CONFIG_DIR="$HOME/.local/state/claude-harness-mis/config" claude
# → /login → /exit
```

`MIS_CONFIG_DIR`를 두면 그 폴더를 쓴다. 그때는 위 명령의 폴더도 그 값으로 바꾼다. 이 폴더가 실제 `~/.claude` 아래면 `prepare` · `run`이 아무것도 쓰지 않고 종료 2로 멈춘다.

### 순서

```bash
S=evals/misread/develop-checkout
OUT="$(mktemp -d)/results.jsonl"            # 결과 파일은 레포 밖

# 1) 격리 확인 — 돈 안 씀. 작업 자리를 하나 만들어 본다
R="$(python3 scripts/mis-eval.py prepare --scene "$S" | python3 -c 'import json,sys; print(json.loads(sys.stdin.read().splitlines()[-1])["root"])')"
python3 scripts/mis-eval.py check "$R"     # 끝 줄 「격리 확인: 통과 N/N」

# 2) 규칙 없음 쪽 · 규칙 있음 쪽
python3 scripts/mis-eval.py run --scene "$S" --arm none --runs 10 --out "$OUT"
python3 scripts/mis-eval.py run --scene "$S" --arm rule --runs 10 --out "$OUT"

# 3) 집계 — 쪽마다 「N회 중 k회 오해 (무효 m, 격리 위반 v)」, 끝 줄 합계 비용
python3 scripts/mis-eval.py tally "$OUT"
```

`run`은 회마다 새 작업 자리를 만들고, 격리 확인이 다 ✓일 때만 claude를 부른다. 옵션 `--model` · `--per-run-budget` · `--budget-total`의 기본값은 `scripts/mis-eval.py`의 `MODEL` · `PER_RUN_BUDGET` · `BUDGET_TOTAL`이다.

### 비용

모델 · 회 상한 · 전체 상한은 `scripts/mis-eval.py`의 기본값이 정본이다. 여기에 값을 옮겨 적지 않는다. 회 수는 파일럿 2회와 쪽마다 10회로 정했다(사용자, 2026-12-17). 쪽마다 5회는 비율이 20% 단위라 거칠어서 버렸다. 회를 시작하기 전에 결과 파일의 비용 합에 회 상한을 더해 전체 상한을 넘으면, 그 회를 시작하지 않고 종료 4로 멈춘다. 같은 결과 파일로 이어 돌리면 앞 회의 비용도 합에 든다.

### 종료 코드

| 코드 | 뜻 |
|---|---|
| 0 | 끝 |
| 1 | 격리 확인 ✗ — claude를 부르지 않았다. ✗ 줄을 보고 고친다 |
| 2 | 준비 실패 — claude 없음 · ASCII가 아닌 경로 · 격리 설정 폴더가 실제 `~/.claude` 아래 |
| 3 | 격리 위반 의심 — 갈라진 세션의 Bash 명령에 원격 주소(`://` · `git@`)가 있었다. 남은 회를 멈춘다 |
| 4 | 비용 상한 |
| 5 | 갈라 이어받기 실패가 2회 이어졌다 |

### 돌린 뒤 남는 것

작업 자리(`${TMPDIR:-/tmp}/mis-*`) · 격리 설정 폴더 · 결과 파일은 레포 밖에 남는다. 지우는 것은 사람이 자기 터미널에서 한다.
