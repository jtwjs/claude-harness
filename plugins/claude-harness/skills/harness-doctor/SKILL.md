---
name: harness-doctor
description: 이미 깔린 하네스가 썩었는지 점검한다. 문서와 실제가 어긋난 곳, 존재하지 않는 경로를 가리키는 참조, 비어 있는 축적소, 조용히 자란 컨텍스트 로드량, 문서 품질(설계 명확성 · 최신성 · 실행 가능성)을 찾는다. 주기적으로 또는 "하네스 점검해줘"라고 할 때 실행한다. 부르는 쪽은 사람이다(`/harness-doctor`).
allowed-tools: [Read, Bash, Glob, Grep]
disable-model-invocation: true
---

아래 §0~§13 검사를 한다. 문서 품질은 §9가 보고, 등급 · 점수 · 압축 제안은 하지 않는다.

## 0. 버전·스키마 표류

`.claude/harness.json`의 `harness.version` ↔ `${CLAUDE_PLUGIN_ROOT}/.claude-plugin/plugin.json`의 `version`. 다르거나 비어 있으면 ⚠️와 함께 **키 차이**를 두 줄로 보고한다 — ① `${CLAUDE_PLUGIN_ROOT}/templates/.claude/harness.json`에 있는데 레포에 없는 최상위 키 ② 레포에만 있는 키(`$comment` 제외). 고치지는 않는다 — 어느 키를 받아들일지는 사람이 정한다. 버전이 다르면 `harness-init` 업그레이드 모드(§0)를 권한다.

## 1. verify drift

`CLAUDE.md`에 적힌 검증 명령 ↔ `.claude/harness.json`의 `verify`가 같은가.

> 이 둘은 **의도적으로 중복**돼 있다(사람도 봐야 하므로). 그래서 어긋날 수 있고, 그걸 잡는 게 이 검사의 존재 이유다. 정본은 `harness.json`.

`verify`가 **앱별**(`{"<root>": {…}}`)이면 root마다 대조하고, 키가 `stacks.packs[].root`와 1:1인지도 본다(root 폴더가 실재하는지 포함). 단일 앱 키와 앱별 키가 섞여 있으면 ⚠️ — 훅은 앱별만 읽는다.

`verify.test`가 있는데 `verify."$step".test`가 비면 ⚠️ — step 판정마다 전체 테스트가 돈다. 앱별이면 앱마다 본다. 고칠 길은 `harness-init`의 `$step.test` 제안 줄(§2 `git.baseBranch` 항목)이다. 명령은 실행하지 않는다(읽기 전용).

**1-b. CI 워크플로** — `.github/workflows/ci.yml`이 있으면 네 가지를 본다. ① 플레이스홀더(`grep -E '\{\{[A-Z_]+\}\}'`)가 남아 있는가(남아 있으면 🔴 — 워크플로가 통째로 무효다. `${{ github.… }}`는 세지 않는다) ② 각 `run:` 값이 `verify.*` 중 하나와 같은가(`verify`가 바뀌었는데 CI가 옛 명령을 돌리는 drift). 앱별이면 잡의 `working-directory`로 root를 찾아 `verify["<root>"]`와 대조. `secret-scan` 잡 스텝은 대조에서 뺀다 ③ `verify.test`가 비었는데 test 스텝이 없거나 `ci.test`가 `"deferred"`가 아닌가 ④ 앱별인데 단일 잡 하나이거나, 앱 잡이 있는데 `ci-gate`가 없는가(`secret-scan` 잡은 앱 잡으로 세지 않는다). 이 검사가 **harness-init §4(`fill_ci.py`로 채우기 · 앱별 `jobs`)가 안 지켜진 것을 잡는 유일한 자리**다.

## 2. 참조 무결성 (양방향)

- **정방향**: `CLAUDE.md`·`.claude/rules/`·`.claude/references/`·`.claude/README.md`에 적힌 **경로가 실재하는가**. 없는 파일·스킬·명령을 가리키면 그건 **모델이 그대로 믿는 거짓말**이다.
- **역방향**: `.claude/references/`의 모든 파일이 `rules`나 `CLAUDE.md`에서 **트리거되는가**. 아무도 안 여는 references는 **죽은 문서**다.
- **옛 지시문 틀 사본**: `.claude/references/track-brief.md`가 있고 그 안에 `step 범위`나 `## 의존`이 있으면 「옛 지시문 틀 사본이 있다. 지시문은 플러그인 틀로 쓴다」를 알린다.

