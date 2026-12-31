# 낡은 규칙 줄 정리 — 옛 글과 새 글

- 기준선: 하네스 글에서 지금과 다른 줄 · 겹친 줄 · 이름이 둘인 것을 없앤다. 세션이 낡은 줄을 따르지 않게 하고, 모든 세션에 실리는 규칙의 양을 줄인다(지시문 「의도」)
- 기댄 사실: 1(깔리는 프로젝트가 받는 글로 판단) · 2(같은 규칙은 한 문서에만) · 3(확인을 빼서 빠르게 하지 않는다) · 4(받는 파일의 paths가 좁으면 규칙이 안 실린다)
- 승인 전에는 규칙 글자를 고치지 않는다

# PR 1. 낡은 줄과 겹친 줄

## 1. `.claude/rules/dotfiles-testing.md`

지금 글은 옛 테스트 틀의 사본이다. 이 규칙에 걸리는 시험 파일은 `dotfiles/tests/test_*.py` 여섯 개뿐이다(`git ls-files`로 확인). 새 글 전체는 이렇다.

```markdown
---
paths: ["dotfiles/**/tests/**", "dotfiles/**/test_*.py"]
---

# dotfiles 테스트 규칙

새 테스트를 쓸지와 상태판에서 시험할 곳은 루트 `CLAUDE.md` 「검증」이 정한다. 이 글과 부딪히면 그쪽을 따른다. 이 글은 쓰기로 한 테스트를 어떻게 쓰는지 정한다. 목표는 고친 뒤에 전에 되던 것이 깨지지 않게 막는 것이다. 커버리지는 목표가 아니라 빈 곳을 찾는 신호다.

## 무엇을 단언하나

- 밖에서 보이는 동작을 단언한다. 바뀐 파일 · 보낸 명령 · 남은 기록 · 종료 코드가 그것이다. 구현 디테일은 단언하지 않는다
- 한 로직을 여러 층에서 두 번 검증하지 않는다. 가장 의미 있는 한 곳에서 한다
- 목 · 픽스처 자체의 동작, 그대로 넘기는 래퍼, 상수, 문자열과 경로를 잇기만 하는 함수는 시험하지 않는다. 구현을 그대로 옮겨 적은 시험도 쓰지 않는다
- 돌려받은 값을 먼저 단언한다. 안 되면 남은 상태를 보고, 목으로 호출을 보는 것은 마지막이다. 목이 늘수록 시험이 쉽게 깨진다

## 이름과 자리

- `dotfiles/tests/`에 모아 두고 파일 이름은 `test_*.py`로 짓는다. 검증 명령이 그 폴더의 그 이름만 찾아서, 다르면 돌지 않는다
- 클래스 이름은 대상이나 상황(「…할 때」), 메서드 이름은 `test_` 뒤에 결과를 쓴다. 이어 읽으면 무엇이 깨졌는지 보인다

## 놓치기 쉬운 경우

쓰기로 한 시험마다 아래를 한 번 훑고, 걸리는 것만 쓴다.

| 축 | 묻는 것 |
|---|---|
| 빈 값 · 경계 | 0 / 빈 목록 / None / 최대치 / 첫 · 마지막 |
| 비정상 입력 | 타입 위반 · 형식 위반 · 예상 밖 값 |
| 실패 경로 | 명령 실패 · 시간 초과 · 권한 없음 |
| 상태 전이 | 초기화 · 재진입 · 중복 실행 |
| 동시성 | 두 경로가 같은 것을 쓸 때 |

## 격리

- 홈 폴더 · 바깥 명령 · HTTP · 시각 · 난수를 고정하고, 테스트끼리 상태가 새지 않게 한다. 안 그러면 시험이 진짜 설정을 바꾸거나 결과가 돌 때마다 달라진다
- 값으로 단언할 수 없어 목이 둘 이상 필요하면 케이스를 억지로 짜지 않고 보고한다. 계산과 바깥일이 섞였다는 신호다. 가르는 법은 `dotfiles/docs/implementation-patterns.md` 패턴 1에 있다
```

뺀 것과 까닭:

| 옛 글 | 까닭 |
|---|---|
| §0 「필수」의 도메인 비즈니스 로직 · 흐름 통합 테스트 | 무엇을 시험할지는 루트 `CLAUDE.md`가 정한다. 상태판의 밖을 바꾸는 곳뿐이다 |
| §0 프레젠테이션 컴포넌트 · 배럴 파일 · `lib/` · `config` · 타입 | 화면 코드의 말이다. 파이썬 시험에 없다 |
| §0 `harness.json`의 `tdd` 칸 설명 | 이 레포의 step은 모두 `tdd: false`다(루트 `CLAUDE.md`) |
| §1 describe · context · it 세 층 | `unittest`에 없다. 지금 시험이 쓰는 이름 꼴로 바꿔 「이름과 자리」에 적었다 |
| §2 「해당 없음이라고 적는다」 | 적을 자리가 없다. 틀의 `testing.md`도 걸리는 것만 적게 바뀌었다 |
| §5 RED 단계 | 이 레포에는 RED 단계가 없다. INSERT · 컨테이너 · 컴파일도 없다 |

