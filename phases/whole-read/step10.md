# Step 10: bash-var-and-multi-file

## 읽어야 할 파일

- CLAUDE.md
- docs/hook-authoring.md (통째로)
- phases/whole-read/step3.md (이 step이 고치는 판정의 글)
- .claude/rules/non-obvious-patterns.md 의 「명령이 하는 일로 막는 훅은」 · 「막거나 세는 규칙에 예외를 더하면」 줄

## 의도

- 수정 step이다(step 4의 1회차 측정에서 나옴). 지휘가 실제 셸 명령으로 재니 막힌 것 40개 가운데 잘못 막음이 3이었다(기준은 2 이하이고 같은 꼴 두 번 없음). 꼴은 둘이다. 첫째를 고치는 길이 가장 큰 새는 꼴(막은 수의 19%)도 같이 막는다
- 이 판정 함수의 첫 번째 고침이다. 같은 함수에서 세 번째 고침이 나오면 멈추고 지휘에 보고한다
- `tdd: false` — 이 레포는 테스트를 두지 않는다(하네스 레포 ADR-072)

## 작업

고칠 파일: `plugins/claude-harness/hooks/lib/whole_read.py`(셸 입구의 판정) · 머리 주석이 달라지면 `plugins/claude-harness/hooks/whole-read.sh`

1. 변수 경로를 같은 명령의 대입으로 푼다
- 지금: 인자가 변수로 시작하면 명령 전체에 플러그인 폴더를 뜻하는 글자가 있는지와 변수 바로 뒤 폴더로만 본다. 그래서 같은 명령에 `plugins/cache` 글자가 다른 일로 있고 변수는 다른 레포의 `docs/`를 가리키는 것을 잘못 막는다. 거꾸로 변수가 스킬 폴더 안까지 가리키면(`R=<캐시>/<버전>/skills/x/references; cat $R/a.md`) 변수 뒤가 `skills`가 아니라 지나간다
- 바꿀 것: 읽는 명령의 인자가 `$이름` · `${이름}`으로 시작하면(따옴표 안 포함), 같은 명령에서 그 조각보다 앞에 있는 `이름=값` 대입을 찾는다. 같은 이름의 대입이 여럿이면 읽기 바로 앞의 것을 쓴다
  - 값이 글자 그대로이면(다른 변수 · 명령 치환 · 백틱이 없다. 따옴표는 벗긴다. 앞의 `~`는 홈 폴더로 편다) 그 값을 넣은 경로로 step 1의 「통째로 읽을 글」 판정을 한다. 상대 경로면 그 조각의 지금 폴더 규칙(cd 뒤면 모름)을 그대로 따른다. 풀린 경로가 걸리면 막고, 안 걸리면 지나간다. 이때는 명령 전체의 플러그인 글자를 보지 않는다
  - 값이 `$(claude-harness root)`로 시작하고 그 뒤가 글자 그대로이면, 지금의 변수 경로 판정과 같은 꼴로 본다: 뒤에 이어 붙인 전체가 스킬 · 에이전트 · 문서 글 꼴(`…/skills/…/*.md` 등)이면 막는다
  - 대입이 없거나, 값에 다른 변수 · 그 밖의 명령 치환이 있으면 지금처럼 글자로만 본다(지금 판정 그대로)
  - 대입은 조각의 첫 낱말이 `이름=값`인 것(뒤에 명령이 없는 대입 조각, `export 이름=값` 포함)만 센다. 명령 앞에 붙은 환경 변수 대입(`FOO=1 cat …`)도 그 뒤 조각에서 쓰이면 같은 것으로 봐도 되고 안 봐도 된다. 정한 쪽을 끝 메시지에 적는다
- 명령을 실행하지 않는다. 적힌 글자를 옮겨 넣을 뿐이다(R-7). 막을 때의 알림 둘째 줄은 경로가 풀렸으면 풀린 경로를 넣은 「읽기 도구로 <경로> 를 limit 없이 통째로 읽는다」 꼴이다