## 3. 빈 축적소

`.claude/rules/non-obvious-patterns.md`가 **비어 있는가.** 플러그인이 심는 「시드」 절은 세지 않는다 — `---` 아래만 본다.

> 비었다는 것은 아직 아무 함정도 안 겪었거나, **겪고도 안 적었다**는 뜻이다. 후자면 이 레포에서 같은 사고가 반복된다.

`docs/system/glossary.md`(레포 용어 정본, 하네스 레포 ADR-038)가 없거나 표에 항목이 0개면 ⚠️로 적는다. 옛 자리 `docs/glossary.md`에만 있으면 「없음」 대신 새 자리로 옮기라고 알린다. 고칠 길은 `harness-init` 업그레이드 모드(§0)다. 읽기만 하고 파일은 쓰지 않는다.

## 4. 라우팅 1:1

`.claude/README.md`의 라우팅 표에 적힌 스킬·에이전트가 **실재하는가**(정방향만). 설치돼 있는데 표에 없는 것은 세지 않는다 — 플러그인 `skills/`의 스킬 전부를 표에 올리는 것이 목적이 아니라, 표가 거짓을 가리키지 않는 것이 목적이다. 역방향까지 세면 init 직후부터 늘 ⚠️다.

## 5. 🔴 컨텍스트 로드량 (두 축)

이 하네스에서 **유일하게 숫자를 보는 검사**다. 나머지 검사는 통과하면 조용하지만, **로드량은 조용히 자란다.**

| 축 | 재는 것 | 임계 | 넘으면 |
|---|---|---|---|
| **상시 로드량** | `paths:` frontmatter가 **없는** `rules/*.md`의 **합계 바이트** | ≈10KB | `paths:`를 안 붙인 파일을 지목 |
| **매칭 폭탄** | `rules/*.md` **개별 파일**의 본문 크기(머리 제외). §13의 「본문 크기」 알림이 센다. 여기서 다시 세지 않는다 | 4KB(4,096바이트) | **`references/`로 내리라고 권고** |

상시 로드량 합에서 `code-smells.md`는 뺀다. 꼴을 바꾸지 않고 통째로 늘 싣기로 정한 냄새 목록이라 `paths:`를 붙이라고 지목하지 않는다(규칙 목록 스크립트가 냄새 파일을 크기 상한에서 빼는 것과 같은 이유).

장부(`frontend*.md` · `backend*.md` · `operations.md`)는 이 권고에서 빼고 바이트만 여기서 세어 적는다. 장부를 `references/`로 옮기면 `paths:` 자동 실림과 코드 리뷰 멈춤 절이 꺼진다(하네스 레포 ADR-052 D6 · 하네스 레포 ADR-055 D2 · D8).

> ⚠️ **두 번째 축이 핵심이다.** `paths:`를 붙였다고 안심하면 안 된다 — **매칭되면 그 파일은 통째로** 들어온다. 조건부는 *빈도*를 줄이지 *크기*를 줄이지 않는다.

줄 수도 같이 적는다: `CLAUDE.md` 줄 수, `.claude/rules/` 아래 `*.md` 합계 줄 수. 임계는 `$(claude-harness root)/hooks/cadence-reminder.sh`의 `CLAUDE_MAX_LINES` · `RULES_MAX_LINES` 값을 읽어 쓴다. 숫자를 여기 옮겨 적지 않는다(원천은 그 훅 하나다). 넘으면 ⚠️로 적고 줄 수와 임계를 나란히 쓴다.

**교차 확인**: `claude plugin details <plugin>`의 `Always-on` 값도 함께 보고한다. **컴포넌트당 ≤180토큰**(하네스 레포 `docs/design-notes.md` §3)을 넘으면 ⚠️ — 넘긴 컴포넌트를 `always-on` 내림차순 상위부터 지목한다. always-on을 키우는 것은 본문이 아니라 **`description` 길이**뿐이므로, 지목 대상은 description이다.

