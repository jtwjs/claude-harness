# Step 2: kit-source

## 읽어야 할 파일

- CLAUDE.md, docs/mrg-2026-12-18/{PRD,ARCHITECTURE,ADR}.md, docs/mrg-2026-12-18/DESIGN-DOC.md 「10. 상세 설계」 `paths.json` 꼴 · 「읽는 쪽」 표 · ARCHITECTURE 「요청 하나 따라가기」
- `plugins/claude-harness/hooks/lib/paths.py` — step 1이 만든 읽는 함수(`get`). 이 step은 import 해서 쓴다. 고치지 않는다
- `plugins/claude-harness/skills/project-new/SKILL.md` — 고칠 파일(§1 · §2 · 머리 줄 · description)
- `plugins/claude-harness/templates/.claude/harness.json:10` · `plugins/claude-harness/templates/stacks/README.md:6` · `plugins/claude-harness/templates/stacks/fe/react-vite/pack.md:9` — kit 주소 예시 · 설명(B2)
- `README.md:69` — 스킬 표의 project-new 줄
- `hooks/tests/kit-source.sh` — 이 step의 테스트(검증 세션이 커밋한다, 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-4의 꼴(kit 폴더만 · 태그 접두만 고르기)을 지금 계약 값(stack-kits)으로 먼저 굳힌다. kit 주소를 스킬 · 템플릿에서 빼고 계약에서 읽는다(B1 · B2). 동작은 지금과 같다: project-new가 stack-kits를 그대로 받는다

## 작업

- 새 파일 `plugins/claude-harness/skills/project-new/scripts/kit_source.py` — 하위 명령 셋
  - `paths.py`는 이 파일 기준 `../../../hooks/lib/`를 `sys.path`에 넣고 import 한다(플러그인 안끼리라 괜찮다). 계약 파일 자리 환경 변수 `CLAUDE_HARNESS_PATHS`는 `paths.py`가 읽는다
  - `kits.repoPath`를 `/`로 나눠 앞 두 마디를 레포(`<owner>/<name>`), 나머지를 레포 안 폴더(없으면 빈 값)로 본다
  - `list`: `gh api repos/<레포>/contents/<폴더>`(폴더가 비면 `gh api repos/<레포>/contents`)를 부르고 stdout JSON 배열에서 `type`이 `dir`이고 이름이 `.`으로 시작하지 않는 것의 `name`을 한 줄에 하나씩, 받은 순서대로 낸다. 하나도 없으면 stderr 한 줄 · 종료 1
  - `tags`: `gh api --paginate repos/<레포>/tags --jq '.[].name'`를 부르고 줄마다 태그 이름으로 읽는다. `kits.tagPrefix`로 시작하고 접두 뒤가 `<정수>.<정수>.<정수>`인 것만 골라 버전 내림차순(숫자 비교)으로 한 줄에 하나씩 낸다. 하나도 없으면 stderr 한 줄(「접두 <접두>로 시작하는 태그가 없다. 브랜치 이름으로 대신하지 않는다」 꼴) · 종료 1
  - `ref <kit> <태그>`: `<kits.repoPath>/<kit>#<태그>` 한 줄. kit 이름이 `^[A-Za-z0-9][A-Za-z0-9._-]*$`가 아니면 종료 2. 태그가 `kits.tagPrefix`로 시작하지 않으면 stderr 한 줄 · 종료 1. 네트워크를 부르지 않는다
  - `gh`가 0이 아닌 종료로 끝나면 그 stderr 끝 줄을 붙여 stderr 한 줄 · 종료 1. `gh`를 못 찾아도 종료 1
  - 인자가 틀리면 쓰는 법 한 줄 · 종료 2
- `plugins/claude-harness/skills/project-new/SKILL.md`
  - §1 kit 목록 · 태그 줄의 `gh api repos/jtwjs/stack-kits/...` 명령을 `python3 "$(claude-harness root)/skills/project-new/scripts/kit_source.py" list` · `tags`로 바꾼다(첫 줄이 최신 태그)
  - §2 degit 줄은 `npx --yes degit "$(python3 "$(claude-harness root)/skills/project-new/scripts/kit_source.py" ref <kit> <ref>)" <대상 경로>` 꼴로, kitRef 설명은 「`ref` 출력 그대로」로 바꾼다
  - 머리 줄(「코드 뼈대는 `jtwjs/stack-kits`」)과 description의 `stack-kits`는 「kit 레포(주소는 플러그인 `paths.json`의 `kits.repoPath`)」 · 「kit 보일러플레이트」로 바꾼다
  - 같은 스킬의 다른 줄(§1 표 · §3 · §4 · §5)은 고치지 않는다
- 템플릿 셋(B2)과 `README.md:69`: `jtwjs/stack-kits` · 「stack-kits」 레포 주소 글자를 「kit 레포(주소는 플러그인 `paths.json`의 `kits.repoPath`)」 · 「kit」으로 바꾼다. `harness.json:10`의 kitRef 예시는 `"<kits.repoPath>/fullstack#<태그>"` 꼴로 쓴다. 「stack-kits 실측」처럼 측정 출처를 적은 다른 줄은 고치지 않는다
- CRITICAL: 플러그인 스크립트는 개발 쪽 파일을 불러오지 않는다(레포 `CLAUDE.md` 「구조」). 표준 라이브러리만 쓴다
- CRITICAL: 스킬 안에서 부르는 스크립트 경로는 `$(claude-harness root)/…` 꼴로 쓴다. `${CLAUDE_PLUGIN_ROOT}/…py`는 쓰지 않는다(하네스 레포 ADR-062, `hooks/tests/plugin-entry.sh` `entry_no_plugin_root_script_paths`가 본다). (2026-12-18 고침: 처음 판은 반대로 적었다 — 검증 세션 실수)
- CRITICAL: 플러그인 파일(스크립트 docstring · 스킬 글)에서 이 레포 ADR을 가리키면 「하네스 레포 ADR-071」 꼴로 쓴다(`hooks/tests/adr-prefix.sh` AC-1이 본다)

## Acceptance Criteria

- `verify."$step".test` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: `kit-source-tags-none-exit1` · `kit-source-list-root-dir`
  - 비정상 입력: `kit-source-ref-bad-kit-exit2` · `kit-source-ref-foreign-tag-exit1`
  - 실패 경로: `kit-source-gh-fail-exit1`
  - 상태 전이: `kit-source-list-subdir`(계약 kit 주소에 폴더가 붙은 꼴 — kits PR 뒤 꼴)
  - 동시성: 해당 없음: 읽기만 한다
- 본 동작: `kit-source-list-dirs` · `kit-source-tags-prefix-desc` · `kit-source-ref`
- 가린 샘플(가짜 `gh`가 돌려주는 꼴): contents → `[{"name":"nextjs","type":"dir"},{"name":".github","type":"dir"},{"name":"README.md","type":"file"}]`, tags(`--jq '.[].name'` 뒤) → `v0.6.0⏎v0.10.0⏎kits-v0.7.0⏎v1.2⏎`

## 검증 절차

1. 검증 세션이 판정 스크립트 둘을 돈다. 구현 세션은 테스트를 돌리지 않는다.
2. 아키텍처 대조 — 새 스크립트는 플러그인 안 `paths.py`만 import 한다. 스킬 글에 `jtwjs/stack-kits` 글자가 남지 않는다.
3. 결과는 검증 세션이 `phases/mrgi-paths/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다. 「옛 이름 grep 0」은 이 파일들과 `docs/changes/`를 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다.
- 이 step은 kit 주소 값을 바꾸지 않는다(`paths.json`은 stack-kits 값 그대로). 새 주소는 kits PR 몫이다.
