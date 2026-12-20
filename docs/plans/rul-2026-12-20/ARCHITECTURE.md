# ARCHITECTURE: 규칙 체계

> 원문은 같은 폴더 `DESIGN-DOC.md`다. 줄 끝의 괄호는 설계서의 절이다. 경로 앞의 `plugins/claude-harness/`는 줄여 쓴다.

## 개요

규칙 파일이 정본이다. 스크립트 하나가 규칙 파일을 읽어 찾기 · 검사 · 장치 확인을 맡고, 스킬 · 에이전트 · 훅은 그 스크립트의 답을 쓴다. (← 3)

## 계층 배치

```mermaid
flowchart TD
  T[규칙 템플릿<br/>templates/**/rules] --> I[harness-init<br/>깔기 · 업그레이드]
  I --> P[깐 프로젝트의<br/>.claude/rules]
  P --> X[rule_index.py<br/>list · for · check]
  X --> S[sdd-plan · harness-doctor]
  X --> J[rule-judge]
  J --> H[기록 훅]
  H --> L[(달마다 기록 파일)]
```

| 층 | 책임 |
|---|---|
| 규칙 템플릿 | 글 · id · 장치 이름의 원본 (← 3) |
| `harness-init` | 무엇을 깔지 가르고 사용자 승인을 받는다. 반대 예가 0건일 때만 「한 가지로 되풀이된다」고 하고, 원리를 못 찾으면 규칙이 아니라 질문으로 낸다 (← 4) |
| `rule_index.py` | 규칙을 읽고 답한다. 아무 파일도 쓰지 않는다 (← 3, 쓰지 않는다는 검증 세션) |
| `rule-judge` | 받은 규칙만 판정한다. 파일을 못 고치고 명령을 못 돌린다 (← 7) |
| 기록 훅 | 판정 · 실림 · 거절을 한 줄씩 쌓는다 (← 7) |

## 데이터 흐름

요청 하나 따라가기: 「로그인에 로그를 더해 줘」

1. `sdd-plan`이 `rule_index.py for src/auth/login.ts`를 부른다. 걸리는 id와 파일이 step에 적힌다 (← 3)
2. 이끄는 세션이 AI가 볼 id를 `RULES:` 줄에 담아 `rule-judge`를 부른다 (← 7)
3. `rule-judge`가 판정 줄을 낸다 (← 7)
4. `SubagentStop` 훅이 줄을 읽어 커밋 · 모델 · 출처를 붙여 쌓는다 (← 7)
5. 어김이 있으면 이끄는 세션이 고치거나 이유를 PR에 쓴다 (← 7)

## 경계 · 의존 방향

- 개발 쪽이 플러그인을 읽는다. 플러그인은 개발 쪽 파일을 부르지 않는다 (← 검증 세션, 루트 `CLAUDE.md` 「구조」)
- 스킬 글은 규칙의 내용을 옮겨 적지 않고 파일이나 id를 가리킨다 (← 5)
- 세는 일은 harness-studio가 한다. 이 레포는 `list`의 JSON과 기록의 꼴까지다 (← 3 · 7)

## 불변 규칙

- R-1 규칙이 조용히 빠지지 않는다. 장치를 모르면 글이 본문에 있다 (← 3)
- R-2 한 번 붙인 id는 바꾸거나 다시 쓰지 않는다 (← 3)
- R-3 `rule-judge`와 기록 훅은 작업을 막지 않는다 (← 7)
- R-4 판정의 까닭 글을 기록하지 않는다 (← 7)
- R-5 규칙 파일은 사용자가 그 세션에 직접 쓴 말로만 고친다. 혼자 도는 작업의 마무리에서 승인한 것도 든다. 장부는 예외이고 결정이 바뀐 PR에서 고친다 (← 6)
- R-6 승인 전에는 깐 프로젝트에 파일을 쓰지 않는다 (← 4)
- R-7 `list`의 JSON과 기록의 칸은 더할 수 있지만 빼거나 뜻을 바꾸지 않는다 (← 3 · 7)
- R-8 승격 문턱은 `promotion.md`에만 적는다 (← 9)

## 코드 지도