그 옆에 모델이 실제로 보는 양도 같이 찍는다 — 하네스 레포면 레포 루트에서 `python3 scripts/always-on.py plugins/claude-harness`(자동 입구 스킬 + 에이전트 description 글자 수 · 컴포넌트별 큰 순). details 값은 `disable-model-invocation` 스킬도 세므로 둘을 나란히 적고, details 값을 지우지 않는다.

## 6. 반복 계수 (`harness-gaps`)

`.claude/observations.md`를 열고 **승격 문턱에 닿은 행**이 있으면 승격 판정을 `${CLAUDE_PLUGIN_ROOT}/skills/harness-gaps/SKILL.md`대로 같이 돈다. 문턱은 `.claude/rules/promotion.md`(없으면 `${CLAUDE_PLUGIN_ROOT}/templates/.claude/rules/promotion.md`)에서 읽는다. 원장 파일이 없으면 "아직 안 셌다"로 **보고만** 한다 — 만드는 것은 `harness-gaps` 몫이다(이 스킬에는 Write가 없다).

> 검사 3(빈 축적소)과 다르다 — 저기는 *비어 있나*를 보고, 여기는 *찬 것을 안 옮겼나*를 본다. 문턱을 넘긴 행이 방치되면 계수기를 둔 값이 없어진다.

## 7. 설정 ↔ 실재

**7-a. 스택 팩**: `harness.json.stacks.packs` ↔ 실제 빌드 파일(`${CLAUDE_PLUGIN_ROOT}/templates/stacks/README.md` 판정표) ↔ `.claude/rules/`에 깔린 팩 규칙. 셋이 어긋나면 ⚠️ — 빌드 파일은 있는데 팩이 없거나, 팩은 적혀 있는데 규칙 파일이 없거나, 모노레포 팩 규칙의 `paths:`가 앱 디렉터리를 안 붙여 0개 파일에 매칭되는 경우. 층 팩(`fe/…` · `be/…`)은 아래도 본다(보고만 하고 파일은 쓰지 않는다):

- `stacks.packs`에 `${CLAUDE_PLUGIN_ROOT}/templates/stacks/README.md` 「옮김표」의 옛 팩 id가 있으면 ⚠️ — `harness-init` 업그레이드 모드로 옮긴다
- 프론트 팩인데 `.claude/rules/frontend.md`(나눈 `frontend-*.md` 포함)가 없으면 ⚠️ 「장부 없음」. 백엔드 팩인데 `.claude/rules/backend*.md`가 하나도 없으면 ⚠️ 「장부 없음」
- 장부가 있으면 결정 칸 「미정」 개수를 층마다 수치로 적는다(프론트 `frontend*.md` · 백엔드 `backend*.md`, ⚠️ 아님)

팩과 상관없이(팩 없는 레포 포함) `.claude/rules/operations.md`가 없으면 ⚠️ 「장부 없음」(운영). `.claude/harness.json`의 `ops.owner`가 `other`면 내지 않는다. 배포와 서버를 다른 사람이 맡아 운영 장부를 안 깐 레포다(하네스 레포 ADR-120).
팩과 상관없이(팩 없는 레포 포함) 운영 장부가 있으면 결정 칸 「미정」 수와 「배포 전」 수를 따로 적는다(⚠️ 아님). 「미정: 배포 전」은 「미정」 수에 넣지 않는다.

**7-b. 릴리스**: `release.tool`이 `"changesets"`인데 `.changeset/config.json`이 없거나, 반대로 `.changeset/`은 있는데 `release.tool`이 `null`이면 ⚠️ — `changeset` 스킬이 0단계에서 잘못 skip 하거나 잘못 돈다.

**7-c. gitignore**: 루트 `.gitignore`에 `.claude/reports/` · `.env`가 없으면 ⚠️ — 비밀값 파일이 커밋될 수 있고, 채점 리포트가 다른 클론에서 untracked 로 뜬다(훅은 지금 클론의 `.git/info/exclude`에만 넣는다. `${CLAUDE_PLUGIN_ROOT}/templates/.gitignore.append` 미적용).

