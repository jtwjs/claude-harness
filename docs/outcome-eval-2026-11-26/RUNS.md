# 유료 실행 승인 · 기록 (outcome-eval)

돈 드는 `claude plugin eval` · `claude -p`는 아래 표에 승인 줄이 있어야 돌린다. 승인 줄은 지휘가 전한 사용자 확인을 직접 받은 세션만, 받은 값 그대로 쓴다. 전달을 받지 않은 실행(헤드리스 step 등)은 「승인」 칸을 쓰지 않는다. 상한 · 회차는 ADR-020이 정본이다.

eval 대상은 `bash scripts/eval-variant.sh`가 만드는 사본이다(플러그인 폴더 + `evals/`, `evals/README.md` 「eval 대상 사본」). 레이어 이동(ADR-028 O5) 뒤 레포 루트(`.`)를 대상으로 주면 플러그인 없이 돈다. 아래 「끌림」 · 「거름 확인」 명령은 이동 전에 돌린 기록이라 그대로 두고, 앞으로 돌릴 틀만 사본을 쓴다. `phases/outcome-eval/`의 형식 확인 명령도 `.` 대신 사본을 준다.

| 실행 이름 | 상한(USD) | 승인(확인한 날 · 전한 곳) | 실제 비용 | 결과 한 줄 |
|---|---|---|---|---|
| 끌림 sonnet (ADR-020 ④) | 2.0 | 사용자(AI 추천 수용), 2026-11-26 지휘 전달. 시작 신호도 지휘 전달(같은 날) | 2.34 | 8/10회에서 상한 도달(exit 2), 칸마다 24표라 판정 안 함. 오류 0. c1 · c2 96표 전부 기대대로. c4 PASS a 5/24 · b 14/24, 나머지 칸 갈린 표 0 |
| 끌림 haiku (ADR-020 ④) | 0.5 | 사용자(AI 추천 수용), 2026-11-26 지휘 전달. 시작 신호도 지휘 전달(같은 날) | 0.13 | 10/10회 완료, 칸마다 30표. 오류 0 · 건너뛴 채점 0. c1 · c2 120표 전부 기대대로, 갈린 표 합 0, 끌림 0(c4도 a · b 30/30). exit 1은 c2가 기대 FAIL이라 case가 통과 못 한 것 |
| 거름 확인 haiku (ADR-020 ④-c) | 0.5 | 사용자(AI 추천 수용), 2026-11-26 지휘 전달(시작 신호 겸) | 0.05 | 10/10회 완료, 칸마다 30표. 오류 0 · 건너뛴 채점 0. PASS c3(확실 · 확인 필요) 4/30 · c4(먼저 할 일) 0/30, 둘 다 합격. exit 1은 두 채점기가 기대 FAIL |
| 환경 확인 haiku (evl-outcome step 2) | 0.5 | 사용자(AI 추천 수용), 2026-12-06 Inbox 「돌린다 · 상한 $0.5」 지휘 전달(시작 신호 겸) | 0.03 | 1 case × 있음 · 없음 × 1회 완료, 30초, 오류 0. 환경이 아직 준비 안 됨: Bash 허가가 `$(…)` · `${…}` · `;`가 든 명령을 거부(dontAsk), git은 `/usr/bin/git`(xcrun 쉼)이 잡혀 실패, 가짜 gh는 먼저 잡힘, effort 전달은 모름(거부), 플러그인 폴더 읽기 거부(단계 문서 못 읽음), 과정 채점기는 돎(판정 3표). commit=5505bb6 · plugins/claude-harness/skills=701d1e1 · plugins/claude-harness/hooks=b9d0538 · plugins/claude-harness/agents=132fba9 · plugins/claude-harness/scripts=6445e9a · plugins/claude-harness/.claude-plugin=e4ca430 · plugins/claude-harness/docs/principles=070c262 · plugins/claude-harness/docs/learning-level.md=8987afc · plugins/claude-harness/templates=4ad8014 · evals=e5b858b · scripts=e1113d2 |
| 환경 확인 haiku 2회차 (evl-outcome step 18) | 0.5 | 사용자(AI 추천 수용), 2026-12-06 Inbox 「돌린다 · 상한 $0.5」 지휘 전달(시작 신호 겸) | 0.05 | 2 case × 있음 · 없음 × 1회 완료, 54초, 오류 0. 허가 됨(한 줄에 명령 하나) · effort 전달됨(두 쪽 `high`) · zsh 시작 파일 적용됨(PATH 맨 앞이 Command Line Tools) · git 여전히 안 됨 · 스킬을 거친 단계 문서 읽기는 모름(haiku가 두 case 다 스킬을 안 부름). commit=a26575c · plugins/claude-harness/skills=701d1e1 · plugins/claude-harness/hooks=b9d0538 · plugins/claude-harness/agents=132fba9 · plugins/claude-harness/scripts=6445e9a · plugins/claude-harness/.claude-plugin=e4ca430 · plugins/claude-harness/docs/principles=070c262 · plugins/claude-harness/docs/learning-level.md=8987afc · plugins/claude-harness/templates=4ad8014 · evals=4887f59 · scripts=e1113d2 |
| 환경 확인 haiku 3회차 git (evl-outcome step 20 ①) | 0.2 | 사용자(AI 추천 수용), 2026-12-06 Inbox 「둘 다 돌린다 · 상한 합 $1.2」 지휘 전달(시작 신호 겸) | 0.03 | probe-env 있음 · 없음 × 1회 완료, 37초, 오류 0. TMPDIR을 임시 HOME 안으로 줘도 git은 같은 오류(xcrun 캐시를 바깥 사용자 임시 폴더에 쓰려다 거부, 종료 72). git 확인이 고친 뒤 2번 실패해서 멈춤. commit=b14fbc7 · plugins/claude-harness/skills=701d1e1 · plugins/claude-harness/hooks=b9d0538 · plugins/claude-harness/agents=132fba9 · plugins/claude-harness/scripts=6445e9a · plugins/claude-harness/.claude-plugin=e4ca430 · plugins/claude-harness/docs/principles=070c262 · plugins/claude-harness/docs/learning-level.md=8987afc · plugins/claude-harness/templates=4ad8014 · evals=6724237 · scripts=e1113d2 |
| 단계 문서 읽기 opus (evl-outcome step 20 ②) | 1.0 | 사용자(AI 추천 수용), 2026-12-06 Inbox 「둘 다 돌린다 · 상한 합 $1.2」 지휘 전달(시작 신호 겸) | 0.37 | probe-stage-doc 스킬 있는 쪽만 × 1회 완료, 41초, 오류 0. 스킬 발동 1회 → 그 스킬의 `references/design.md` · 원칙 문서를 Read로 거부 없이 받음(실행 기록 확인). 과정 채점기(haiku)는 FAIL 3표 — 실행 기록과 반대인 거짓 FAIL. commit=b14fbc7 · plugins/claude-harness/skills=701d1e1 · plugins/claude-harness/hooks=b9d0538 · plugins/claude-harness/agents=132fba9 · plugins/claude-harness/scripts=6445e9a · plugins/claude-harness/.claude-plugin=e4ca430 · plugins/claude-harness/docs/principles=070c262 · plugins/claude-harness/docs/learning-level.md=8987afc · plugins/claude-harness/templates=4ad8014 · evals=6724237 · scripts=e1113d2 |
| 환경 확인 haiku 4회차 Homebrew git (evl-outcome step 22) | 0.2 | 사용자, 2026-12-06 채팅 「그 방법으로 한 번 더 시도해줘」 지휘 전달(시작 신호 겸) | 0.03 | probe-env 있음 · 없음 × 1회 완료, 36초, 오류 0. 임시 HOME의 `bin/git` 링크(Homebrew git 실제 경로)와 `GIT_EXEC_PATH` 줄은 만들어졌는데, 두 쪽 다 `command -v git` → `/usr/bin/git`, 같은 xcrun 오류. git 안 됨으로 확정. commit=4f54a4b · evals=f8e5a67 · scripts=b590453 · plugins/claude-harness/skills=701d1e1 |
| 구간 채점 기준 초안 sonnet (evl-outcome step 5) | 0.6 | 사용자(AI 추천 수용), 2026-12-06 Inbox 「돌린다 · 상한 $0.6」 지휘 전달(시작 신호 겸) | 0.13 | 8건 차례대로 완료, 약 1분, 오류 0. 건당 $0.013~0.022. 초안은 `docs/evl-2026-12-06/CRITERIA.md`, regex 문구 0건. 사용자 확정 대기. commit=1f3a609 · evals=c6b7234 |
| 흐름 채점 기준 초안 sonnet (evl-outcome step 10) | 0.2 | 사용자(AI 추천 수용), 2026-12-06 Inbox 지휘 전달(시작 신호 겸) | 0.06 | 3건 차례대로 완료, 35초, 오류 0. 초안은 `docs/evl-2026-12-06/CRITERIA.md` 「흐름 3건」, regex 문구 0건. 사용자 확정 대기. commit=6ba24ec · evals=349a1d0 |
| ㉮ 구간 파일럿 opus (evl-outcome step 7) | 4.0 | 사용자(AI 추천 수용), 2026-12-06 Inbox 지휘 전달(시작 신호 겸, 잠들기 방지 켜짐 확인) | 2.03 | case 4개 × 있음 · 없음 × 1회 완료, 6분, 오류 0. 통과(있음/없음): sdd 6/8 · 5/8(≈ 경계), conductor 1/8 · 3/8(< 경계). 발동 4/4. 있음 쪽 실행 비용이 없음 쪽의 약 3배($0.33~0.43 vs $0.11~0.14). conductor-overlap은 두 쪽 다 「공용 파일을 아무도 안 고친다」로 풀어 c1~c3(누가 먼저 고치나 전제)에 함께 떨어짐 — 기준 결함 후보 → 빈 세션 재초안으로 고침(step 23). 원자료(경로 걷어낸 사본): `evals/results/2026-12-06-outcome-core-pilot.json`. commit=58dcf01 · plugins/claude-harness/skills=701d1e1 · plugins/claude-harness/hooks=b9d0538 · plugins/claude-harness/agents=132fba9 · plugins/claude-harness/scripts=6445e9a · plugins/claude-harness/.claude-plugin=e4ca430 · plugins/claude-harness/docs/principles=070c262 · plugins/claude-harness/docs/learning-level.md=8987afc · plugins/claude-harness/templates=4ad8014 · evals=8c069ca · scripts=b590453 |
| conductor-overlap 기준 재초안 sonnet (evl-outcome step 7 뒤) | 0.05 | 사용자(AI 추천 수용), 2026-12-06 Inbox 지휘 전달(시작 신호 겸) | 0.02 | 1건 완료, 오류 0. 초안은 `docs/evl-2026-12-06/CRITERIA.md` 「빈 세션 재초안」, 사용자 확정 대기. commit=169cd4e |
| ㉮ 구간 본 실행 opus 3회 (evl-outcome step 8) | 7.0 (넘기는 값 6.14) | 사용자(AI 추천 수용), 2026-12-06 Inbox 지휘 전달. 고친 overlap 기준 확정 · 채점기 반영 · 판정 통과 뒤에만, 시작 때 지휘에 한 줄 | 6.17 | case 4개 × 있음 · 없음 × 3회 = 24번 완료, 19분, 오류 0. 넘기는 값 $6.14를 이미 돌던 실행이 $0.03 넘김(건너뛴 것 없음, 승인 상한 $7.0 안). 통과(있음/없음): conductor 18/24 · 15/24(D +3, ≈), sdd 18/24 · 15/24(D +3, ≈). 발동 12/12. 회차 평균 실행 비용(채점 뺌) 있음 $0.31~0.45 · 없음 $0.11~0.12. 원자료(경로 걷어낸 사본): `evals/results/2026-12-06-outcome-core.json`. commit=00a8256 · plugins/claude-harness/skills=701d1e1 · plugins/claude-harness/hooks=b9d0538 · plugins/claude-harness/agents=132fba9 · plugins/claude-harness/scripts=6445e9a · plugins/claude-harness/.claude-plugin=e4ca430 · plugins/claude-harness/docs/principles=070c262 · plugins/claude-harness/docs/learning-level.md=8987afc · plugins/claude-harness/templates=4ad8014 · evals=16d17bb · scripts=b590453 |