PR마다 `phases/` 묶음 하나다 (← 검증 세션). 순서는 아래 「배포와 롤백」을 따른다. PR 3과 4는 나란히 할 수 있고, 6은 4 뒤다 (← 9)

| PR | 파일 | 이번에 하는 일 |
|---|---|---|
| 1 | `hooks/lib/pr_merge_ok.py` | 규칙 파일로 보는 범위를 넓힌다 (← 9) |
| 1 | `skills/conductor/references/decisions.md` · `skills/conductor/SKILL.md` · `skills/pr-write/SKILL.md` · `templates/.claude/references/track-brief.md` · `hooks/block-dangerous-bash.sh`의 주석 | 머지 조건을 따로 적은 글이 넓힌 범위와 맞는지 보고, 틀린 줄만 고친다 (← 검증 세션) |
| 1 | `skills/sdd/references/reflect.md` · `skills/commit/SKILL.md` · `skills/harness-init/SKILL.md` | 규칙 후보 · 커밋까지만 · 까는 목록과 `paths: []` 설명 (← 9 · 부록 C) |
| 1 | `templates/.claude/rules/`의 `every-change.md` · `rule-writing.md`(새로) · `typescript.md` · `non-obvious-patterns.md`, `templates/stacks/fe/rules/react-components.md` | 새 규칙과 주석 줄 (← 9) |
| 2 | `scripts/rule_index.py`(새로) · 규칙 파일 26개 · `secrets.md`(새로) · `skills/harness-doctor/SKILL.md` | id · 인덱스 · 장치 확인. 설계서 2절의 부딪침과 겹침도 여기서 푼다. 크기 기준은 `templates/stacks/README.md`와 `harness-doctor`를 4KB로 맞춘다 (← 2 · 9) |
| 3 | `testing.md` · `testing-fe.md` · `skills/sdd-plan/SKILL.md` · `agents/test-writer.md` · `skills/sdd/references/implement.md` | 테스트 규칙. 스토리 범위를 좁히고, 실패하는 테스트를 먼저 쓰는 절차를 구현 글로 옮긴다 (← 6 · 9) |
| 4 | `kits/nextjs/`의 린트 설정과 규칙 | 빠진 일곱과 순환 import 금지의 설정 (← 9) |
| 5 | `agents/rule-judge.md`(새로) · 훅 넷 · `skills/sdd/` | 판정과 기록 (← 9) |
| 6 | `skills/harness-init/SKILL.md` · `skills/ledger-audit/SKILL.md` | 기존 갈래 · 켜진 장치의 글을 머리로 옮기기 · 업그레이드를 id 단위로 · 거절 기록 (← 4 · 9) |
| 7 | 설계서 「글을 고칠 곳」의 PR 7 줄 · 부록 B의 받은 줄 | 후보와 옛 코드. 이 레포의 함정 규칙에 넣는 줄은 사용자의 허락을 따로 받은 뒤에 (← 9) |

## 상세 설계

### 규칙 파일의 꼴

```yaml
---
paths: ["**/*.kt"]
code: ["messages\\.create"]
checked: 2026-12-20
retired: [old-rule-id]
enforced:
  - id: hook-call-order
    by: "eslint local/hooks-order"
    text: "훅은 정한 순서로 부른다"
---
```

- 본문의 규칙 줄: `- **[id]** 지킬 것. 이유 (장치: <이름>)`. 권하는 규칙은 id 뒤에 `(권함)`, 사람만 볼 수 있는 규칙은 `(사람)` (← 3)
- `paths:`만 Claude Code가 읽는다. 나머지는 스크립트가 읽는다 (← 3)
- `every-change.md`와 `non-obvious-patterns.md`만 `paths:`가 없다 (← 3)

### `rule_index.py`

| 명령 | 답 |
|---|---|
| `list` | 규칙마다 id · 강도 · 거는 것 · 판정하는 쪽 · 장치와 상태 · `파일:줄` (← 3) |
| `for <파일…>` | 걸리는 규칙. 장치를 다시 보고, 꺼졌거나 모르면 머리의 글도 낸다 (← 3) |
| `check` | id 겹침 · 지운 id 다시 쓰기 · 머리 문법 · 빈 `paths:` · 가리킨 파일 · 낡음 · 크기 · 장치와 글이 맞나(양쪽 다). 빈 `paths:`는 깐 프로젝트에서 오류다. 하네스 레포의 템플릿은 `code:`가 있으면 넘긴다 (← 3) |