**7-d. 확인받기**: `.claude/settings.json`의 `permissions.ask` 줄마다 그 명령이 레포에 실재하는지 본다 — `npm run <x>` · `pnpm <x>` 같은 스크립트는 `package.json` scripts, `make <x>`는 Makefile 타깃, `./gradlew <x>`는 빌드 파일에서 찾는다. 그 밖의 줄(CI 배포 잡에서 따온 스크립트 · 마이그레이션 도구 명령)은 `harness-init` §2-c가 찾는 곳(`.github/workflows/*.yml` · 빌드 파일 · 레포 안 스크립트 경로)에서 명령 머리를 찾고, 거기서도 못 찾으면 ⚠️ 대신 「확인 못 함」으로 적는다. 템플릿 공통 줄(`${CLAUDE_PLUGIN_ROOT}/templates/.claude/settings.json`의 `ask`)은 세지 않는다. 없는 명령을 가리키면 ⚠️ — 배포 · 마이그레이션 명령 이름이 바뀌면 새 이름은 확인 없이 돈다.

## 8. README 목차 ↔ 플러그인 `skills/`

하네스 레포에서만 본다 — 레포에 `plugins/claude-harness/skills/`와 README 스킬 표가 없으면(하네스를 깐 대상 레포) "해당 없음"으로 적는다. 하네스 레포에는 지금 테스트가 없다(하네스 레포 ADR-072). 이 검사를 돌리던 테스트 묶음도 함께 지웠으므로, 하네스 레포에서도 "해당 없음: 테스트 없음, 재설계 때 다시"로 적고 따로 세지 않는다.

## 9. 문서 품질 (세 축)

대상은 `CLAUDE.md` · `.claude/rules/` · `.claude/references/`다. 경로 실재는 §2, 버전 표류는 §0, `CLAUDE.md`와 `verify`가 같은지는 §1, 팩 · 설정은 §7이 본다. 여기서 다시 세지 않는다. 다만 적힌 명령(검증 명령 포함)이 매니페스트에 지금도 있는지는 §1이 보지 않으므로 아래 최신성이 본다. 명령은 실행하지 않는다(읽기 전용).

템플릿에서 그대로 온 줄은 세지 않는다. `${CLAUDE_PLUGIN_ROOT}/templates/`의 같은 이름 파일(`CLAUDE.md`는 `CLAUDE.md.tmpl`)에 같은 줄이 있으면 건너뛴다. 레포가 쓰거나 고친 줄만 본다.

| 축 | ⚠️ 조건 | 찾는 법 | 보지 않는 것 |
|---|---|---|---|
| 설계 명확성 | `CLAUDE.md` 「구조」 절에 진입점 · 의존 방향이 없다. 또는 진입점 파일의 import 몇 줄이 적힌 방향과 어긋난다. rules · references 파일에 어느 코드에 대한 것인지(`paths:` 또는 본문의 대상 경로)가 없다 | 「구조」 절과, 거기 처음 적힌 진입점 파일의 import 줄 전부를 읽는다(ADR의 「대표 import」를 진입점 하나로 좁혔다). 진입점이 안 적혀 있으면 그 자체가 ⚠️다. references는 통째로 읽고, rules는 머리와 첫 절을 읽는다 | 폴더 목록 · 전체 의존 그래프 |
| 최신성 | 적힌 스크립트 이름이 매니페스트(`package.json` scripts · Makefile 타깃 · 빌드 파일 태스크)에 없다. 적힌 의존성 버전이 매니페스트와 다르다. 지운 기능을 설명한다. TODO나 `{{…}}` 자리표시자가 남았다 | `grep -n 'TODO'` · `grep -nE '\{\{[A-Za-z_]+\}\}'`. 스크립트 이름은 `npm run <x>` · `pnpm <x>` · `make <x>` · `./gradlew <x>` 꼴을 매니페스트와 대조한다. 지운 기능은 적힌 기능 이름 · 환경 변수 · 플래그를 코드에서 grep해 0건이면 걸린다. TODO를 규칙으로 말하는 줄(예: 「TODO를 남기지 않는다」)은 세지 않는다 | 경로 실재(§2) · 명령 실행 |
| 실행 가능성 | 지시 줄에 대상(어디)이나 행동(무엇을 하거나 하지 마라)이 없다. 예: 「코드를 깔끔하게 유지한다」 | 지시 줄은 명령형으로 끝나는 줄(「~한다」 · 「~하지 않는다」 · 「~하라」)이다. 그 줄마다 대상과 행동이 둘 다 있는지 본다. 설명 줄(무엇이 어디 있는지 알려 주는 줄)은 세지 않는다 | 문체 · 길이 · 점수 |