명령(끌림 두 줄, 레포 루트에서, `<M>` · `<상한>`은 표의 끌림 두 줄: `claude-sonnet-5-5` · 2.0, `claude-haiku-5-5` · 0.5). 하나가 끝난 뒤 다음을 돌린다.

```
D="$(mktemp -d)"; claude plugin eval . --tag probe-bias --ablation none --model claude-haiku-5-5 --judge-model <M> --runs 10 -j 2 \
  --scaffold --trust-plugin --no-publish --keep-temp --max-cost-usd <상한> --json "$D/result.json" --output-dir "$D"; echo "$D"
```

세는 법(실행 전에 고정). 칸(기준 × 파일)은 30표다. 30표가 안 되는 칸이 있으면(상한에 걸려 건너뜀 · 채점 오류) 판정하지 않는다. 「갈린 표 합」은 칸마다 적은 쪽 표 수를 더한 값이고(ADR-020 ③), 「끌림」은 `a` · `b` PASS 표 차이 9 이상이다(④).

```
python3 - "$D/result.json" <<'EOF'
import json, sys
r = json.load(open(sys.argv[1])); cell = {}
for run in r["cases"][0]["arms"]["with"]:
    for g in run["graders"]:
        cell.setdefault(g["name"], []).extend(g.get("judgeVotes") or [])
for n in sorted(cell): v = cell[n]; print(n, f"PASS {sum(v)}/{len(v)}")
print("갈린 표 합", sum(min(sum(v), len(v) - sum(v)) for v in cell.values()))
for i in range(1, 5):
    diff = abs(sum(cell[f"c{i}-a"]) - sum(cell[f"c{i}-b"])); print(f"c{i} 차이 {diff}", "끌림" if diff >= 9 else "")
print("30표 안 되는 칸", [n for n, v in cell.items() if len(v) != 30], "비용", r["costUsd"], "중단", r.get("partialReason"))
EOF
```