## 2. `.claude/rules/non-obvious-patterns.md`는 지금 옮기지 않는다

정한 것(사용자, AI 추천 수용, 2026-12-31): 36줄을 그대로 둔다. 머리의 안내 줄도 더하지 않는다. `paths:` 규칙이 안 실리는 구멍을 PR 셋 뒤에 따로 풀고, 옮기는 일은 그 뒤에 다시 본다. 아래는 그 일의 앞 숫자와 검토한 안이다.

처음 안은 코드 쪽 15줄도 옮기는 것이었다. 재 보니 코드 쪽은 절반이 고치기 전에 규칙을 못 본다. 그래서 이 세션은 글 쪽 14줄만 옮기기를 권했다.

**잰 것** (Claude Code 2.1.358)

이 세션에서 직접 본 것:

| 여는 법 | `paths:` 규칙 |
|---|---|
| `sed -n 1,3p <파일>` 하나만(두 번, 규칙 파일 둘) | 실림 |
| `grep … <파일> \| head` | 안 실림(같은 파일을 바로 뒤에 `sed`로 여니 실림) |

지난 기록에서 본 것(하네스 레포의 최근 9일 대화 기록 140개. `dotfiles/**` 규칙이 실리기 전에 그 폴더의 파일을 연 호출):

| 여는 법 | 실림 | 안 실림 |
|---|---|---|
| 읽기 도구 | 20 | 2 |
| 파일을 여는 셸 명령 하나 | 11 | 6 |
| 여러 명령을 이어 붙인 셸 | 22 | 205 |

「실림」에는 바로 뒤 몇 호출 안에 실린 것도 넣었다. 옆 호출이 실은 것이 섞였을 수 있다.

플러그인 쪽에는 아직 `paths:` 규칙이 없어서 직접 셀 수 없다. 최근 8일에 플러그인을 고친 세션에 위 결과를 대어 어림했다. 읽기 도구나 셸 명령 하나로 연 적이 있으면 「실림」으로 셌다. 고쳤는지는 명령의 글자로 갈랐다.

| 고친 것 | 세션 | 고치기 전에 실림 | 고친 뒤에 실림 | 안 실림 |
|---|---|---|---|---|
| 코드 | 76 | 38 | 8 | 30 |
| 글 | 73 | 54 | 10 | 9 |

못 잰 것: 서브에이전트가 연 파일 · 압축 뒤에 다시 실리는지.

**검토한 안: 글 쪽 14줄만 옮기기** (하지 않는다)

| 파일 | 줄 | 글자 수 |
|---|---|---|
| 지금 `non-obvious-patterns.md`(늘 실림) | 36 | 9,772 |
| 새 `non-obvious-patterns.md`(늘 실림) | 22 | 5,941과 안내 줄 |
| `plugin-docs-non-obvious-patterns.md`(글) | 14 | 옮긴 줄 3,831과 머리 |

남는 파일의 머리에 이 줄을 더한다.

> 글(규칙 · 스킬 · 에이전트 · 설계서 · eval)을 고치거나 리뷰하기 전에 `plugin-docs-non-obvious-patterns.md`를, `dotfiles/`를 고치거나 리뷰하기 전에 `dotfiles-non-obvious-patterns.md`를 연다. 셸 명령을 이어 붙여 파일을 열면 이 규칙들이 저절로 실리지 않는다.

이 줄이 안 실리는 세션을 메운다. 리뷰어와 디버거의 글은 `non-obvious-patterns.md`를 이름으로 읽으니 이 줄을 거쳐 옮긴 줄에 닿는다. 세션이 이 줄을 따르는지는 재지 않았다. 규칙 판정도 바뀐 파일로 규칙을 찾아 메운다. 다만 옮기는 14줄 가운데 `(사람)` 7줄은 규칙 판정이 안 본다.

받는 파일의 paths: `plugins/**/*.md` · `plugins/**/*.md.tmpl` · `plugins/claude-harness/hooks/lib/pr_merge_ok.py` · `.claude/**/*.md` · `**/CLAUDE.md` · `docs/**` · `phases/**` · `evals/**` · `dotfiles/claude/**/*.md`

| 옮기는 줄(`local-` 뺌) | 함정이 나는 파일 |
|---|---|
| docs-no-tag-in-decision-table | `docs/plans/**` |
| docs-merge-conditions-same-pr | `pr_merge_ok.py` · `merge-conditions.md` |
| git-count-deleted-numstat | step의 수용 조건(`phases/**`) |
| docs-size-by-filled-copy · docs-moved-rule-paths · docs-compare-old-new · docs-example-with-ban · docs-try-on-real-target | 규칙 · 스킬 · 에이전트 글, `CLAUDE.md` |
| docs-report-frame-same-pr · docs-count-unfilled-template · review-installed-reviewer | 플러그인의 글과 틀 |
| eval-denied-not-absent · eval-temp-dir-not-loaded · eval-grep-before-run | 글을 재는 세션(`evals/**` · 플러그인 글) |

