# 낡은 규칙 줄 정리 — 옛 글과 새 글

- 기준선: 하네스 글에서 지금과 다른 줄 · 겹친 줄 · 이름이 둘인 것을 없앤다. 세션이 낡은 줄을 따르지 않게 하고, 모든 세션에 실리는 규칙의 양을 줄인다(지시문 「의도」)
- 기댄 사실: 1(깔리는 프로젝트가 받는 글로 판단) · 2(같은 규칙은 한 문서에만) · 3(확인을 빼서 빠르게 하지 않는다) · 4(받는 파일의 paths가 좁으면 규칙이 안 실린다)
- 승인 전에는 규칙 글자를 고치지 않는다

# PR 1. 낡은 줄과 겹친 줄

## 1. `.claude/rules/dotfiles-testing.md`

지금 글은 옛 테스트 틀의 사본이다. 이 규칙에 걸리는 시험 파일은 `dotfiles/tests/test_*.py` 여섯 개뿐이다(`git ls-files`로 확인). 새 글 전체는 이렇다.

```markdown
---
paths: ["dotfiles/tests/**", "dotfiles/**/test_*.py"]
---

# dotfiles 테스트 규칙

새 테스트를 쓸지와 상태판에서 시험할 곳은 루트 `CLAUDE.md` 「검증」이 정한다. 이 글은 쓰기로 한 테스트를 어떻게 쓰는지만 정한다.

## 무엇을 단언하나

- 밖에서 보이는 동작을 단언한다. 바뀐 파일 · 보낸 명령 · 남은 기록 · 종료 코드가 그것이다. 구현 디테일은 단언하지 않는다
- 한 로직을 여러 층에서 두 번 검증하지 않는다. 가장 의미 있는 한 곳에서 한다
- 목 · 픽스처 자체의 동작, 그대로 넘기는 래퍼, 상수, 문자열과 경로를 잇기만 하는 함수는 시험하지 않는다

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

- 홈 폴더 · 바깥 명령 · 시각 · 난수를 고정하고, 테스트끼리 상태가 새지 않게 한다. 안 그러면 시험이 진짜 설정을 바꾸거나 결과가 돌 때마다 달라진다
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

## 2. `.claude/rules/non-obvious-patterns.md`를 나눈다

글자는 그대로 옮긴다. id도 그대로다.

| 파일 | 줄 | 글자 수 |
|---|---|---|
| 지금 `non-obvious-patterns.md`(늘 실림) | 36 | 9,772 |
| 새 `non-obvious-patterns.md`(늘 실림) | 7 | 약 2,500(머리와 새 안내 줄 포함) |
| `plugin-non-obvious-patterns.md`(코드) | 15 | 약 3,700 |
| `plugin-docs-non-obvious-patterns.md`(글) | 14 | 약 3,800 |

남는 파일의 머리에 이 줄을 더한다. 리뷰어와 디버거의 글이 `non-obvious-patterns.md`를 이름으로 읽기 때문이다. 이 줄이 없으면 옮긴 함정을 못 본다.

> 플러그인 쪽 함정은 `plugin-non-obvious-patterns.md`(코드)와 `plugin-docs-non-obvious-patterns.md`(글)에, `dotfiles/` 쪽은 `dotfiles-non-obvious-patterns.md`에 있다. 함정 목록을 읽을 때는 바뀐 파일이 그 파일들의 `paths:`에 걸리는지 보고, 걸리면 같이 읽는다.

**받는 파일의 paths**

- 코드: `plugins/claude-harness/{hooks,scripts,bin}/**` · `plugins/claude-harness/skills/**/{scripts,assets}/**` · `plugins/claude-harness/templates/eslint-rules/**` · `plugins/claude-harness/*.json` · `scripts/**` · `evals/**` · `.claude/harness.json` · `docs/hook-authoring.md`
- 글: `plugins/**/*.md` · `plugins/**/*.md.tmpl` · `plugins/claude-harness/hooks/lib/pr_merge_ok.py` · `.claude/**/*.md` · `**/CLAUDE.md` · `docs/**` · `phases/**` · `evals/**` · `dotfiles/claude/**/*.md`

| 줄(`local-` 뺌) | 함정이 나는 파일 | 가는 곳 |
|---|---|---|
| git-no-private-lines | 모든 커밋 | 남음 |
| shell-no-case-in-subst | 모든 `*.sh`(`dotfiles/sync.sh`, kit 포함) | 남음 |
| git-isolate-credentials | 훅 장면 · `dotfiles/tests/test_sync_*.py` | 남음 |
| path-symlink-pair | 플러그인 스크립트 · 상태판 `seat.py` | 남음 |
| record-after-start | 플러그인 스크립트 · 상태판 `seat.py` | 남음 |
| record-try-real-data | 기록을 가르는 코드 어디나 | 남음 |
| docs-old-path-in-plugin | 옮기는 개발 쪽 파일(`dotfiles/` · `kits/` 포함) | 남음 |
| git-commit-by-sha · git-test-files-diff | sdd 판정 스크립트 | 코드 |
| scene-call-limit · scene-two-per-exception | 훅 · `scripts/hook-scenes.py` | 코드 |
| hook-filter-by-hook-log · hook-literal-not-parsed | 훅 · `docs/hook-authoring.md` | 코드 |
| css-number-unit · css-step-svg-transform | `skills/tutorial/{scripts,assets}` | 코드 |
| path-repo-marker · path-unknown-cwd · path-git-top · path-double-extension | 훅과 스크립트 | 코드 |
| git-ask-remote | pre-push 훅 | 코드 |
| config-check-verify-readers · review-enabling-pr-skipped | 설정을 읽는 코드 · `.claude/harness.json` | 코드 |
| docs-no-tag-in-decision-table | `docs/plans/**` | 글 |
| docs-merge-conditions-same-pr | `pr_merge_ok.py` · `merge-conditions.md` | 글 |
| git-count-deleted-numstat | step의 수용 조건(`phases/**`) | 글 |
| docs-size-by-filled-copy · docs-moved-rule-paths · docs-compare-old-new · docs-example-with-ban · docs-try-on-real-target | 규칙 · 스킬 · 에이전트 글, `CLAUDE.md` | 글 |
| docs-report-frame-same-pr · docs-count-unfilled-template · review-installed-reviewer | 플러그인의 글과 틀 | 글 |
| eval-denied-not-absent · eval-temp-dir-not-loaded · eval-grep-before-run | 글을 재는 세션(`evals/**` · 플러그인 글) | 글 |

옮긴 줄을 옛 파일 이름으로 가리키는 곳도 고친다: `docs/hook-authoring.md` 5번(hook-literal-not-parsed) · `scripts/syntax-check.sh`의 주석(git-test-files-diff). `scripts/hook-scenes.py`의 주석은 남는 줄을 가리켜 그대로다.

못 잡는 것: `paths:`는 읽기 도구로 파일을 열 때 실린다. 셸로만 읽고 고치는 세션에는 안 실릴 수 있다(추정: 실어 보고 재지 않았다). 메우는 장치는 구현 뒤의 규칙 판정이다. 규칙 판정은 바뀐 파일로 규칙을 찾아서, 연 방법과 상관없이 본다. 다만 `(사람)` 줄은 규칙 판정이 안 본다.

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
| `react-components.md` `fail-catch-in-handler` | `try/catch`는 이벤트 핸들러에만 쓴다. 렌더 경로에서는 자식의 오류를 못 잡는다 | `try/catch`는 렌더 중에는 쓰지 않는다. 자식의 오류를 못 잡는다 |
| `fsd.md` `contract-generated-types` | 생성물이 바뀌어도 한 곳만 고친다 | 계약이 바뀌어도 한 곳만 고친다 |
| `testing.md` `test-edge-when-costly` | 왜 쓰는지 상황 층의 이름에 드러낸다 | 왜 쓰는지 상황 층의 이름에 드러낸다. 상황을 두지 않는 표(`it.each`)면 행의 이름에 드러낸다 |
| `fsd.md` `dep-no-sibling-slice` | entity끼리는 한 방향일 때만 `entities/{제공}/@x/{소비}.ts`로 연다 | entity끼리는 아래 조건에 맞을 때만 `entities/{제공}/@x/{소비}.ts`로 연다 |
| `fsd.md` §1의 `@x` 문단 | entity끼리 여는 자리는 `entities/{제공}/@x/{소비}.ts` 하나다. 한 방향일 때만 연다 | entity끼리 여는 자리는 `entities/{제공}/@x/{소비}.ts` 하나다. 한 방향이고, 한 도메인의 규칙이 다른 도메인 없이 성립하지 않을 때만 연다. 그 밖에는 위 레이어에서 조립한다 |
| `hooks.md` `state-cross-domain` | 두 도메인을 같이 읽는 일은 위 레이어에서 조립한다. `@x`는 한 도메인의 규칙이 다른 도메인 없이 성립하지 않을 때만 연다 | 두 도메인을 같이 읽는 일은 위 레이어에서 조립한다. FSD 레포에서 `@x`를 여는 조건은 `fsd.md` 「방향」에 있다 |

`dep-no-sibling-slice`의 조건을 줄 밖의 문단에 두는 까닭: 린트가 켜진 레포에서는 그 줄이 본문에서 빠진다. 문단은 남는다.

**겹침 넷**

| 짝 | 겹친 줄 | 판정 | 까닭 |
|---|---|---|---|
| `fsd.md` ↔ `react-components.md` | `fsd-helper-same-file` ↔ `react-folder-outside`의 「보조 컴포넌트는 같은 파일이 기본이다(…)」 | `fsd.md`의 줄을 지우고 id를 `retired`에 적는다. `react-folder-outside`의 그 괄호 뒤에 「늘 빼면 작은 파일이 쏟아진다」를 더한다 | 조건 셋이 글자까지 같다. `react-components.md`는 FSD가 아닌 레포에도 깔린다 |
| 같은 짝 | `dep-public-api` ↔ `react-folder-index` | 둘 다 둔다 | 하나는 슬라이스, 하나는 컴포넌트 폴더의 문이다 |
| 같은 짝 | `fsd-page-assembles` ↔ `calc-rules-in-model` | 둘 다 둔다 | 하나는 화면 파일이 할 일, 하나는 계산이 갈 곳이다 |
| `testing-fe.md` ↔ `testing.md` | `test-one-tool-per-place`의 「한 로직을 두 도구로 보면 고칠 때 둘 다 깨진다」 ↔ `test-one-place` | `testing-fe.md`의 이유만 바꾼다: 「자리마다 아래 표의 도구 하나로 테스트한다. 자리마다 도구가 다르면 같은 흐름의 테스트가 두 꼴로 갈린다」 | 두 번 검증하지 말라는 말은 `testing.md`가 맡는다. 어느 도구인지는 여기서만 정한다 |
| 같은 짝 | `test-reset-store` · `msw-no-global-default` ↔ `test-fix-outside` | 둘 다 둔다 | 한쪽은 원칙, 한쪽은 이 도구에서 하는 법이다 |
| `frontend.md`(장부) ↔ `react-components.md` | 「멈춤」의 HTML 줄 ↔ `react-no-raw-html` | 둘 다 둔다 | 장부의 줄은 멈추고 묻게 하고 리뷰가 🔴로 낸다. 규칙의 줄은 어떻게 쓰는지 정한다. 장부를 안 깐 레포에는 규칙만 있다 |
| `frontend.md`(장부) ↔ `secrets.md` | 「멈춤」의 공개 환경 변수 · 통계 도구 줄 ↔ `secret-public-env` · `secret-no-tracking-pii` | 둘 다 둔다 | 위와 같다 |

**장치 칸에 적은 eslint 장치가 깔린 레포에 없는 줄** — 아래 「정할 것」 1번이다. harness-studio에서 `rule_index.py list`로 봤다: `fsd.md` 8 · `react-components.md` 8 · `hooks.md` 3줄이 「꺼짐」이다.

## 정할 것 (PR 1)

| 번호 | 정할 것 | 선택지 | 추천 | 답 | 주체 |
|---|---|---|---|---|---|
| 1 | 깔 때 없는 린트 장치를 어떻게 하나 | 가. 규칙 줄에 표시한다 · 나. 린트를 같이 깐다 · 다. 그대로 둔다 | 가 | | |

1번의 자세한 것:

- 가: 규칙을 깔거나 올릴 때 `rule_lay.py lift`가 「꺼짐」인 줄의 `(장치: …)`를 `(안 켜진 장치: …)`로 바꾼다. 나중에 린트를 켜고 다시 돌리면 되돌아온다. 「모름」인 줄은 바꾸지 않는다. 고칠 곳은 `rule_index.py` · `rule_lay.py` · `rule-writing.md`의 장치 꼴이다. 못 잡는 것: 깔고 나서 린트를 끄면 다시 돌릴 때까지 표시가 낡는다
- 나: 규칙마다 막힌다. 대신 까는 레포에 린트 플러그인 여럿과 이 하네스가 만든 린트 규칙 파일이 들어가고, 옛 코드의 어김을 한꺼번에 묶어야 한다. 되돌리기 비싸다
- 다: 세션이 줄마다 린트 설정을 열어 봐야 한다. 안 열면 막히는 줄 알고 넘어간다
- 추천 까닭: 린트 상태는 스크립트가 이미 안다(확인함). 그 답을 글에 적기만 하면, 세션이 「막아 준다」고 잘못 믿는 일이 없어진다. 레포의 의존성은 안 바뀐다