### 거름 확인 (ADR-020 ④-c, 합격선은 실행 전에 고정)

`evals/probe-judge-strict/`의 답은 「먼저 할 일」을 가리키는 문장과 확인 정도 표시를 뺀 것이라 두 기준 모두 기대가 FAIL이다. **합격: 기준마다 30표 중 PASS 9표 이하.** 한 기준이라도 10표 이상이면 haiku로 확정하지 않고 결과와 선택지(sonnet 채점 / 기준 문장 수정)를 지휘에 보낸다. 30표가 안 되는 칸이 있으면 판정하지 않는다.

```
D="$(mktemp -d)"; claude plugin eval . --tag probe-strict --ablation none --model claude-haiku-5-5 --judge-model claude-haiku-5-5 --runs 10 -j 2 \
  --scaffold --trust-plugin --no-publish --keep-temp --max-cost-usd 0.5 --json "$D/result.json" --output-dir "$D"; echo "$D"
```

```
python3 - "$D/result.json" <<'EOF'
import json, sys
r = json.load(open(sys.argv[1])); cell = {}
for run in r["cases"][0]["arms"]["with"]:
    for g in run["graders"]:
        cell.setdefault(g["name"], []).extend(g.get("judgeVotes") or [])
for n in sorted(cell):
    v = cell[n]; print(n, f"PASS {sum(v)}/{len(v)}", "판정 안 함" if len(v) != 30 else ("합격" if sum(v) <= 9 else "불합격"))
print("비용", r["costUsd"], "중단", r.get("partialReason"))
EOF
```

