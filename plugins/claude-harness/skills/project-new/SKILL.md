---
name: project-new
description: 새 코드 레포를 kit 보일러플레이트(kotlin-spring·nextjs·fullstack 등)로 만들 때("Spring/Next로 새 레포", "보일러플레이트로 시작") 쓰고, 바로 harness-init 까지 돌린다. 노트 · 문서의 프로젝트 페이지를 만드는 요청은 아니다. 기존 레포에 하네스만 깔 때는 harness-init 을 쓴다. 부르는 쪽은 사람이다(`/project-new`).
allowed-tools: [Read, Write, Edit, Bash, Glob, Grep]
disable-model-invocation: true
---

코드 뼈대는 kit 레포(주소는 플러그인 `paths.json`의 `kits.repoPath`), AI 환경은 이 플러그인의 스택 팩이 정본이다. 이 스킬은 둘을 잇기만 한다.

## 1. 고르기

- kit 목록은 **레포에서 읽는다** — 기억으로 적지 않는다: `python3 "$(claude-harness root)/skills/project-new/scripts/kit_source.py" list`
- 고정할 ref(태그)도 레포에서 읽는다: `python3 "$(claude-harness root)/skills/project-new/scripts/kit_source.py" tags`(첫 줄이 최신 태그). 최신 태그를 제안하고, 태그가 없으면 그 사실을 보고하고 묻는다(브랜치 이름으로 대신하지 않는다)
- 사용자에게 kit · ref · 대상 경로를 묻는다. 대상 경로가 이미 있고 비어 있지 않으면 **멈춘다**(덮어쓰지 않는다). 대상 경로나 그 상위에 이미 `.git`이 있으면(`git -C <상위> rev-parse` 성공) 역시 **멈추고** 묻는다.
- ⚠️ **web + server 는 `fullstack` kit 하나로 받는다.** 단일 kit 두 개(예: `nextjs` + `kotlin-spring`)를 한 폴더에 겹쳐 받지 않는다 — §2 가 kit 마다 `git init`을 해 레포 안에 레포가 생긴다.

| kit | 모양 | 팩 |
|---|---|---|
| `kotlin-spring` | 단일 앱 | `be/kotlin-spring` |
| `nextjs` | 단일 앱 | `fe/nextjs` |
| `react-vite` | 단일 앱(FE만 — React + Vite, 계약 스냅샷 `contracts/openapi.json` 포함) | `fe/react-vite` |
| `fullstack` | 모노레포 `apps/api`(Kotlin Spring) + `apps/web`(React + Vite), 계약 파이프라인 포함(openapi.json → 생성 타입) | `be/kotlin-spring` + `fe/react-vite` |

## 2. 복사

```bash
src=$(python3 "$(claude-harness root)/skills/project-new/scripts/kit_source.py" ref <kit> <ref>) || { echo "ref 실패 — degit 하지 않고 멈춘다"; exit 1; }
npx --yes degit "$src" <대상 경로>    # ref 고정 — 태그만 받는다
cd <대상 경로> && git init -q
```

- ref 없이 degit 하지 않는다. 같은 kit 이름이라도 시점마다 다른 뼈대가 나온다. 쓴 값은 §4에서 `harness.json` `stacks.kitRef`에 `ref` 출력 그대로 남긴다
- 예시 도메인(article)은 **지우지 않는다** — 첫 검증이 통과하는 것을 본 뒤 사용자가 정한다. 지울 파일 목록만 보고한다.
- 패키지·그룹 이름(`dev.stackkits.app`, `package.json`의 `name`) 변경은 사용자가 원할 때만 한다.

## 3. 첫 검증

검증 명령은 **degit한 폴더 안의 kit README 검증 표**를 읽어 그대로 돈다 — 기억이나 이 스킬의 예로 대신하지 않는다(`./gradlew …`는 Docker · JDK 필요, `pnpm install` 먼저). 모노레포면 앱 폴더마다 그 폴더에서 돈다. red/green을 그대로 보고한다. 실패하면 고치지 말고 원인(Docker 꺼짐 · JDK 버전 · `JAVA_HOME` 등)을 보고한다.

## 4. 하네스

`${CLAUDE_PLUGIN_ROOT}/skills/harness-init/SKILL.md`를 읽고 그대로 이어서 돈다. 스택 판정은 빌드 파일로 하므로 kit과 팩이 자연히 맞는다. `CLAUDE.md`가 이미 있으면(nextjs의 `@AGENTS.md` 한 줄) 덮지 말고 그 줄을 보존한 채 위에 쓴다.

- `stacks.kitRef` ← §2의 값
- `fullstack`이면 결과가 이렇게 나와야 한다. 다르면 판정을 다시 보고 보고한다:
  - `stacks.packs`: `[{"pack": "be/kotlin-spring", "root": "apps/api"}, {"pack": "fe/react-vite", "root": "apps/web"}]`
  - `verify`: 앱별 형태 `{"apps/api": {…}, "apps/web": {…}}` — 값은 §3에서 통과한 명령
  - CI: `ci.yml` 앱별 형태(앱별 잡 + paths 필터 + `ci-gate`)

## 5. 보고

만든 경로 · kit · ref · 첫 검증 결과(앱별이면 앱마다) · `harness-init`이 비워 둔 칸 · 지워도 되는 예시 파일 목록.

볼트 허브(지휘 자리의 프로젝트 노트)는 여기서 만들지 않는다. 마지막 줄에 「볼트 허브는 `/action project`」 한 줄을 안내한다.