`list`에는 훅의 거절 조건도 「기계(훅)」 줄로 나온다. (← 3)

켜짐의 조건은 장치마다 다르다. 모든 장치는 그 명령이 `verify`에 있어야 한다. (← 3)

| 장치 | 켜짐 |
|---|---|
| 린트 | 그 파일에 적용되는 설정을 린트 도구에 물어 오류로 켜져 있다. 이름 하나를 여러 금지가 쓰면(`no-restricted-syntax` 등) 찾을 글자까지 맞는다. 다른 설정이 있어야 움직이는 린트는 그 설정까지 있다 (← 3) |
| 구조 테스트 | 그 이름의 검사가 실제 코드에 돌고, 꺼 두는 표시가 없다 (← 3) |
| 설정 값 · 컴파일러 | 설정 파일에 그 값이 있다 / 그 언어를 쓴다 (← 3) |

- `paths:`에 맞는 파일을 다 본다. 테스트 · 스토리 · 생성물은 그것만 맞을 때 본다. 하나라도 안 막히면 글을 남긴다 (← 3)
- 장치를 적는 꼴: `(장치: eslint `<규칙>` "<찾을 글자>" @ `<볼 파일 glob>`)`. 찾을 글자와 볼 파일은 선택이다. 종류는 `eslint` · `archunit` · `test` · `config` · `compiler` 다섯이다 (← 검증 세션)
- 장치가 규칙의 일부만 잡으면 규칙을 둘로 나누고, 잡는 쪽만 뺀다 (← 3)
- 설정을 못 읽음 · 의존성이 안 깔림 · 모르는 도구 · 맞는 파일이 없음은 「모름」이다. 글을 넣고 까닭을 한 줄로 보인다 (← 3)

### `rule-judge`를 부르는 법

- 흐름을 이끄는 세션이 부른다. 나눔 모드면 검증 세션이다. AI가 볼 규칙이 0개면 부르지 않는다 (← 7)
- 모델은 Sonnet으로 시작한다. 고친 뒤 다시 부르지 않는다 (← 7)
- 부르는 글에 `RULES: <id 목록>` 한 줄을 넣는다. 훅이 판정 줄과 견줘 빠진 id를 「답 없음」으로 센다 (← 7)

### 판정 줄

```text
RULE-JUDGE 구현 규칙=12
어김 | secret-no-log | src/auth/login.ts:42 | 토큰을 info 로그에 찍는다
모름 | fail-no-fake-success | - | 부르는 쪽이 diff에 없다
지킴 | dep-down-only, contract-no-any
해당없음 | job-after-commit
```

### 기록 한 줄

한 줄에 JSON 하나. 칸: `t` · `repo` · `session` · `at`(계획 · 구현 · 실림 · 거절) · `commit` · `dirty` · `model` · `source`(`agent` · `hook`) · `rule` · `result` · `where` · `file` · `reason` · `trigger` · `agent`(실림만. `agent`는 하위 에이전트 안에서 실렸을 때만) · `call` · `tokens`(호출마다 첫 줄). (← 7)

### 압축 뒤 훅

- `SessionStart`의 `compact`에 건다 (← 7)
- 실림 기록에서 세션 번호로 파일을 찾아, 이름과 「이 파일들을 고치기 전에 해당 규칙을 다시 읽는다」 한 문장만 낸다. 규칙 본문은 싣지 않는다 (← 7)

### 업그레이드와 거절

- id가 있으면 규칙마다 고르고, 없는 옛 사본은 지금처럼 파일마다 고른다 (← 4)
- 거절은 `harness.json`에 적는다: `"rules": {"declined": {"llm-pipeline.md": "<버전>"}}`. 파일 단위이고, 버전이 올라가면 한 번 다시 묻는다 (← 4)

