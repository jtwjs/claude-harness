# Step 1: rule-index-script

`tdd: false`. 사유: ADR-072(이 레포는 테스트를 두지 않는다).

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/rul-2026-12-20/DESIGN-DOC.md: 3절 「id」 · 「강도」 · 「장치가 있나」 · 「언제 실리나」 · 「인덱스」, 5절 「낡음을 보는 법」
- docs/plans/rul-2026-12-20/ARCHITECTURE.md: 「규칙 파일의 꼴」 · 「`rule_index.py`」
- docs/plans/rul-2026-12-20/PRD.md: AC-6 · AC-7
- plugins/claude-harness/hooks/lib/doc_scope.py: 머리의 `paths`를 읽는 법과 glob을 정규식으로 바꾸는 법의 본보기. 불러오지 않고 참고만 한다. 중괄호와 앞의 `/`를 「모름」으로 넘기는 점이 다르다
- plugins/claude-harness/hooks/deny-patterns.yaml: 훅의 거절 id
- kits/react-vite/eslint.config.js · kits/nextjs/eslint.config.mjs · kits/kotlin-spring/src/test/kotlin/dev/stackkits/app/ArchitectureTest.kt

## 의도

- 채우는 수용 조건: AC-6의 명령 셋, AC-7의 장치 확인
- 지금은 어느 규칙이 어느 파일에 걸리는지, 막는 장치가 실제로 켜졌는지 답하는 것이 없다
- 가장 나쁜 실패는 꺼진 장치를 「켜짐」으로 내는 것이다. 그 규칙은 아무도 안 본다. 애매하면 「모름」이다

## 작업

`plugins/claude-harness/scripts/rule_index.py` 하나를 새로 쓴다. Python 표준 라이브러리만 쓴다. 어떤 파일도 쓰거나 고치지 않는다.

### 부르는 법

```
rule_index.py [--root <레포>] [--rules <폴더> ...] [--template] [--json] list
rule_index.py [같은 선택] for <파일...>
rule_index.py [같은 선택] check
```

- `--root` 기본은 지금 폴더의 git 최상위다. `paths:`는 이 폴더 기준으로 맞춘다
- `--rules` 기본은 `<root>/.claude/rules`다. 여러 번 줄 수 있고, 폴더 아래 `*.md`를 다 읽는다
- `--template`은 하네스 레포의 템플릿을 볼 때만 쓴다. `--rules`가 없으면 이 스크립트 옆 `../templates/.claude/rules`와 `../templates/stacks/**/rules`를 읽는다. 아래 `check`에서 다르게 다룬다
- 종료 코드: 0 정상 · 1 `check`가 오류를 찾음 · 2 쓰는 법이 틀렸거나 폴더를 못 읽음

- `--timeout <초>`: 린트 설정을 묻는 시간 제한. 기본 60. 넘기면 그 앱의 eslint 장치는 모두 「모름」이다. 일부만 답을 받았어도 쓰지 않는다

구현하며 정한 것

- 장치마다 `@`가 다르면 볼 파일은 합집합이고, 장치는 자기 범위만 막는다
- `eslint . || true`는 꺼짐, `eslint src`면 폴더 밖 파일은 꺼짐, 못 읽는 명령은 모름이다
- 찾을 글자는 린트 옵션의 안내 글(`message`)을 빼고 찾는다
- 파일 안의 `eslint-disable`과 archunit 검사의 본체는 안 본다. 스크립트 머리 글에 한계로 적는다
- 같은 id가 본문과 `enforced`에 다 있으면 오류다
- `for`에는 훅 줄을 안 낸다. `list --template`의 상태는 모두 모름이다
- `.claude/references/<이름>`은 `templates/.claude/references/`와 `templates/stacks/**/references/`에서 찾는다

### 머리 읽기

- 칸은 `paths` · `code` · `checked` · `retired` · `enforced`다. 모르는 칸은 넘긴다
- 읽는 꼴: 한 줄 배열(따옴표 있는 것과 없는 것), `- ` 목록, 한 값, `enforced`의 `id` · `by` · `text` 묶음 목록. 빈 배열과 ` #` 주석도 읽는다
- 이 꼴로 확실히 못 읽으면 추측하지 않고 문법 오류로 낸다. Claude Code는 머리가 깨지면 그 파일을 늘 싣는다

### 규칙 줄

- 꼴: `- **[id]** 글`. id 뒤에 `(권함)`이나 `(사람)`이 올 수 있다. id는 소문자 · 숫자를 `-`로 이은 두 마디 이상이다. `[셸 · 검증]` 같은 영역 이름은 규칙으로 세지 않는다
- 들여 쓴 다음 줄은 같은 규칙의 글이다
- 코드 블록과 HTML 주석 안은 읽지 않는다. `rule-writing.md`처럼 꼴을 설명하는 글이 규칙으로 잡히지 않아야 한다
- 장치는 글 끝의 `(장치: …)`에서 읽는다