2. grep 종류는 파일 하나를 볼 때만 막는다
- `grep` · `egrep` · `fgrep` · `rg` 조각에서 찾을 낱말을 뺀 경로 인자가 둘 이상이거나, 별표가 든 인자 · 폴더 인자가 하나라도 섞이면 지나간다. 자리를 찾는 일이고, 검색 도구 입구도 파일 하나일 때만 막는다
- 경로 인자가 하나이고 그것이 통째로 읽을 글이면 `-r`이 있어도 막는다
- 이 예외는 grep 종류에만 건다. `cat a.md b.md` · `cat a.md *.md`는 지금처럼 막는다

- 기록의 상세 꼴은 그대로다. 변수가 풀렸으면 바이트 수를 적는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- step 1 · 2 · 3의 장면을 다시 돌려 종료 코드가 그대로다. 달라지는 장면이 있으면 어느 것인지와 까닭을 끝 메시지에 적는다(아래 둘은 달라져도 된다: grep 종류에 별표 · 여러 파일이 섞인 장면)
- 새 장면(임시 레포 `R`, 참조 글 `.claude/references/a.md`, 설치된 꼴의 스킬 글 `I=<임시 홈>/.claude/plugins/cache/mk/claude-harness/0.0.1/skills/sdd/references/plan.md`, 임시의 다른 레포 `O`에 `docs/x/PRD.md`). 돌린 명령 · 종료 코드를 끝 메시지에 싣는다
  - 대입으로 풀려 막음(2): `D=<I가 든 폴더>; cat $D/plan.md` · `D="<I가 든 폴더>"; sed -n '1,5p' "${D}/plan.md"` · `export D=<R의 절대 경로>/.claude/references && head -3 $D/a.md`
  - 대입으로 풀려 지나감(0): `python3 <임시 홈>/.claude/plugins/cache/mk/claude-harness/0.0.1/hooks/lib/x.py; O=<O의 절대 경로>; grep -n 낱말 $O/docs/x/PRD.md` · `O=<O의 절대 경로>; cat $O/skills/a/SKILL.md`(같은 명령 앞에 `echo plugins/cache`를 둔 것도)
  - 같은 이름 대입 둘: `D=/tmp; D=<I가 든 폴더>; cat $D/plan.md` → 2 · `D=<I가 든 폴더>; D=/tmp; cat $D/plan.md` → 0
  - 읽기보다 뒤의 대입은 안 씀: `cat $D/plan.md; D=<I가 든 폴더>` → 지금 판정 그대로(0)
  - 값에 다른 변수: `D=$HOME/x; cat $D/skills/a/b.md` → 지금 판정 그대로(플러그인 글자가 없어 0). `D="$(claude-harness root)"; cat $D/skills/sdd/references/plan.md` → 2 · `D="$(claude-harness root)/skills/sdd/references"; cat $D/plan.md` → 2
  - 대입 없음: `cat "$(claude-harness root)/skills/sdd/references/plan.md"` → 2(그대로) · `cat "$X/skills/sdd/references/plan.md"` → 0(그대로)
  - grep 여러 파일: `grep -n 낱말 .claude/references/a.md x.txt` → 0 · `grep -n 낱말 .claude/references/a.md .claude/references/*.md` → 0 · `grep -rn 낱말 .claude/references/a.md .claude/references` → 0 · `rg -n 낱말 .claude/references/a.md x.txt` → 0
  - grep 예외 옆: `grep -rn 낱말 .claude/references/a.md` → 2 · `grep -n -e 낱말 .claude/references/a.md` → 2 · `grep -n 낱말 x.txt y.txt; grep -n 낱말 .claude/references/a.md` → 2 · `cat .claude/references/a.md x.txt` → 2
- 걸린 시간을 step 3과 같은 법으로 다시 재어 싣는다(상관없는 명령 · 막히는 명령)

## 검증 절차

1. 검증 세션이 위 장면을 자기 임시 레포에서 다시 돌린다.
2. 통과하면 검증 세션이 머리 커밋을 지휘에 알리고, 지휘가 새 표본 40개로 다시 잰다.
3. 결과는 검증 세션이 `phases/whole-read/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 새 테스트 파일 금지.
- 훅은 명령을 실행하지 않는다. 대입의 값을 셸로 풀지 않는다(`~` 펴기와 따옴표 벗기기만).
- `~/.claude` 아래를 읽지 않는다. 훅을 돌려 볼 때는 `CLAUDE_HARNESS_HOOK_LOG=<임시 파일>`을 준다.
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 실제 경로를 코드 · 주석 · 커밋에 쓰지 않는다.