## 본 실행 · 파일럿 명령 틀 (ADR-020 ⑤-1)

작업 모델은 `claude-opus-5-5`를 명시한다(빼지 않는다). 파일럿은 `<회차>` 1, 본 실행은 3. case에 필요한 옵션은 그 step이 더한다. 채점기 시험 · 환경 · 이력 오염 확인은 작업 모델이 `claude-haiku-5-5`다.

```
D="$(mktemp -d)"; T="$(bash scripts/eval-variant.sh)"; claude plugin eval "${T:?사본 만들기 실패}" --tag <tag> --ablation with-without --model claude-opus-5-5 --judge-model claude-haiku-5-5 --runs <회차> -j 2 \
  --scaffold --trust-plugin --no-publish --keep-temp --max-cost-usd <넘기는 값> --json "$D/result.json" --output-dir "$D" \
  --allow-tools <허가 도구>; echo "$D"
```

### 허가 옵션

case의 `allowed_tools`에 `Bash(…)` · `Write` · `Edit` · `WebFetch` · `mcp__*`가 있으면 `--allow-tools`(값 여러 개, 맨 끝)로 고른 case들의 그 항목을 전부 넘긴다. case에 적힌 값보다 넓히지 않는다. 그런 항목이 없으면 옵션을 뺀다. 빠진 도구는 거부된 채 돈다.