### 장치를 적는 꼴

`<종류> `<이름>` "<찾을 글자>" @ `<볼 파일 glob>``. 찾을 글자와 볼 파일은 선택이다. 여럿이면 ` · `로 잇는다. 찾을 글자 안의 `|`는 「이 가운데 하나」다. `enforced`의 `by`도 같은 꼴이고, 거기서는 백틱이 없어도 읽는다.

| 종류 | 예 | 켜짐 |
|---|---|---|
| `eslint` | `` eslint `no-restricted-syntax` "ExportDefaultDeclaration" `` | 그 파일에 적용되는 설정에서 오류 수준이다. 찾을 글자가 있으면 그 규칙의 설정 값을 JSON으로 바꾼 글에 그 글자가 있다 |
| `archunit` | `` archunit `domainIsPure` `` | `src/test` 안의 `@AnalyzeClasses`가 붙은 클래스에 그 이름의 `@ArchTest`가 있고, 그 검사나 클래스에 `@ArchIgnore` · `@Disabled`가 없고 주석 처리도 안 됐다. `@AnalyzeClasses`의 패키지가 `src/main`에 실제로 있다 |
| `test` | `` test `OpenApiContractTest` `` | 그 이름의 테스트 클래스가 있고, 안에 `@Test`가 하나 넘게 있고, `@Disabled`가 하나도 없다 |
| `config` | `` config `**/application.yml` "ddl-auto: validate" `` | 그 glob에 맞는 파일이 있고, 주석이 아닌 줄에 그 글자가 있다. 같은 키를 다른 값으로 적은 파일이 glob 안에 있으면 꺼짐이다 |
| `compiler` | `` compiler `kotlin` `` | 그 언어의 소스를 쓴다 |

- 같은 종류가 여럿이면 다 켜져야 한다. 종류가 다르면 파일마다 하나라도 막으면 된다. `eslint`는 js · ts 계열 확장자만, `archunit`과 `compiler kotlin`은 `.kt`만 막는다. `test`와 `config`는 같은 앱의 파일을 막는다
- 앱은 `harness.json`의 `stacks.packs[].root`다. 없으면 레포 전체가 앱 하나다

### 켜짐을 보는 법

- 볼 파일: git이 아는 파일(추적 + 아직 안 더한 새 파일, `.gitignore`는 뺌) 가운데 규칙 파일의 `paths:`에 맞는 것 **전부**다. `@ glob`이 있으면 거기에도 맞는 것만이다. `for`에서는 받은 파일만 본다
- 테스트(`*.test.*` · `*.spec.*` · `src/test/**`) · 스토리 · `*.msw.*` · 생성물(`*.gen.*` · `generated.*` · `*.d.ts`)은 뺀다. 다 빼서 0개가 되면 빼지 않는다
- 하나라도 안 막히면 꺼짐이다. 까닭에 처음 안 막힌 파일 하나를 적는다. 린트가 안 보는 파일(설정이 빼 둔 것)도 안 막힌 것이다
- 맞는 파일이 0개면 모름이다
- 린트 설정은 앱 폴더에서 그 앱에 깔린 eslint로 묻는다. 파일마다 프로세스를 띄우지 말고, node 하나에서 `ESLint.calculateConfigForFile`로 한 번에 묻는다. `eslint --print-config`와 같은 답이다. 시간 제한은 60초다
- 명령을 안 찾음 · 의존성 없음 · 설정 오류 · 시간 넘김 · 모르는 종류는 모름이고, 까닭을 한 줄로 낸다. 오류 글을 통째로 옮기지 않는다
- 장치를 돌리는 명령이 `.claude/harness.json`의 `verify`에 없으면 꺼짐이다. 파일이 없거나 못 읽으면 모름이다. 앱별 `verify`면 그 앱의 것을 본다. `$`로 시작하는 칸은 보지 않는다
  - `eslint`: 명령에 `eslint`가 있다. `pnpm lint` · `npm run lint` · `yarn lint` 꼴은 그 앱 `package.json`의 scripts를 따라가 본다. 스크립트끼리 부르는 것도 따라간다
  - `archunit` · `test` · `config`: Gradle이나 Maven이 테스트를 돌린다. `-x test`만 있는 명령은 아니다
  - `compiler`: Gradle이나 Maven이 컴파일하거나 테스트나 빌드를 한다

### 명령 셋