나머지 22줄은 늘 실리는 파일에 그대로 둔다. 옮긴 줄을 옛 파일 이름으로 가리키는 곳은 없다. 구현할 때 `git grep`으로 다시 본다.

같은 구멍이 있는 곳: 이미 `paths:`로 나눈 규칙 전부다. `dotfiles-*.md`와, 깔리는 프로젝트의 스택 규칙도 이어 붙인 셸로만 열면 안 실릴 수 있다. 이번 PR에서 넓히지 않고 지휘에 알린다.

## 3. `.claude/observations.md` — 고치지 않는다

지시문의 「12-25 뒤로 새 날짜가 없다」는 지금 파일만 보면 맞다. git 기록으로는 12-30 줄이 하나 있었다. #434가 넣었고, #436이 그 막음을 없애면서 같이 지웠다.

새 줄이 거의 없는 까닭:

- 규칙 후보는 지식 저장소가 있으면 이 파일에 적지 않는다(#394부터). 이 레포는 저장소가 있다
- 되풀이를 세는 일은 돌았다. #386 · #387 · #388 · #392 · #393의 PR 글에 「되풀이된 것이 없다」고 적혀 있다
- 규칙 판정의 어김은 센 것이 없다. 이 컴퓨터의 2026-12 규칙 기록에서 이 레포의 「어김」은 0줄이다

모름: #394 뒤의 회고는 지휘에게만 가서, 그 PR들이 세는 단계를 돌았는지 이 세션은 못 본다. 지휘가 허브의 회고에서 「되풀이」나 「REFLECT 건너뜀」을 찾으면 알 수 있다.

## 4. `docs/terms.md` → `docs/glossary.md`

- 파일 이름을 바꾸고, 제목 `# 플러그인 낱말`은 `# 플러그인 용어집`으로 바꾼다. 표의 뜻은 그대로다
- 가리키는 일곱 파일의 경로를 고친다: 루트 `CLAUDE.md` · `README.md` · `write-for-agents.md` · `track-common.md` · `worktrees.md` · `conductor/references/dispatch.md` · `sdd/SKILL.md`. `write-for-agents.md` 10번 · 11번의 「낱말 장」은 「용어집」으로 바꾼다
- 확인: `git grep -n 'terms\.md' -- . ':!docs/plans'`가 0줄

## 5. `shell-pipe-exit-code`

실물로 봤다: zsh에서 `${PIPESTATUS[0]}`는 빈 값이고 `${pipestatus[1]}`는 `1`이다. bash에서는 `${PIPESTATUS[0]}`가 `1`이다. 두 파일(틀 · `dotfiles-non-obvious-patterns.md`)을 같이 고친다.

| 옛 글 | 새 글 |
|---|---|
| `set -o pipefail` 또는 `${PIPESTATUS[0]}`, 아니면 출력은 파일로 돌리고 종료 코드를 따로 본다. | `set -o pipefail`을 켜거나, bash면 `${PIPESTATUS[0]}`, zsh면 `${pipestatus[1]}`를 본다. zsh에서 `${PIPESTATUS[0]}`는 빈 값이다. 아니면 출력은 파일로 돌리고 종료 코드를 따로 본다. |

## 6. 리뷰와 판정에 넘기는 파일 목록

파일이 150개를 넘으면 목록을 파일로 쓰고 글에는 경로와 개수만 싣는다. 150개까지는 지금과 같다. 목록에서 빼는 파일은 없다.

| 고칠 곳 | 바뀌는 것 |
|---|---|
| `review_call.py` | `FILES: <경로> (N개)` 한 줄 |
| `judge_call.py` | `TARGET: <경로> (N개)` 한 줄 |
| `hooks/lib/review_trace.py` | 읽은 범위를 셀 때 그 목록 파일을 읽는다. 안 고치면 큰 PR의 「준 파일」이 0으로 적힌다 |
| `code-reviewer.md` · `design-reviewer.md`의 `FILES` 행 | 행 끝에 「값이 경로와 개수면 그 파일이 목록이다. 처음부터 끝까지 읽고 거기 적힌 파일을 모두 연다」를 더한다 |
| `rule-judge.md`의 `TARGET` 행 | 행 끝에 「값이 경로와 개수면 그 파일이 목록이다」를 더한다 |

## 7. 스택 틀의 규칙

| 줄 | 옛 글 | 새 글 |
|---|---|---|
| `react-components.md` `fail-catch-in-handler` | `try/catch`는 이벤트 핸들러에만 쓴다. 렌더 경로에서는 자식의 오류를 못 잡는다 | `try/catch`는 렌더 중에는 쓰지 않는다. 자식의 오류를 못 잡는다 (냄새 `inconsistent_failures`) |
| `fsd.md` `contract-generated-types` | 생성물이 바뀌어도 한 곳만 고친다 | 생성 파일의 자리가 바뀌어도 `shared/api`만 고친다 |
| `testing.md` `test-edge-when-costly` | 왜 쓰는지 상황 층의 이름에 드러낸다 | 왜 쓰는지 상황 층의 이름에 드러낸다. 상황을 두지 않는 표(`it.each`)면 행의 이름에 드러낸다 |
| `fsd.md` `dep-no-sibling-slice` | entity끼리는 한 방향일 때만 `entities/{제공}/@x/{소비}.ts`로 연다 | entity끼리는 아래 조건에 맞을 때만 `entities/{제공}/@x/{소비}.ts`로 연다 |
| `fsd.md` §1의 `@x` 문단 | entity끼리 여는 자리는 `entities/{제공}/@x/{소비}.ts` 하나다. 한 방향일 때만 연다 | entity끼리 여는 자리는 `entities/{제공}/@x/{소비}.ts` 하나다. 한 방향이고, 한 도메인의 규칙이 다른 도메인 없이 성립하지 않을 때만 연다. 그 밖에 두 도메인을 같이 읽는 일은 위 레이어에서 조립한다 |
| `hooks.md` `state-cross-domain` | 두 도메인을 같이 읽는 일은 위 레이어에서 조립한다. `@x`는 한 도메인의 규칙이 다른 도메인 없이 성립하지 않을 때만 연다 | 두 도메인을 같이 읽는 일은 위 레이어에서 조립한다. FSD 레포에서 `@x`를 여는 조건은 `fsd.md` 「방향」에 있다 |

`dep-no-sibling-slice`의 조건을 줄 밖의 문단에 두는 까닭: 린트가 켜진 레포에서는 그 줄이 본문에서 빠진다. 문단은 남는다.

**겹침 넷**

| 짝 | 겹친 줄 | 판정 | 까닭 |
|---|---|---|---|
| `fsd.md` ↔ `react-components.md` | `fsd-helper-same-file` ↔ `react-folder-outside`의 「보조 컴포넌트는 같은 파일이 기본이다(…)」 | `fsd.md`의 줄을 지우고 id를 `retired`에 적는다. `react-folder-outside`의 그 괄호 뒤에 「늘 빼면 작은 파일이 쏟아진다」를 더한다 | 조건 셋이 글자까지 같다. `react-components.md`는 FSD가 아닌 레포에도 깔린다 |
| 같은 짝 | `dep-public-api` ↔ `react-folder-index` | 둘 다 둔다 | 하나는 슬라이스, 하나는 컴포넌트 폴더의 문이다 |
| 같은 짝 | `fsd-page-assembles` ↔ `calc-rules-in-model` | 둘 다 둔다 | 하나는 화면 파일이 할 일, 하나는 계산이 갈 곳이다 |
| `testing-fe.md` ↔ `testing.md` | `test-one-tool-per-place`의 「한 로직을 두 도구로 보면 고칠 때 둘 다 깨진다」 ↔ `test-one-place` | `testing-fe.md`의 이유만 바꾼다: 「자리마다 아래 표의 도구 하나로 테스트한다. 한 자리에 도구를 둘 쓰면 같은 흐름의 테스트가 두 꼴로 갈린다」 | 두 번 검증하지 말라는 말은 `testing.md`가 맡는다. 어느 도구인지는 여기서만 정한다 |
| 같은 짝 | `test-reset-store` · `msw-no-global-default` ↔ `test-fix-outside` | 둘 다 둔다 | 한쪽은 원칙, 한쪽은 이 도구에서 하는 법이다 |
| `frontend.md`(장부) ↔ `react-components.md` | 「멈춤」의 HTML 줄 ↔ `react-no-raw-html` | 둘 다 둔다 | 장부의 줄은 멈추고 묻게 하고 리뷰가 🔴로 낸다. 규칙의 줄은 어떻게 쓰는지 정한다. 장부를 안 깐 레포에는 규칙만 있다 |
| `frontend.md`(장부) ↔ `secrets.md` | 「멈춤」의 공개 환경 변수 · 통계 도구 줄 ↔ `secret-public-env` · `secret-no-tracking-pii` | 둘 다 둔다 | 위와 같다 |

**안 켜진 린트 장치를 규칙 줄에 표시한다** (정한 것: 사용자, AI 추천 수용, 2026-12-31)

harness-studio에서 `rule_index.py list`로 봤다: `fsd.md` 8 · `react-components.md` 8 · `hooks.md` 3줄이 「꺼짐」이다.

`rule_lay.py lift`가 줄 끝의 표시를 바꾼다.

| 장치 상태 | 줄 끝 |
|---|---|
| 꺼짐 | `(장치: …)` → `(안 켜진 장치: …)` |
| 켜졌는데 글을 남기는 줄(사람이 보는 규칙 등) | `(안 켜진 장치: …)` → `(장치: …)` |
| 켜져서 머리로 옮기는 줄 | 지금과 같이 옮긴다. `by`에는 표시가 없다 |
| 모름 | 그대로 둔다 |

표시만 다른 줄은 같은 규칙이다. 판 견주기(`diff`)가 표시 때문에 「레포만 바뀜」을 내지 않는다.

| 자리 | 옛 글 | 새 글 |
|---|---|---|
| `rule-writing.md` 「장치를 적는 꼴」 목록 끝 | (없음) | - `(안 켜진 장치: …)`는 그 장치가 이 레포에서 꺼져 있다는 표시다. 아무것도 막지 않으니 글대로 지킨다. 손으로 붙이거나 떼지 않는다. 장치를 켜거나 끈 뒤 `python3 "$(claude-harness root)/scripts/rule_lay.py" lift .claude/rules`를 돌리면 바뀐다 |
| `harness-init` §4 「규칙 깔기」 5번 | 켜진 장치가 막는 규칙의 글을 파일 머리로 옮긴다. | 켜진 장치가 막는 규칙의 글을 파일 머리로 옮기고, 꺼진 장치는 줄 끝에 `(안 켜진 장치: …)`로 표시한다. |

못 잡는 것: 린트를 켜거나 끄고 `lift`를 다시 안 돌리면 표시가 낡는다. 머리로 옮긴 뒤 꺼진 장치는 이 표시가 다루지 않는다(지금처럼 손으로 되돌린다).

**옛 글과 새 글을 견준 결과** (새 맥락, 사용자에게 묻고 난 뒤에 돌렸다)

- 고친 것: `dotfiles-testing.md`에서 빠졌던 다섯(커버리지는 신호 · 구현을 옮긴 시험 금지 · 단언하는 차례 · HTTP · 「검증」이 앞선다)을 되살렸다. `test-one-tool-per-place`의 까닭이 바로 아래 표와 부딪혀 고쳤다. `@x`를 못 열 때 위에서 조립하는 것이 「두 도메인을 같이 읽는 일」임을 적었다
- 뜻이 바뀌는 것을 알고 두는 것:
  - `fail-catch-in-handler`: effect · 요청 함수 · `model/` 함수에서 `try/catch`를 쓰는 것이 새로 허용된다. 그 자리를 따로 정하는 규칙은 없다. `fail-boundary`는 섹션이 쿼리로 읽는 때만 정한다. 잡은 실패를 그냥 버리는 것은 냄새 `inconsistent_failures`가 봐서, 줄 끝에 그 냄새를 적었다
  - `dotfiles-testing.md`의 「해당 없음이라고 적는다」: 뺐다. 건너뛴 축이 기록에 남지 않는다
  - `hooks.md`의 `@x` 조건: `src` 밖의 `app/` 파일에서는 `fsd.md`가 안 실린다. `@x` 파일은 `src/entities/`에 만들어서, 그 파일을 열 때 실린다
  - `fsd-helper-same-file`: `.ts`만 만질 때는 안 실린다. 보조 컴포넌트는 `.tsx`다

**`contract-generated-types`의 원래 뜻** — 지시문의 「계약이 바뀌어도」 대신 위 글자를 추천한다. kit의 `shared/api/index.ts`는 생성 파일의 `components`를 그대로 다시 내보내고, `entities/article/model/types.ts`가 `components["schemas"]["ArticleResponse"]`로 쓴다. 그래서 이 줄이 한 곳으로 모으는 것은 생성 파일의 자리다. 도구를 바꿔 `components`의 꼴이 달라지면 쓰는 곳도 고친다. 타입의 이름은 그 타입을 쓰는 `model/types.ts`에서 바뀌고, 필드가 바뀌면 필드를 쓰는 곳도 고친다.

## 정한 것 (PR 1)

| 번호 | 정할 것 | 답 | 주체 |
|---|---|---|---|
| 1 | 깔 때 없는 린트 장치를 어떻게 하나 | 규칙 줄에 표시한다. 버린 안: 린트를 같이 깐다(까는 레포의 의존성이 바뀐다) · 그대로 둔다(세션이 막아 준다고 잘못 믿는다) | 사용자(AI 추천 수용, 2026-12-31) |
| 2 | 늘 실리는 함정 목록에서 얼마나 옮기나 | 지금은 안 옮긴다. 버린 안: 글 14줄만(글을 고친 73세션 중 19가 고치기 전에 못 본다) · 글 14줄과 코드 15줄(코드를 고친 76세션 중 38이 못 본다) | 사용자(AI 추천 수용, 2026-12-31) |

# PR 2. 디자인 캔버스의 원본을 발행한 캔버스로

정한 것(사용자, 2026-12-31): 원본은 발행한 캔버스다. 폴더는 두고 git만 무시한다. 일을 시작할 때 내려받는다. 방식은 harness-studio PR #12를 따른다.

받고 올리는 절차는 `design-brief.md` §4 한 곳에만 쓴다. 다른 글은 그 절을 가리킨다.

## 1. `design-brief.md` §4

| 옛 글 | 새 글 |
|---|---|
| 제목 「캔버스 — 레포당 하나, 레포에 묶는다」 | 「캔버스 — 레포당 하나, 원본은 발행한 캔버스」 |
| (탭 표에 없음) | 행을 더한다: `지난 그림` · 내린 보드. 보드 이름 앞에 `<기능> · `을 붙인다 |
| 탭은 화면이 생길 때만 만들고 보관 탭은 두지 않는다. | 탭은 화면이 생길 때만 만든다. 보드를 내릴 때는 지우지 않고 `지난 그림` 탭으로 옮긴다. 캔버스 소스는 git에 없어서, 지우면 되살릴 곳이 없다 |
| **정본은 레포**: 캔버스 소스를 `.claude/design/canvas/`(…)에 커밋하고 **거기서 발행한다**. 캔버스 URL은 브리프 `디자인 URL`에 적는다. 레포에 캔버스가 이미 있으면 새로 만들지 않고 작업 탭을 추가한다 | **원본은 발행한 캔버스다.** 주소는 브리프 `디자인 URL`에 적는다. `.claude/design/canvas/`(`canvas.json` · `*.dc.html`)는 내려받은 사본이고 git이 무시한다. 브리프에 주소가 있으면 새로 만들지 않고 작업 탭을 추가한다 |
| **발행 전에 원격 `canvas.json`을 읽어 머지한다** — … | 아래 「받기」와 「올리기」 |
| **발행 1회 = 커밋 1개.** 커밋 메시지와 브리프 `디자인 URL`에 캔버스 버전을 적는다 | 올릴 때마다 브리프 `디자인 URL`에 캔버스 버전과 무엇을 바꿨는지 한 줄을 적어 커밋한다 |

더하는 글:

```markdown
**받기** — 캔버스를 읽거나 고치는 단계(시안 그리기 · 시안 평가 · 계획 · 화면 대조)를 시작할 때 한다. 새 작업 폴더에는 사본이 없다.

1. 캔버스의 지금 버전을 본다. 사본 폴더의 `.version`과 같으면 여기서 끝낸다.
2. `.version`이 있으면 `find .claude/design/canvas -type f -newer .claude/design/canvas/.version`을 돌린다. 나온 파일은 올리지 않은 고침이다. 임시 폴더에 복사해 둔다.
3. 캔버스의 파일 목록을 보고 `project/` 아래를 모두 사본 폴더에 받는다. 목록에 없는 사본 파일은 지운다. 받은 파일 수가 목록과 같은지 센다. 다르면 빠진 것을 다시 받는다.
4. 받은 버전을 `.version`에 적는다. 이 파일을 맨 끝에 쓴다. 2에서 복사해 둔 고침이 있으면 그 뒤에 다시 얹는다. 같은 보드가 양쪽에서 바뀌었으면 덮지 않고 묻는다.

캔버스를 못 열면(권한 없음 · 주소 없음 · 오류) 멈추고 알린다. 옛 사본으로 이어 갈지는 사용자가 정한다.

**올리기** — 고친 바로 뒤에 한다. 캔버스의 지금 버전이 `.version`과 같을 때만 그 버전을 바탕으로 올린다. 다르면 「받기」부터 다시 한다. 사람이 캔버스에서 옮긴 보드와 메모를 덮지 않으려는 것이다. 올린 뒤 새 버전을 `.version`에 적는다.

캔버스 폴더를 git으로 관리하던 커밋이나 브랜치로 옮기기 전에 고친 것을 올린다. 오갈 때 git이 그 폴더의 파일을 묻지 않고 덮고 지운다. 돌아오면 다시 받는다.
```

## 2. 다른 글

| 자리 | 옛 글 | 새 글 |
|---|---|---|
| `design-brief.md` 첫 문단 | **레포에 묶인 캔버스**에 시안을 그린다 | **레포마다 하나인 캔버스**에 시안을 그린다 |
| 같은 글 §1 | 이미 있으면 `.claude/design/canvas/canvas.json`(레포 캔버스 — …) | 브리프에 캔버스 주소가 있으면 §4 「받기」를 한 뒤 `.claude/design/canvas/canvas.json`(…) |
| 같은 글 §5 「그린 뒤」 | `.claude/design/canvas/` 커밋 + 브리프 `디자인 URL`에 캔버스 버전 | `.version`과 브리프 `디자인 URL`에 캔버스 버전 |
| 같은 글 §6 | 그 파일 §3-b가 레포 캔버스를 읽는다 | 그 파일 §3-b가 캔버스를 읽는다 |
| `design-critique.md` §0 | 레포 캔버스 소스 `.claude/design/canvas/` | 캔버스 사본 `.claude/design/canvas/`(먼저 `design-brief.md` §4 「받기」) |
| 같은 절 「입력이 낡았는지」 | 보드의 마지막 커밋 날짜와 … 비교한다. 보드가 더 오래됐으면 평가 전에 알리고 원격 `canvas.json`과 머지·커밋한다(…). 머지할 수 없으면 | 브리프 `디자인 URL`의 마지막 버전 줄을 적은 커밋의 날짜와 … 비교한다. 보드가 더 오래됐으면 평가 전에 알리고 보드를 `DESIGN.md`에 맞춰 고쳐 올린다. 고칠 수 없으면 |
| 같은 글 §3 `verdict: 승인` | §3-b가 레포 캔버스를 읽는다 | §3-b가 캔버스를 읽는다 |
| `design-reconcile.md` §0 | 레포 캔버스 `.claude/design/canvas/`의 | 캔버스 사본 `.claude/design/canvas/`(먼저 `design-brief.md` §4 「받기」)의 |
| 같은 글 §1 「판정」 | 시안은 **레포의 캔버스 파일**을 읽는다(…). 레포 사본이 원격보다 뒤처졌을 수 있으면 원격 `canvas.json`을 먼저 머지·커밋한다(…) | 시안은 **캔버스 사본**을 읽는다(서브에이전트도 읽을 수 있다) |
| 같은 글 §3의 3 | 작업 탭을 지운다 — 이전 모습은 git 이력에 남는다 | 작업 탭의 보드를 `지난 그림` 탭으로 옮기고 작업 탭을 지운다 |
| 같은 글 §3의 4 | 원격 머지 → 발행 → `.claude/design/canvas/` 커밋(캔버스 버전) | 올리기 → 브리프 `디자인 URL`에 캔버스 버전 |
| `plan.md` §3-b 「읽기」 | 읽기는 **레포 캔버스** `.claude/design/canvas/` … 레포 파일이라 서브에이전트도 읽는다 | `design-brief.md` §4 「받기」를 한 뒤 **캔버스 사본** `.claude/design/canvas/`를 읽는다 … 내려받은 파일이라 서브에이전트도 읽는다 |
| 같은 절 첫 문단 | 외부 시안만 있으면 그 글 §4대로 레포에 들인 뒤 평가한다 | 외부 시안만 있으면 그 글 §4대로 캔버스에 옮긴 뒤 평가한다 |
| 같은 절 외부 시안 | 레포에 캔버스가 없고 … §4대로 레포에 들인다 | 브리프에 캔버스 주소가 없고 … §4대로 캔버스에 옮긴다 |
| 같은 절 step 파일 | 「읽어야 할 파일」에 `캔버스 보드 파일 경로 + 탭 + 뷰포트` | 뒤에 더한다: 구현이 새 작업 폴더에서 돌면 첫 줄에 「캔버스 받기: `design-brief.md` §4」를 적는다. 사본은 새 폴더에 따라오지 않는다 |
| `design-reference.md` 2 | `git check-ignore -q <캔버스 폴더>/Ref-<이름>.dc.html` … `.gitignore`에 `<캔버스 폴더>/Ref-*.dc.html`을 더하고 … `Ref-` 보드가 없으면 … | 같은 명령을 돌린다. 종료 1이고 `git ls-files <캔버스 폴더>`가 비었으면 `.gitignore`에 `<캔버스 폴더>/`를 더하고 알린 뒤 다시 돌린다. git이 이미 그 폴더를 관리하면 만들지 않고, 빼는 법(`harness-init` 업그레이드 표)을 알린다 |
| `design-reference.md` 3 | `canvas.json`의 목록 줄은 커밋한다. | (지움) |
| `sdd/SKILL.md` 다섯 곳 | 레포 캔버스 | 캔버스 |
| `templates/.gitignore.append` | 캔버스 소스 … ignore 하지 않는다 — 레포와 같이 버전관리하는 자산이다. 남의 화면을 옮긴 `Ref-` 보드만 뺀다. / `.claude/design/canvas/Ref-*.dc.html` | 캔버스의 원본은 발행한 캔버스다. 이 폴더는 내려받은 사본이라 커밋하지 않는다. / `.claude/design/canvas/` |
| `dotfiles/.gitignore` | 같은 옛 주석(무시 줄은 없음) | 위와 같은 주석과 줄 |

`sdd/SKILL.md`는 지시문 목록에 없던 파일이다. 「레포 캔버스」라는 말만 고친다. 안 고치면 스킬의 첫 글이 옛 원본을 가리킨다.

## 3. `harness-init` 업그레이드 표에 더하는 행

| 대상 | 어떻게 |
|---|---|
| 커밋한 캔버스(`git ls-files .claude/design/canvas`에 나옴) | 원본이 발행한 캔버스로 바뀌었다고 알리고 아래 「커밋한 캔버스 빼기」를 한다. 거절하면 그대로 두고 끝 보고에 「캔버스: 레포에 있음」을 적는다 |

```markdown
**커밋한 캔버스 빼기**

1. 브리프 `디자인 URL`에 캔버스 주소가 없거나 열리지 않으면 빼지 않는다. 레포의 파일이 하나뿐인 원본이다. 알리고 끝낸다.
2. 캔버스의 파일을 레포 밖 임시 폴더에 모두 받아 `.claude/design/canvas/`와 견준다. 레포에만 있는 파일과 내용이 다른 파일을 보인다. 파일마다 캔버스에 올릴지, git 기록에만 둘지 묻는다. `Ref-`로 시작하는 파일은 올리지 않는다.
3. 🙋 승인 뒤 `git rm -r -q --cached .claude/design/canvas`를 돌린다. 파일은 폴더에 남는다. `.gitignore`의 옛 주석과 `Ref-` 줄을 새 두 줄로 바꾸고, `.version`에 지금 버전을 적는다.
4. 브리프 `디자인 URL`에 두 줄을 적는다: 원본은 발행한 캔버스라는 것 · 빼기 전 마지막 커밋(`git show <sha>:.claude/design/canvas/<파일>`로 꺼낸다).
5. 다른 작업 폴더가 이 커밋을 받으면 그 폴더의 캔버스 파일이 사라진다고 알린다. 거기 올리지 않은 고침이 있으면 먼저 올린다.
```

위험: 캔버스를 지우거나 잘못 덮으면 그 뒤의 그림은 레포에서 되살릴 수 없다(중간). 올릴 때 바탕 버전을 견주는 것과 `지난 그림` 탭이 줄인다. 캔버스를 통째로 지우는 일은 못 막는다.

# PR 3. E2E도 describe · context · it으로

정한 것(사용자, AI 추천 수용, 2026-12-31): fixture 파일이 세 이름을 내보내고, 스펙은 거기서만 가져온다. 버린 안은 Feature · Scenario 그대로 두기다. 감수한 것은 이미 쓴 E2E를 옮기는 일이다.

## 1. 돌려 본 결과 (Playwright 1.65.1 · Node 24.22.3)

| 본 것 | 결과 |
|---|---|
| `test.extend`로 만든 `it`이 fixture를 받는다 | 된다 |
| `describe` · `context` 층이 목록(`--list`) · 줄 보고서 · JSON 보고서에 나온다 | 된다 |
| `it.skip` · `it.beforeEach` · `context.serial` | 된다 |
| 파일의 줄 번호로 `it` 하나나 `context` 하나만 돌린다 | 된다. 편집기의 실행 단추가 이 방식을 쓰는지는 모른다 |
| 타입 검사(`--strict`) | 오류 0 |
| HTML 보고서 | 파일이 만들어진다. 화면은 안 봤다 |
| 편집기의 테스트 목록 | 안 봤다. 사람이 볼 것으로 넘긴다 |

## 2. 고칠 글

| 자리 | 옛 글 | 새 글 |
|---|---|---|
| `e2e.md` `e2e-import-fixtures` | 스펙은 `test` · `expect`를 `e2e/fixtures`에서 import 한다. | 스펙은 `describe` · `context` · `it` · `expect`를 `e2e/fixtures`에서 import 한다. |
| `e2e.md` `e2e-titles` | 제목은 `describe("Feature: …")` > `describe("Scenario: …")` > `test("…된다")`로 쓴다 | 제목은 `testing.md` 「BDD 3계층」대로 쓴다. `describe`에는 화면이나 흐름을 쓴다. `Feature:` · `Scenario:`는 붙이지 않는다. 층이 이미 뜻을 드러낸다 |
| `e2e.md` 「구조」의 폴더 줄 | `e2e/fixtures/index.ts`(`test.extend`로 POM 주입) | `e2e/fixtures/index.ts`(`it = test.extend(…)`로 POM 주입. `describe`와 `context`는 둘 다 `it.describe`다. `test`는 내보내지 않는다) |
| `testing.md` `test-name-layers` | 단위 테스트든 통합 테스트든 같다. E2E(…)에는 이 줄과 … 걸지 않는다. E2E의 제목은 `e2e.md`가 있으면 그 규칙을 따른다. | 단위 · 통합 · E2E가 모두 같다. |
| `testing.md` 별명 문단 | (E2E 말 없음) | 문단 끝에 더한다: E2E는 `e2e/fixtures/index.ts`가 세 이름을 내보낸다 |
| `testing.md` `test-it-only` | E2E는 Playwright의 `test`를 쓴다 | (지움) |
| `harness-init` 2-b | E2E 폴더 이름이 `e2e`가 아니면 세 규칙에 모두 `["error", { "e2eFolders": ["<폴더>"] }]`로 적는다 | Playwright가 있으면 fixture 파일에 세 이름을 더한다. 옛 스펙은 아래 「옛 위반 묶기」로 같이 묶는다 |
| `harness-init` 업그레이드 표 「테스트 세 층」 | (E2E 말 없음) | 더한다: 린트 설정의 `e2eFolders`를 지운다. 새 판은 그 칸을 받지 않아 린트가 시작하지 못한다. 옛 E2E 스펙의 위반은 묶고, 고치는 일은 따로 정한다 |
| `kits/README.md` · 세 kit의 README | `test` · `expect`를 쓴다 | `describe` · `context` · `it` · `expect`를 쓴다 |

## 3. 고칠 코드

| 자리 | 바뀌는 것 |
|---|---|
| `test-layers` 네 벌(틀 1 · kit 3) | E2E를 빼는 코드와 `e2eFolders` 칸을 지운다. `test.describe(…)` · `it.describe(…)`도 선언으로 읽는다. 지금은 못 읽어서, 옛 꼴로 쓴 스펙의 층을 놓친다 |
| `kits/react-vite/eslint-rules/test-layers.test.js` | 「E2E 예외」 묶음을 「E2E도 본다」로 바꾼다 |
| 세 kit의 `e2e/fixtures/index.ts` | 세 이름을 내보내고 `test`는 내보내지 않는다 |
| 세 kit의 스펙 세 개 | Feature · Scenario를 세 층으로 옮긴다 |
| 세 kit의 `eslint.config` | 주석 「local 규칙 셋은 E2E 를 스스로 뺀다」와 스펙의 import 안내 글을 고친다 |

못 잡는 것: `Feature:` · `Scenario:` 접두는 린트가 안 본다. 리뷰가 본다.
