# 합치면 깨지는 곳 · 사본 조사 기록 (mrg)

> 2026-12-18 · 검증 세션(세션 하나 모드)이 코드에서 다시 셌다. 설계서: [DESIGN-DOC.md](DESIGN-DOC.md)
> 기준: claude-harness main fe60fe5 · claude-dotfiles main 2f1ec00 · stack-kits origin/main 3d46034(태그 최신 v0.6.0) · harness-studio main 274c6ba(빈 레포, README뿐)
> 이 레포는 공개 레포다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 회사 식별자 · 지식 저장소 이름을 쓰지 않는다. 비공개 환경 레포는 파일 이름만 적는다.

## 요약 (before 숫자)

| 묶음 | 지시문 목록 | 코드에서 다시 센 것 | 확신도 |
|---|---|---|---|
| 합치면 깨지는 곳(종류) | 7종 | 16종(아래 B1 ~ B16) | 확인함 |
| 지시문 목록에 있었지만 합쳐도 깨지지 않는 곳 | — | 2종(N1 · N2) | 확인함 |
| 지금 이미 깨져 있는 곳 | — | 1종(X1) | 확인함 |
| 같은 사실의 사본 | 5묶음 | 6묶음 · 24자리(아래 C1 ~ C6). 세 레포 안 16자리(C1 3 · C4 9 · C5 2 · C6 중 2) · 레포 밖 8자리(C2 4 · C3 정본 폴더 3 · C6 중 1) | 확인함 |

다른 점(지시문 → 코드):

- 「마켓플레이스 등록 주소」는 깨지지 않는다. 등록은 레포 이름(`jtwjs/claude-harness`)과 루트 `.claude-plugin/marketplace.json`만 보고, 둘 다 그대로다(N1)
- 「마켓플레이스 설치 경로를 박은 스크립트 셋」은 합쳐서 깨지지 않는다. 셋 중 하나(상태줄)는 합치기와 상관없이 이미 깨져 있다(X1). 하나(`harness-gaps.sh`)는 마켓플레이스가 아니라 플러그인 캐시 경로를 쓰고, 세 레포 어디에도 없다(N2)
- 「kit 버전 인용 9곳」은 9줄 8파일이다. 그중 v0.5.0이 8줄, v0.2.0이 1줄이다(B3)
- 지시문에 없던 것 9종을 더 찾았다: 비공개 목록 경로(B8) · seat 설치 줄과 sync 테스트 자리(B9) · dotfiles 프로젝트 설정(B10) · 테스트 표(B5) · 사람 이름(B13) · 용어집 충돌(B14) · 카드 거르기(B15) · 이미 만든 레포의 kitRef 실측(B16) · launchd 이름(B11)

## 깨지는 곳 (B)