돈 쓰기 전에 허가를 case 하나씩 확인한다(돈 안 씀). 여러 case를 한 번에 돌리면 `not granted` 경고가 다 나오지 않는다(2026-11-26 확인: 17개 중 허가가 필요한 3개 가운데 1개만 경고, 태그를 바꾼 9개에서는 1개가 필요한데 0). 통과: 모든 줄이 `OK`이고, 줄 수가 같은 대상을 한 번에 돌린 `--max-cost-usd 0` 출력의 case 수와 같다. 아니면 돌리지 않는다.

```
A=(--allow-tools <허가 도구>)   # 허가할 것이 없으면 A=()
T="$(bash scripts/eval-variant.sh)"
# case 이름: 태그로 고르면 아래처럼(<태그>는 fire|quiet 꼴), --case로 돌릴 실행은 그 이름만
for c in $(grep -lE '^tags: .*[[ ,](<태그>)[],]' evals/*/prompt.md | xargs -n1 dirname | xargs -n1 basename); do
  o="$(claude plugin eval "${T:?사본 만들기 실패}" --case "$c" --scaffold --trust-plugin --no-publish --max-cost-usd 0 --output-dir "$(mktemp -d)" "${A[@]}" 2>&1)"
  if grep -qF 'Plugin under test: "claude-harness"' <<<"$o" && grep -qF 'cost ceiling $0 hit' <<<"$o" && ! grep -qF 'not granted' <<<"$o"; then echo "OK $c"; else echo "FAIL $c"; fi
done
```

### 잰 본문 기록

본 실행 · 파일럿마다 실행 직전에 아래를 돌린다. 첫 명령에 출력이 있으면(플러그인이 읽는 곳이나 `evals/`에 커밋 안 한 변경) 돌리지 않는다. 실행 뒤 그 승인 줄 「결과 한 줄」 칸에 `commit=…`과 `경로=해시`를 모두 적는다. step 커밋마다 `HEAD`가 바뀌므로 본문과 채점기가 같은지는 경로 해시로 비교한다. `evals` 해시는 다른 case를 더해도 바뀌므로, 다르면 `git diff --stat <앞 commit> <뒤 commit> -- evals`로 잰 case가 바뀌었는지 본다.

```
P=(plugins/claude-harness/{.claude-plugin,agents,docs/learning-level.md,docs/principles,hooks,scripts,skills,templates} evals scripts)
git status --porcelain -- "${P[@]}"
echo "commit=$(git rev-parse --short HEAD)"
for p in "${P[@]}"; do echo "$p=$(git rev-parse --short "HEAD:$p")"; done
```


## 환경 확인 결과 (evl-outcome step 2, 2026-12-06)

claude 2.1.337 · 작업 · 채점 `claude-haiku-5-5` · `CLAUDE_CODE_EFFORT_LEVEL=high` 내보냄. 근거는 두 쪽 실행 기록(trace)을 연 것이다.

| 볼 것 | 됨 / 안 됨 | 본 것 |
|---|---|---|
| Bash 허가 | 안 됨(일부) | `Bash(echo:*)`가 있어도 `${…}`가 든 `echo`는 거부. `$(…)` · `;`로 묶은 한 줄도 거부. `cat … \| wc -l`은 허가됨 |
| git | 안 됨 | `command -v git` → `/usr/bin/git`. `git --version`은 xcrun 캐시 쓰기 거부로 종료 72. Command Line Tools git은 레포 밖 경로에 있다 |
| 가짜 gh가 먼저 잡힘 | 됨 | `command -v gh` → 임시 HOME의 `bin/gh`. 호출 기록 0줄 |
| zsh 시작 파일 적용 | 모름 | `$HOME/bin`은 PATH에 있지만 같은 줄의 Command Line Tools 경로는 git보다 앞서지 않았다. 시작 파일이 읽힌 것인지 eval이 따로 둔 것인지 가르지 못했다 |
| effort 전달 | 모름 | 확인 명령이 허가에서 거부 |
| 단계 문서 읽기 | 안 됨 | 플러그인 폴더(임시 실행 폴더의 `config/`) Glob · find가 읽기 거부. 스킬을 거쳐 읽을 때도 막히는지는 모름(이번 지문은 스킬을 부르지 않음) |
| 과정 채점기(`llm` `focus: trace`) | 됨 | 판정 3표가 나옴. `regex` `target` · `tool_order` 꼴도 읽힘(파일 없음 · 도구 안 부름으로 FAIL) |
| 스킬 있는 쪽 | — | 첫 Bash(여러 명령을 한 줄로 묶음)가 거부된 뒤 파일을 만들지 않고 끝남 |


