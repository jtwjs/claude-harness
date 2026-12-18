# Step 1: kits-import

## 읽어야 할 파일

- CLAUDE.md, docs/mrg-2026-12-18/{PRD,ARCHITECTURE,ADR}.md(결정 1 · 4 · 5), docs/mrg-2026-12-18/DESIGN-DOC.md 「10. 상세 설계」의 kit CI `kits.yml` · 테스트 표 줄, docs/mrg-2026-12-18/INVENTORY.md B4
- stack-kits 출발 커밋 `3d46034`(로컬 clone 경로는 검증 세션이 넘김 메시지로 준다): `README.md` · `.github/workflows/ci.yml` · `.github/dependabot.yml` · `react-vite/README.md:8`
- `hooks/test-map.tsv` 머리 주석 — 줄 꼴
- `hooks/tests/kits-layout.sh` — 이 step의 테스트(검증 세션이 커밋한다, 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-4의 레포 쪽(kit 4개가 `kits/` 아래에 있음) · AC-10(`kits/**`만 바꾸면 하네스 전체 테스트를 돌지 않음). kit CI · dependabot을 새 자리로 옮긴다
- 계약 kit 주소(`paths.json`)와 플러그인 템플릿의 kit 인용은 이 step에서 바꾸지 않는다(step 2)

## 작업

1. kit 복사(ADR-071 결정 1, 바이트 그대로)
   - `git -C <stack-kits clone> archive --prefix=kits/ 3d46034 fullstack kotlin-spring nextjs react-vite README.md`를 worktree 루트에 풀어 `kits/`를 만든다. 파일 399개다
   - `git -C <stack-kits clone> archive 3d46034 docs`를 worktree 루트에 풀어 `docs/bek-2026-12-10/`(4파일)를 만든다(설계 기록, 지휘 승인한 소유 경로 예외). 내용은 고치지 않는다
   - kit 파일은 아래 4 · 5의 README 두 곳 말고 고치지 않는다. `nextjs/app/layout.tsx`의 화면 제목 「stack-kits · nextjs」도 kit 내용이라 그대로 둔다
2. `.github/workflows/kits.yml` — stack-kits `.github/workflows/ci.yml`(3d46034)을 옮긴다
   - `name: kits`
   - 트리거는 아래 꼴 하나다(ADR-071 결정 5, 2026-12-19 고침):
     ```yaml
     on:
       push:
         branches: ["**"]
         paths: ["kits/**", ".github/workflows/kits.yml"]
     ```
   - 잡 6개(`kotlin-spring` · `nextjs` · `nextjs-e2e` · `fullstack-api` · `fullstack-web` · `react-vite`)와 `ci-gate`는 그대로 옮긴다. `working-directory` · `cache-dependency-path` · `package_json_file` · `node-version-file` 값 앞에 `kits/`를 붙인다
   - `kotlin-spring` 잡의 「same guards as fullstack/apps/api」 단계는 `working-directory: .`을 `working-directory: kits`로 바꾼다. `run` 본문의 경로는 그대로 둔다
   - 머리 주석에 한 줄을 더한다: 트리거에 PR 이벤트를 쓰지 않는 이유(로컬 검증 스크립트가 그 이벤트 이름이 든 워크플로가 있으면 `local-test`를 안 올린다, 하네스 레포 ADR-071 결정 5)
3. `.github/dependabot.yml` — stack-kits `.github/dependabot.yml`을 옮긴다. `directory` 다섯 개 앞에 `/kits`를 붙인다(`/kits/kotlin-spring` 꼴). `github-actions`는 `/` 그대로 둔다. 머리 주석은 그대로 둔다
4. `kits/README.md`
   - 제목 · 첫 단락: 이 폴더가 claude-harness 레포의 kit 폴더라는 것과 출발(「stack-kits 3d46034에서 복사, 옛 히스토리는 그 레포」) 한 줄
   - 「세 레포의 관계」: 그림의 「stack-kits 코드 뼈대(degit)」를 「`kits/<kit>` 코드 뼈대(degit)」로 바꾼다. 표에서 stack-kits 줄을 빼고, 「📍 지금 여기」는 「claude-harness 레포의 `kits/`」 한 줄로 표 아래에 둔다. claude-dotfiles 줄은 그대로 둔다(home PR 몫)
   - 「빠른 시작」: degit 줄을 `npx degit jtwjs/claude-harness/kits/kotlin-spring#kits-v0.7.0 my-api` 꼴로, 최신 태그 줄을 「`/claude-harness:project-new`가 고른다. 손으로는 `gh api repos/jtwjs/claude-harness/tags --jq '.[].name' | grep '^kits-v'`로 본다」 꼴로 바꾼다
   - 「관리자용」: 루트 CI를 `.github/workflows/kits.yml`의 `ci-gate`로, 태그를 `kits-vMAJOR.MINOR.PATCH`(kit 넷에 한 번, 하네스 레포 ADR-071 결정 4)로, 「claude-harness `templates/stacks/`」를 「`plugins/claude-harness/templates/stacks/`」로 바꾼다
   - 나머지 절(무엇이 들었나 · 어떻게 도나 · 원칙 · 안전장치)과 kit README 링크는 그대로 둔다
5. `kits/react-vite/README.md:8`: `npx degit jtwjs/stack-kits/react-vite#<태그> my-web` → `npx degit jtwjs/claude-harness/kits/react-vite#<태그> my-web`
6. `hooks/test-map.tsv`: 경로 줄 자리에 `kits/**	tests/kits-layout.sh` 한 줄을 더한다(탭 하나)
- CRITICAL: `kits.yml`에는 PR 이벤트 이름(`pull_` 로 시작하는 그 낱말)을 주석까지 어디에도 쓰지 않는다. 그 글자가 있으면 `plugins/claude-harness/scripts/local_verify.py`가 PR CI가 있다고 보고 모든 하네스 PR에서 `local-test`를 안 올린다
- CRITICAL: 레포에 사람 이름 · 홈 절대 경로를 쓰지 않는다(stack-kits clone 경로는 명령에만 쓰고 파일에 남기지 않는다)

## Acceptance Criteria

- `verify."$step".test` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: `kits-dirs-exact`(kit 아닌 폴더가 섞이거나 README가 없으면 실패)
  - 비정상 입력: 해당 없음: 입력을 받지 않는 배치 검사다
  - 실패 경로: `kits-yml-push-trigger`(PR 이벤트 글자가 있으면 local-test 조건이 깨진다)
  - 상태 전이: `kits-only-change-picks-kits-layout`(kits만 바꾼 변경 → kit 묶음 하나만, AC-10)
  - 동시성: 해당 없음: 파일 배치만 본다
- 본 동작: `kits-yml-jobs-per-kit` · `dependabot-dirs-under-kits` · `kits-readme-new-address`

## 검증 절차

1. 검증 세션이 판정 스크립트 둘을 돈다. 구현 세션은 테스트를 돌리지 않는다.
2. 아키텍처 대조 — `kits/` 파일 수 399, stack-kits 3d46034와 내용 비교(README 두 곳만 다름)는 검증 세션이 실제 환경 step에서 잰다.
3. 결과는 검증 세션이 `phases/mrgi-kits/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다.
- `plugins/claude-harness/paths.json` · 플러그인 템플릿은 이 step에서 고치지 않는다(step 2).
- stack-kits 레포에는 쓰지 않는다(읽기 · archive만).