| # | 무엇 | 자리 | 합치면 생기는 일 |
|---|---|---|---|
| B1 | project-new의 kit 목록 · 태그 · 받기 · kitRef 꼴 | `plugins/claude-harness/skills/project-new/SKILL.md:12` · `:13` · `:27` · `:31` (4자리) | 목록은 stack-kits 레포 최상위 폴더를 센다. 합친 뒤에는 `kits/` 아래를 세야 한다. 태그 목록에 kit 태그와 다른 태그가 섞일 수 있다 |
| B2 | kit 주소 예시 · 설명 | `plugins/claude-harness/templates/.claude/harness.json:10` · `plugins/claude-harness/templates/stacks/README.md:6` · `plugins/claude-harness/templates/stacks/fe/react-vite/pack.md:9` (3자리) | 새 레포에 옛 주소 예시가 깔린다 |
| B3 | 하네스 규칙 속 kit 버전 인용 | v0.5.0: `templates/stacks/fe/nextjs/rules/nextjs.md:12` · `:62` · `fe/react-vite/pack.md:13` · `fe/rules/e2e.md:61` · `fe/rules/fsd.md:65` · `fe/rules/hooks.md:65` · `fe/rules/react-components.md:72` · `fe/rules/testing-fe.md:81`. v0.2.0: `be/kotlin-spring/rules/spring-api.md:15` (9줄 8파일, 모두 `plugins/claude-harness/` 아래) | 최신은 v0.6.0이다. 합친 뒤 kit 태그 꼴이 바뀌면 인용이 없는 태그를 가리킨다 |
| B4 | kit CI | stack-kits `.github/workflows/ci.yml`(154줄, 잡 6개 + `ci-gate`, `working-directory`와 캐시 경로가 kit 폴더 이름) · `.github/dependabot.yml`(directory 6개) | 루트 `.github/`로 옮기면 경로가 모두 `kits/` 아래로 바뀐다. 하네스는 PR CI를 끈 레포다(ADR-034(PR · main push CI를 끄고 로컬 검증 체크를 올린다)) |
| B5 | 테스트 표 | `hooks/test-map.tsv`(home · kits 줄 없음. `.github/**`는 전부에 이어짐) | 표에 없는 파일이 바뀌면 `test.sh`가 전부 돈다. home · kits만 고친 PR도 하네스 전체 테스트를 돈다 |
| B6 | sync가 레포 전체를 받는 자리 | dotfiles `sync.sh:232-233`(`git pull --rebase --ff-only`) · `launchd/sync-auto.sh`(레포 = 스크립트 폴더의 위, `origin/main`과 HEAD 비교) | 받기는 지금 「레포 = dotfiles」를 전제한다. 개발 checkout에서 돌면 다른 브랜치 · 안 올린 변경 위에서 pull 한다. 하네스 main이 움직일 때마다 자동 받기가 돈다. 변경 검사(`sync.sh:226`)와 비밀값 검사(`sync.sh:219`)는 `REPO`가 sync.sh 폴더라 `home/`에 두면 범위가 `home/`로 좁아진다(확인함: `sync.sh:9`) |
| B7 | `.gitignore` 방식 충돌 | dotfiles 루트 `.gitignore`(허용 목록 `/*` + `!/<이름>`) · 하네스 루트 `.gitignore`(막는 목록) | 루트에 합치면 한쪽 방식이 다른 쪽 파일을 숨긴다. `home/.gitignore`로 두면 git이 폴더 단위로 읽어 충돌이 없다 |
| B8 | 비공개 목록 경로 `~/.config/claude-dotfiles/company-patterns` | `plugins/claude-harness/hooks/identifier-check.sh:4` · `:11` · `plugins/claude-harness/hooks/lib/identifier_check.py:87`(설명) · `hooks/tests/identifier-check.sh:174-175` · `README.md:98` · dotfiles `sync.sh:217` · dotfiles `README.md` 체크리스트 (7자리) | 사용자 결정은 레포 밖 `~/.config/claude-harness/`다. 폴더 이름이 옛 레포 이름에 묶여 있다 |
| B9 | seat 이전 뒤 남는 것 | dotfiles `sync.sh:47`(`CONFIG_FILES`가 `herdr/seat/seat.py`를 깐다) · `herdr/seat/test_sync_*.py` 5파일(sync.sh를 시험한다) · `herdr/seat/step_tests.py` · dotfiles `.claude/harness.json` `verify`(seat 테스트를 돈다) | seat를 harness-studio로 옮기면(2026-12-19 dotfiles/로 옮김, ADR-075) seat.py를 까는 쪽이 없어진다. sync 테스트가 seat 폴더에 있어 같이 딸려 간다 |
| B10 | dotfiles의 프로젝트 설정 | dotfiles `.claude/` 7파일(`harness.json` · `settings.json` · `README.md` · `observations.md` · `rules/` 2 · `references/` 1) · `CLAUDE.md` | `home/.claude/`에 두면 프로젝트 설정으로 읽히지 않을 수 있다(추정: 규칙 · 설정은 레포 루트 `.claude/`만 읽는다). 하네스 레포 하나에 `harness.json`이 둘이 된다 |
| B11 | 자동 받기 launchd | dotfiles `launchd/local.claude-dotfiles.sync.plist`(라벨이 옛 레포 이름, 경로 자리표시 `__REPO__/launchd/sync-auto.sh`) · 설치본 `~/Library/LaunchAgents/` | 합친 뒤 볼 경로와 라벨이 바뀐다. 옛 잡을 내리지 않으면 두 잡이 같은 `~/.claude`에 쓴다 |
| B12 | 점검 · 지휘 레포 목록 | `~/.claude/conductor.json` `repos`(5개, stack-kits · claude-dotfiles 포함) · `~/.claude/automation/repos.txt`(claude-dotfiles 포함) · 비공개 환경 레포 `portable/repos.tsv`(claude-dotfiles 2줄) · `portable/state/learn-repos.txt` | 보관한 레포를 계속 점검 · 지휘 대상으로 센다. `repos.tsv`의 clone 경로는 지금 쓰는 자리와 이미 다르다(확인함, 낡음) |
| B13 | 사람 이름 | home에 남을 파일 3개 · 14곳(`claude/CLAUDE.md` 1 · `claude/output-styles/` 말투 파일 12 · `herdr/config.toml` 1) + 말투 파일 이름 자체 | 이 레포 규칙은 커밋에 사람 이름을 넣지 않는다(`.claude/rules/non-obvious-patterns.md`). 식별자 검사 훅 목록에는 걸리지 않는다(확인함: 목록 2줄 중 0줄 일치). dotfiles 전체는 34파일 143곳이고, 나머지는 seat와 그 설계 기록이라 harness-studio로 간다(상태판은 2026-12-19 dotfiles/로 옮김, ADR-075) |
| B14 | 용어집 충돌 | dotfiles `docs/glossary.md` · 하네스 `docs/glossary.md` | 루트 `docs/`에 합치면 한 파일을 덮는다. `home/docs/`로 두면 충돌이 없다 |
| B15 | 학습 카드 거르기 | hfp 트랙의 `skipRepos`(레포 이름으로 거른다, 이번 main fe60fe5) | dotfiles 일은 지금 레포 이름으로 걸러진다. 합치면 home 일이 claude-harness 이름으로 나가 걸러지지 않는다 |
| B16 | 이미 만든 레포의 kitRef | 각 레포 `.claude/harness.json` `stacks.kitRef` | 이 맥의 하네스 레포 6개는 kitRef가 모두 비었다(확인함). 다른 맥 · 회사 레포는 모름. 옛 stack-kits를 보관만 하면 옛 kitRef는 계속 받아진다 |