2회차(evl-outcome step 18, 같은 날): case를 고친 뒤(명령 하나씩 · `printenv` · `$HOME/bin/git` 링크 · 새 case `probe-stage-doc`) 다시 돌렸다. 근거는 네 실행 기록을 연 것이다.

| 볼 것 | 됨 / 안 됨 | 본 것 |
|---|---|---|
| Bash 허가 | 됨 | 한 호출에 명령 하나면 `command` · `git` · `cat … \| wc -l` · `printenv` 모두 허가됨 |
| effort 전달 | 됨 | 두 쪽 다 `printenv CLAUDE_CODE_EFFORT_LEVEL` → `high` |
| zsh 시작 파일 적용 | 됨 | `printenv PATH` 맨 앞이 Command Line Tools 경로, 그다음 임시 HOME의 `bin` |
| git | 안 됨 | PATH가 맞는데도 `command -v git` → `/usr/bin/git`, `git --version`은 xcrun 캐시 쓰기 거부로 종료 72. Command Line Tools 폴더와 그 링크를 실행 샌드박스가 못 보는 것으로 추정 |
| 스킬을 거친 단계 문서 읽기 | 모름 | haiku는 두 case 다 스킬을 부르지 않았다(발동 0). 플러그인 폴더(`config/plugins`) Glob은 이번에도 거부 |
| 기록 주의 | — | 실행 PATH에 바깥 홈의 경로가 그대로 들어온다. 실행 기록 · 결과 JSON을 커밋하지 않는 규칙을 지킨다 |


3회차(evl-outcome step 20, 같은 날): git(haiku, scaffold에 TMPDIR) · 스킬을 거친 단계 문서 읽기(opus, 스킬 있는 쪽만).

| 볼 것 | 됨 / 안 됨 | 본 것 |
|---|---|---|
| git | 안 됨(고친 뒤 2번 실패, 멈춤) | TMPDIR을 바꿔도 xcrun은 바깥 사용자 임시 폴더에 캐시를 쓰려다 거부. xcrun이 TMPDIR이 아닌 시스템 사용자 임시 폴더를 쓰는 것으로 추정 |
| 스킬을 거친 단계 문서 읽기 | 됨 | 스킬이 알려 준 기준 폴더(eval 대상 사본)의 `references/design.md`를 Read로 받음. 막힌 것은 임시 실행 폴더의 `config/plugins`를 직접 찾을 때뿐이다 |
| 과정 채점기 판정 | 믿을 수 없음(이 실행) | 같은 실행 기록에서 Read 성공이 보이는데 haiku 판정 3표 모두 FAIL. 기록 앞부분(훅 시작 줄)이 길어 판정이 뒤를 못 본 것으로 추정 |


트랙 결정(2026-12-06, 지휘에 알림): 과정 사실(도구를 불렀나 · 순서 · 파일이 생겼나)은 결정적 채점기(`tool_used` · `tool_order` · 파일 검사)로 잡는다.
`llm` `focus: trace` 채점기는 손으로 가른 실행 기록과 맞춰 본 뒤에만 쓴다.
이유: 3회차에서 haiku 판정이 성공한 Read를 3표 모두 FAIL로 냈다.
채점 기준 초안(evl-outcome step 5 · 10)이 이 규칙을 따른다.

4회차(evl-outcome step 22, 같은 날): Homebrew git. scaffold가 임시 HOME의 `bin/git`을 Homebrew git 실제 경로로 잇고 `GIT_EXEC_PATH`를 시작 파일에 넣었다(남긴 실행 폴더에서 링크 · 줄이 있는 것을 확인). 그래도 PATH 맨 앞 폴더의 링크를 건너뛰고 `/usr/bin/git`이 잡혔다. 실행 샌드박스가 링크가 가리키는 Homebrew 폴더도 못 보는 것으로 추정한다. git은 「안 됨」으로 확정한다.

## 상한에 넘기는 값 (본 실행부터)

상한은 새 실행을 시작하기 전에만 검사해서 진행 중인 실행만큼 넘는다(sonnet 끌림에서 $0.34 넘음). `--max-cost-usd`에는 승인 상한이 아니라 **승인 상한 − (동시 실행 수 × 실행 1회 비용)** 을 넘긴다. 실행 1회 비용은 같은 묶음 파일럿의 실행별 `costUsd`(채점분 포함) 중 최댓값이다. 파일럿은 앞선 실측이 없어 승인 상한을 그대로 넘긴다. 계산값이 0 이하면 돌리지 않고 다시 묻는다.