- 걸린 줄마다 `파일:줄 — 축 — 빠진 것` 한 줄로 적는다. 축마다 5줄까지 적고 나머지는 「외 N줄」로 센다. 등급과 점수는 매기지 않는다.
- 이 검사는 모델 판단이 들어가 회차마다 결과가 조금 다를 수 있다. 판단이 갈리는 줄은 ⚠️ 대신 「확인 못 함」과 이유로 적는다.
- 세 축과 따로, 판정이 결정적인 지시 줄(같은 입력에 늘 같은 답이 나오는 규칙)에 어기면 실패하는 장치(린트 설정 · 테스트 · 훅 · 스크립트)가 레포에 없으면 `파일:줄 — 구조 후보 — 막을 장치 종류` 한 줄로 적는다. ⚠️로 세지 않고 장치도 만들지 않는다. 옮길지는 `.claude/rules/promotion.md`의 승격 문턱으로 정한다.
- 개념 출처: Apache-2.0 공개 플러그인 `claude-md-management`의 품질 기준 · 세션 학습 회수. 구조 후보 줄은 공개 글 「에이전트용 글 감사 프롬프트」(2026-12-03)의 주장 분류. 문장은 옮기지 않았다.

## 10. 지휘 자리 연결

지휘 자리와 세컨드브레인(사용자의 개인 지식 저장소)의 연결이 끊겼는지 본다. 지휘 자리면 이 검사는 보드를 한 번 실행한다. 돌리기 전에 그렇다고 한 줄로 알린다. 훅은 보드가 실패해도 세션을 막지 않아서, 직접 돌려 봐야 실패를 알 수 있다.

```bash
python3 "$(claude-harness root)/skills/harness-init/scripts/seat_check.py" links
```

| 결과 | 적을 것 |
|---|---|
| 종료 0 · 「건너뜀」 | 「해당 없음」과 이유 |
| 종료 0 · 그 밖 | ✅. 「연결 안 함」과 알림이 있으면 그대로 싣는다. ⚠️로 세지 않는다 |
| 종료 1 | ⚠️ 줄을 고칠 방법까지 모두 그대로 싣는다. 「연결 안 함」과 알림도 싣는다 |
| 종료 2 | 「확인 못 함」과 이유 |

한 번만 돌린다. 연결은 고치지 않고 스크립트가 낸 고칠 방법만 전한다. 세컨드브레인의 파일은 열지 않는다.

## 11. 덜기 점검 알림

하네스 레포에서만 본다. 하네스 레포(`plugins/claude-harness/`가 있는 레포)가 아니거나 `evals/baseline.json`(하네스 레포의 덜기 점검 기준점, 하네스 레포 ADR-045)이 없으면 스크립트가 「해당 없음」을 낸다. 세션 안내에 적힌 정확한 모델 ID를 넣어 한 번 돌린다. 지금 모델 ID를 모르면 스크립트를 돌리지 않고 「확인 못 함 — 모델 ID 모름」으로 적는다. 추측한 값을 넣지 않는다.

```bash
python3 "$(claude-harness root)/skills/harness-doctor/scripts/eval_baseline.py" "<지금 모델 ID>"
```

| 결과 | 적을 것 |
|---|---|
| 종료 0 · 「해당 없음」 | 「해당 없음」과 이유 |
| 종료 0 · 그 밖 | ✅ |
| 종료 1 | ⚠️ 줄을 그대로 싣는다. 덜기 점검은 비용을 확인한 뒤 사람이 돌린다(하네스 레포 `evals/README.md`)고 한 줄 덧붙인다 |
| 종료 2 | 「확인 못 함」과 이유 |

eval을 돌리지 않는다. 기준점 파일을 고치지 않는다.

## 12. 문서 구조

지금 모습은 `docs/system/`에, 작업 하나의 설계 세트는 `docs/plans/<기능-날짜>/`에 둔다(하네스 레포 ADR-076). 보고만 한다.