### `rule_lay.py`

깔기와 업그레이드에서 손으로 하면 조용히 빠지는 일을 맡는다. 사용자에게 묻는 일은 스킬 글에 둔다. (← 검증 세션)

| 명령 | 하는 일 |
|---|---|
| `draft` | 깔 규칙과 설명 파일을 레포 밖 폴더에 만든다. 앱 폴더 접두와 `checked:`를 채운다 (← 4) |
| `lift` | 켜진 장치가 막는 규칙의 글을 본문에서 `enforced:`로 옮긴다. 꺼짐과 모름은 그대로 둔다 (← 3 · 4) |
| `diff` | 옛 판 · 새 판 · 레포 사본을 id로 맞춰 견준다. id가 없는 사본은 「파일마다」로만 낸다 (← 4) |
| `missing` | 레포에 없는 표준 규칙 중 걸리는 코드가 있는 것을 낸다. 같은 버전에서 거절한 것은 묻지 않는다 (← 4) |

기존 레포를 견주는 절차의 글은 `harness-init/references/existing-rules.md` 한 곳에 두고 `ledger-audit`이 읽는다. (← 4)

### 규칙 후보

- 꼴은 `규칙 후보: <문장> · 이유: <한 문장>`이다. GitHub을 안 쓰면 `.claude/observations.md`에 적는다 (← 8)
- 지휘가 있으면 작업 하나가 끝날 때 지휘가, 혼자면 `/harness-gaps`를 돌릴 때 모은다 (← 8)

### 머지 가드가 규칙 파일로 보는 것

- 지금: `CLAUDE.md`, `.claude/rules/` 아래 (← 9)
- 더함: `templates/stacks/` 아래의 `rules/`와 `ledger/` 폴더에 있는 `.md`, `CLAUDE.md.tmpl` (← 9)
- 다른 레포에 같은 모양의 폴더가 있으면 그 PR도 사용자에게 간다. 멈추는 쪽으로 틀린다 (← 검증 세션)

### 까는 목록

`harness-init`의 기본 목록에 `every-change.md`와 `rule-writing.md`를 더한다. 업그레이드 모드의 「기본 규칙」 묶음에도 더해, 이미 깐 프로젝트에는 내용을 보여 주고 깔지 묻는다. (← 4, 업그레이드 묶음은 검증 세션)

## 공통 관심사

- 보안: 판정의 까닭 글을 기록하지 않는다. 린트 설정을 읽는 일은 그 프로젝트의 설정 코드를 돌린다. 이미 `verify`로 돌리는 명령과 같은 정도다 (← 3 · 7)
- 비용: `rule-judge`는 phase마다 많아야 두 번이다. 부른 수와 토큰을 기록에서 센다 (← 7)
- 운영: 기록 파일은 지우지 않는다. 컴퓨터를 바꾸면 안 따라온다 (← 8)

## 테스트 전략

테스트를 새로 쓰지 않는다(ADR-072). step마다 명령을 한 번 돌려 출력을 `summary`와 PR에 남긴다. `bash scripts/syntax-check.sh`는 늘 돌린다. (← 9)

## 배포와 롤백

- 플러그인이 바뀐 PR마다 버전을 올린다. 릴리스는 머지 뒤 지휘가 한다 (← 검증 세션)
- 되돌리기: PR마다 하나씩 되돌릴 수 있다. 이미 깐 프로젝트의 사본은 업그레이드를 돌릴 때만 바뀐다 (← 검증 세션)
- 순서: 1 → 2 → (3 · 4) → 5 → 6 → 7. 4와 7은 2 뒤면 언제든 된다 (← 9)

## ADR 문턱을 못 넘은 결정

- 작성 규범에서 `enforced:` · `checked:` · `retired:`를 말하는 문장은 PR 2에서 넣는다. 그 칸을 읽는 스크립트가 PR 2에서 생기기 때문이다. 주체: 트랙 (← 5)
- 규칙 파일을 고치는 step은 구현 세션에 넘기지 않고 사용자가 허락을 쓴 세션이 한다. 허락은 그 세션에만 걸린다. 주체: 트랙 (← 검증 세션)