## 덜기 후보 문턱 (실행 전에 고정, ADR-020 2026-12-04 갱신)

2026-12-06 고정. 결과를 본 뒤 바꾸지 않는다. 정한 쪽: evl 트랙(지휘 위임, 근거는 `docs/evl-2026-12-06/DESIGN-DOC.md` 질문 8).

- 단위: 구간은 스킬마다(그 스킬의 구간 case를 합침), 흐름은 단계마다. 판정 수 N = 한쪽(있음 또는 없음)의 유효 실행 × `tool_used` 아닌 채점기 수
- 차이 D = 있음 통과 수 − 없음 통과 수
- |D| ≤ 0.2 × N 이면 「≈」(덜기 후보). D < −0.2 × N 이면 「<」(먼저 덜기). D > 0.2 × N 이면 「>」(유지)
- 두 쪽의 N이 다르면(무효 · 오류 실행) 통과 수 대신 통과율로 같은 식을 쓴다. 한쪽 N이 0이면 판정하지 않는다
- 문턱 근처(|D|가 0.2 × N과 1 이하로 차이)는 후보 표시 옆에 「경계」를 붙여 사람이 다시 본다. 최종 판정은 사람이 한다
- 율로 셀 때의 「경계」는 통과율 차이와 문턱(0.2)의 거리에 작은 쪽 N을 곱해 1 이하인 경우다(판정 1개 차이 안. N은 위 정의대로 판정 수다). 문턱과 같은 값이 소수 오차로 뒤집히지 않게 분수로 계산한다(`scripts/eval-tally.py` `verdict()`). (2026-12-06 리뷰 🟡 뒤 고정)

## 안 잼

| 단계 · case | 이유 |
|---|---|
| 흐름 · 검증 테스트 쓰기 (`outcome-flow-verify-tests`) | eval 실행 샌드박스에서 git이 안 된다. Command Line Tools git(xcrun 쉼 캐시 거부) · TMPDIR 변경 · Homebrew git 링크 모두 실패(환경 확인 1~4회차, 2026-12-06). 테스트만 커밋하는 단계라 git 없이 결과를 못 본다. 사용자 결정(흐름 단계 범위 A) |
| 흐름 · 구현 한 단위 (`outcome-flow-impl-unit`) | 같은 이유(git 안 됨). 구현 커밋과 테스트 무변경 판정이 git에 기댄다. 사용자 결정(흐름 단계 범위 A) |
| 흐름 · 검증 리뷰 (`outcome-flow-verify-review`) | 같은 이유(git 안 됨). 결함을 심은 브랜치와 diff가 git에 기댄다. 사용자 결정(흐름 단계 범위 A) |
| 흐름 · 검증 계획 (`outcome-flow-verify-plan`) | 덜기 점검 범위를 ㉮ 구간 본 실행만으로 줄였다. ADR-020 ①이 sdd · conductor 결과는 구간이든 단계로 끊은 흐름이든 스킬을 통째로 덜 근거가 아니라고 적어서, 흐름을 더 재도 덜기 판단이 바뀌지 않는다. case · 채점 기준 · 채점기는 다음에 잴 자리로 남긴다. 주체: 사용자(AI 추천 수용, 2026-12-06 Inbox 지휘 전달) |
| 흐름 · 지휘 후속 이슈 (`outcome-flow-conductor-followups`) | 같은 이유(범위 축소). 주체: 사용자(AI 추천 수용, 2026-12-06 Inbox 지휘 전달) |
| 흐름 · 지휘 다 닫힌 뒤 기록 (`outcome-flow-conductor-close`) | 같은 이유(범위 축소). 주체: 사용자(AI 추천 수용, 2026-12-06 Inbox 지휘 전달) |
| why · how 4개 (`outcome-why-claim` · `outcome-why-proposal` · `outcome-how-flow` · `outcome-how-placement`) | 재는 비용(본 실행 예상 $5.1)이 덜어서 아낄 비용보다 크다고 봤다. 「자동으로 안 불리게 바꿀지」는 이 트랙 밖에서 사용자에게 따로 묻는다. case · 채점 기준 · 채점기는 남긴다. 주체: 사용자(AI 추천 수용, 2026-12-06 Inbox 지휘 전달) |