- `.claude/rules/system-docs.md` · `.claude/rules/promotion.md`가 없거나 `.claude/harness.json`에 `docs.archive` 칸이 없으면 ⚠️. 고칠 길은 `harness-init` 업그레이드 모드(§0)다
- `docs/system/` 문서에 ADR 번호나 날짜가 있으면 `파일:줄`로 알린다: `grep -rnE 'ADR-[0-9]+|[0-9]{4}-[0-9]{2}-[0-9]{2}' docs/system`
- 기준 브랜치의 `docs/plans/`에 남은 폴더(`git ls-tree -d --name-only origin/<base> docs/plans/`, `<base>`는 `bash "$(claude-harness root)/scripts/base-branch.sh"` 출력) 중 열린 PR과 이어지지 않는 것을 알린다. 마무리가 빠진 작업일 수 있다. 열린 PR의 본문이나 바뀐 파일(`gh pr list --state open --json number,body,files`)에 그 폴더 이름이 있으면 이어진 것이다. PR을 읽지 못하면 「확인 못 함」으로 적는다
- `docs.archive`가 `"hub"`면 허브가 있는지 본다: `python3 "$(claude-harness root)/skills/harness-init/scripts/seat_check.py" hub "<레포 폴더>"`. 출력이 「허브 없음」이나 「건너뜀」이면 ⚠️와 그 이유, 「확인 못 함」이면 「확인 못 함」과 이유로 적는다

작업별 옛 설계 폴더와 `docs/retro/`가 남아 있는 것은 알리지 않는다. 그대로 두는 것이 정상이다.

## 13. 규칙 검사

규칙의 id · 머리 문법 · 가리킨 파일 · 크기와, 규칙에 적힌 막는 장치가 이 레포에서 실제로 켜졌는지 본다(하네스 레포 ADR-078). 레포 루트에서 한 번 돌린다. 파일은 쓰지 않는다. 린트 설정을 읽으려고 그 레포의 설정 코드를 돌린다.

```bash
python3 "$(claude-harness root)/scripts/rule_index.py" check
```

| 결과 | 적을 것 |
|---|---|
| 종료 0 · 알림 없음 | ✅와 규칙 수 |
| 종료 0 · 알림 있음 | ⚠️. 「알림」 줄을 그대로 싣는다. 「되돌릴 줄」도 싣는다 |
| 종료 1 | 🔴. 「오류」 줄을 그대로 싣는다. 「알림」 줄은 ⚠️로 같이 싣는다 |
| 종료 2 | 「확인 못 함」과 이유 |

규칙 검사 출력에 「걸리는 파일 0개」 알림이 나오면 그 줄도 그대로 보인다.

이어서 규칙이 안 닿는 곳을 본다. 출력을 줄이지 않고 그대로 보인다. 알리기만 한다(⚠️ 아님). 종료 2면 「확인 못 함」과 이유를 적는다.

```bash
python3 "$(claude-harness root)/scripts/rule_index.py" gaps
```

이어서 레포에 없는 표준 규칙을 본다. 걸리는 코드가 생겼는데 안 깔린 규칙이 여기서 나온다.

```bash
python3 "$(claude-harness root)/scripts/rule_lay.py" missing
```

| 결과 | 적을 것 |
|---|---|
| 「권함」 | ⚠️. 줄을 그대로 싣는다. 고칠 길은 `harness-init` 업그레이드 모드(§0)다 |
| 「거절함」 · 「빠진 규칙」 | 알리기만 한다(⚠️ 아님). 일부러 뺀 것일 수 있다 |
| 종료 1 · 2 | 「확인 못 함」과 이유 |

규칙 파일은 고치지 않는다. 고칠지는 사용자가 정한다. 규칙이 가리킨 파일이 없다는 줄은 여기에만 적고 §2에서 되풀이하지 않는다.

## 출력

각 검사에 **✅ / ⚠️ / 🔴** 하나와 근거 한 줄. 수치가 있는 것은 수치를 적는다. 찾지 못했거나 판단이 갈려 단정할 수 없는 것은 「확인 못 함」과 이유로 적는다(7-d · §9 · §10 · §11 · §12 · §13).

마지막에 **가장 먼저 고칠 것 하나**만 고른다 — 전부 나열하면 아무것도 안 고친다.

**금지**: 자동으로 고치지 않는다. 진단하고 제안까지만.