## 깨지지 않는 곳 (N) · 이미 깨진 곳 (X)

| # | 무엇 | 자리 | 왜 |
|---|---|---|---|
| N1 | 마켓플레이스 등록 | dotfiles `claude/settings.json:31`(`repo: jtwjs/claude-harness`) · 하네스 `.claude-plugin/marketplace.json`(`source: ./plugins/claude-harness`) | 레포 이름 · 플러그인 폴더가 그대로다. 마켓플레이스 clone에 `home/` · `kits/`가 더 들어온다(stack-kits main 묶음 약 1.9MB, `git archive` 바이트 수) |
| N2 | 하네스 경로를 박은 스크립트 둘 | dotfiles `claude/bin/daily-hub:8`(마켓플레이스 clone의 `scripts/daily-hub/`) · `~/.claude/automation/harness-gaps.sh:8`(플러그인 캐시 경로, 세 레포 밖) | 둘 다 지금 파일이 있다(확인함). 경로 속 레포 구조가 그대로라 합쳐도 돈다 |
| X1 | 상태줄 트랙 요약 | dotfiles `claude/statusline-sdd.py:13-15` | 마켓플레이스 clone 아래 `skills/conductor/scripts/tracks_status.py` · `hooks/lib/conductor.py`를 본다. 플러그인이 `plugins/claude-harness/` 아래로 옮긴 뒤(2026-11-29) 두 파일이 그 자리에 없다(확인함: `ls`). 덮는 환경 변수 `CLAUDE_HARNESS_ROOT`도 비었다. 지휘 자리의 트랙 요약이 조용히 안 나온다(추정: 파일이 없으면 줄을 건너뛰게 짰다) |

## 사본 (C)

| # | 같은 사실 | 자리 | 수 |
|---|---|---|---|
| C1 | 「세 레포의 관계」 | dotfiles `README.md` 「세 레포의 관계」 · stack-kits `README.md` 「세 레포의 관계」 · 하네스 `README.md:155` 「함께 쓰는 레포」 | 3 |
| C2 | 점검 · 지휘 대상 레포 목록 | B12의 네 파일 | 4(지시문 3벌 + 학습 레포 목록) |
| C3 | launchd plist 정본 | dotfiles `launchd/` 1 · 비공개 환경 레포 `portable/automation/launchd/` 2 · 같은 레포 회사 폴더 `automation/launchd/` 2 | 정본 폴더 3 · 파일 5. 설치본은 `~/Library/LaunchAgents/`(세지 않음) |
| C4 | kit 버전 인용 | B3 | 9 |
| C5 | dotfiles README의 플러그인 설명 | dotfiles `README.md:16` · `:45` | 2 |
| C6 | 하네스가 어디 깔렸나 | dotfiles `claude/statusline-sdd.py:13` · `claude/bin/daily-hub:8` · `~/.claude/automation/harness-gaps.sh:8` | 3 |

합계 24자리. 세 레포 안 16자리 · 레포 밖(지휘 설정 · 자동화 폴더 · 비공개 환경 레포) 8자리.

## 그 밖에 확인한 것

- 하네스 레포에는 git 태그가 없다(로컬 0개 · 원격 `ls-remote` 0개, 확인함). stack-kits 태그는 v0.2.1 ~ v0.6.0이다
- stack-kits CI는 ubuntu 러너만 쓴다(확인함: `runs-on: ubuntu-latest`). ADR-034가 PR CI를 끈 이유는 macOS 러너 부족이었다
- stack-kits main 보호가 안 걸려 있다(확인함: `ci.yml` 머리 주석). 하네스 · dotfiles main도 보호가 없다(확인함: `gh api .../protection` 404)
- 이 맥의 Node는 v18.20.7이다(확인함). degit은 돌지만 경고가 난다(지휘가 넘긴 사실)
- `git filter-repo`는 이 맥에 없다(확인함)
- dotfiles 커밋 74개 · stack-kits main 커밋 26개 · 하네스 main 커밋 394개(확인함, `rev-list --count`)
- dotfiles는 PR로 머지한다(확인함: 최근 15개 커밋 제목에 PR 번호)
- `jtwjs-local` 마켓플레이스는 `directory` 방식이고 sync가 옮기지 않는다(지휘가 넘긴 사실, 이 트랙 범위 밖)