- `list`: 규칙마다 한 줄. id · 강도 · 거는 것 · 판정하는 쪽 · 장치와 상태 · `파일:줄`. 머리의 `enforced`도 한 줄씩 낸다
  - 판정하는 쪽: 장치가 켜짐이면 「기계」, `(사람)`이면 「사람」, 나머지는 「AI」
  - 훅의 거절 조건은 「기계(훅)」 줄이다. `deny-patterns.yaml`의 id를 읽어 낸다. 손으로 적은 목록을 스크립트에 두지 않는다
  - `--json`: `{"version": 1, "rules": [...]}`. 줄마다 `id` · `level`(`must` · `should`) · `judge`(`machine` · `hook` · `ai` · `human`) · `paths` · `code` · `devices`(`[{"by", "status", "reason"}]`, 상태는 `on` · `off` · `unknown`) · `status`(장치 전체) · `source`(`body` · `enforced` · `hook`) · `file` · `line` · `text`. 다른 도구가 기대는 꼴이다
- `for <파일…>`: 받은 파일에 걸리는 규칙만. 아직 없는 파일의 경로도 된다
  - `paths:`가 없는 규칙 파일은 늘 걸린다. `code:`는 파일이 있을 때 내용에 그 정규식이 있으면 건다. `paths:`나 `code:` 하나만 맞아도 걸린다
  - `enforced`에 있고 장치가 켜짐이 아니면 글까지 낸다. 본문에 있는 것은 글을 안 낸다. 이미 실리기 때문이다
  - 맨 끝에 「AI가 볼 것」의 id만 한 줄로 낸다. 강도가 권함인 것은 `(권함)`을 붙인다
- `check`: 오류와 알림으로 가른다. 오류가 있을 때만 종료 1이다

| 보는 것 | 등급 |
|---|---|
| 같은 id가 둘 이상 | 오류 |
| `retired`에 있는 id를 다시 씀. 어느 파일의 `retired`든 본다 | 오류 |
| 머리 문법 · 장치 꼴을 못 읽음 | 오류 |
| `paths:` 칸이 있는데 비었다. `--template`이면 `code:`가 있을 때 넘긴다 | 오류 |
| 가리킨 `.claude/…` 파일이 없다 | 오류 |
| 가리킨 다른 파일이 없다 | 알림 「깨짐」 |
| 가리킨 파일이 `checked:` 뒤에 바뀌었다. 그 파일을 처음 더한 커밋은 안 센다 | 알림 「다시 볼 것」 |
| 머리를 뺀 본문이 4,096바이트를 넘는다 | 알림 |
| `enforced`에 있는데 장치가 켜짐이 아니다 | 알림. 되돌릴 줄을 그대로 보인다 |
| 본문에 있는데 장치가 켜짐이다 | 알림 「글을 빼도 됨」 |

- 가리킨 파일: 백틱 안에 있고 `/`와 확장자가 있는 글자다. `* < > { } …`나 공백이 있으면 뺀다. 최상위 기준으로 찾고, 없으면 그 글자로 끝나는 추적 파일이 있는지 본다
- `--template`이면 장치 · 낡음 · 「깨짐」은 보지 않는다. 깐 프로젝트가 있어야 답이 나온다. `.claude/…`는 `../templates/.claude/…`에서 찾는다. 장부(`frontend*.md` · `backend*.md` · `operations.md`)는 깔 때 생기므로 넘긴다
- 장부 파일은 규칙으로 읽지 않는다. 크기 알림도 안 낸다

### 경로 맞추기

`*.md`처럼 `/`가 없으면 어느 폴더에서나, `/*.md`는 맨 위에서만 맞는다. `**/`는 0개 이상의 폴더다. 중괄호는 펼친다. 겹친 중괄호도 펼친다. `*`와 `?`는 `/`를 안 넘는다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 임시 폴더에 작은 git 레포와 규칙 파일 셋을 만들어 돌린 출력을 끝 메시지에 싣는다: `list` · `list --json` · `for`(있는 파일 · 없는 파일) · `check`(오류 0일 때와 위 표의 오류마다 하나씩)
- 경로 맞추기 여섯 꼴의 맞음과 안 맞음을 하나씩 돌린 출력
- 코드 블록 안의 `- **[id]**`가 규칙으로 안 잡힌다
- `list --template`이 지금 템플릿에서 오류 없이 끝난다. 지금 id가 있는 것은 `every-change.md`의 셋과 훅의 일곱뿐이다

## 검증 절차

1. 검증 세션이 위 명령을 돌린다
2. 검증 세션이 레포 밖에 깔아 둔 kit 셋으로 린트 끄기 · 경고로 낮추기 · 설정 깨뜨리기 · `verify`에서 린트 빼기 · `@ArchTest`에 `@ArchIgnore` 붙이기를 돌린다. 다섯 다 「켜짐」이 아니어야 한다
3. 결과는 검증 세션이 `phases/rul-index/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 금지
- 규칙 파일(`templates/**/rules/` · `templates/**/ledger/` · `*.tmpl` · `.claude/rules/` · `CLAUDE.md`)을 고치지 않는다
- 새 테스트 파일을 만들지 않는다(ADR-072)
- 레포의 `kits/` 안에 의존성을 깔지 않는다
- `~/.claude` 아래를 읽지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다
