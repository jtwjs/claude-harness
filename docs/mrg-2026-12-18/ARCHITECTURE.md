# ARCHITECTURE — mrg (세 레포 합치기: home · kits)

> 원문은 같은 폴더 `DESIGN-DOC.md`다. 줄 끝 `(← 칸 이름)`은 설계서 출처다. `(← 검증 세션)`은 설계서에 없는 줄이다.
> 깨지는 곳 · 사본 번호(B · N · X · C)는 `INVENTORY.md`다.

## 개요

레포 하나에 세 갈래가 산다: 플러그인(`plugins/claude-harness/`) · 이 맥 설정(`home/`) · 코드 뼈대(`kits/`). 개발 쪽(`hooks/` · `scripts/` · `docs/`)은 그대로다. 갈래 사이에 박혀 있던 경로는 계약 파일 둘에서 읽는다: 공개 값은 플러그인 안 `paths.json`, 이 맥 값은 레포 밖 `~/.config/claude-harness/machine.json` (← 전체 구조)

## 계층 배치

```mermaid
flowchart TB
  subgraph R[claude-harness 레포]
    P[plugins/claude-harness<br/>★ paths.json · ★ hooks/lib/paths.py]
    H[★ home/<br/>sync.sh · claude/ · launchd/ · tests/]
    K[★ kits/<br/>kit 4개]
    D[hooks/ · scripts/ · docs/<br/>개발 쪽]
    G[★ .github/workflows/kits.yml]
  end
  M[(★ ~/.config/claude-harness/<br/>machine.json · company-patterns)]
  ST[★ harness-studio<br/>seat]
  D -->|읽고 실행| P
  H -->|paths.py 실행| P
  G -->|kits/** 만| K
  P -->|읽음| M
  H -->|읽고 씀| M
```
상태판은 2026-12-19 dotfiles/로 옮겼다(ADR-075).

★ = 이번에 생기거나 바뀌는 칸 (← 전체 구조)

## 데이터 흐름

```mermaid
flowchart LR
  PJ[paths.json] --> PP[paths.py get · machine · private-list]
  MJ[(machine.json)] --> PP
  PP --> KS[project-new kit_source.py]
  PP --> IC[식별자 검사 훅]
  PP --> SY[home/sync.sh]
  MJ --> SL[상태줄 · daily-hub<br/>설치본]
  SL -->|syncCheckout의 marketplace.json source| PL[플러그인 폴더]
  KS -->|gh api · degit| GH[(GitHub<br/>kits.repoPath)]
```

- 플러그인 안 읽는 쪽(project-new · 식별자 검사)은 `paths.py`를 부르거나 import 한다 (← 상세 설계)
- 설치본 쪽(상태줄 · daily-hub)은 플러그인 위치를 모른다. `machine.json`의 `syncCheckout`을 닻으로 삼고, 그 clone의 `.claude-plugin/marketplace.json`에서 플러그인 `claude-harness`의 `source`로 플러그인 폴더를 찾는다. 플러그인 폴더 글자(`plugins/claude-harness`)를 박지 않는다(X1의 원인이 그 글자였다) (← 검증 세션)
- `home/sync.sh`는 같은 레포의 `plugins/claude-harness/hooks/lib/paths.py`를 실행한다. 개발 쪽 → 플러그인 방향이라 레포 `CLAUDE.md` 「구조」 의존 방향에 맞다 (← 검증 세션)

## 경계 · 의존 방향

- 플러그인 훅 · 스크립트는 `home/` · `kits/` · 개발 쪽 파일을 불러오지 않는다. 설치본 캐시에는 `plugins/claude-harness/`만 들어간다 (← 맥락)
- `home/` · 개발 쪽은 플러그인 파일을 읽고 실행해도 된다 (← 검증 세션)
- `kits/`는 아무것도 불러오지 않는다. kit은 degit으로 새 레포에 복사되어 혼자 돈다 (← 검증 세션)
- 이 맥 값(받기 clone 경로 · 지식 저장소 경로 · 비공개 목록)은 레포에 쓰지 않는다. 레포 밖 `~/.config/claude-harness/`에만 있다 (← 제약)

## 상태 관리 규약

- `paths.json`은 플러그인 릴리스로만 바뀐다. 읽는 쪽은 캐시하지 않고 부를 때마다 읽는다 (← 검증 세션)
- `machine.json`은 `home/sync.sh --first`만 만든다. 다른 읽는 쪽은 쓰지 않는다. 없으면 `paths.json` `machineDefaults`의 값을 돌려준다(AC-2) (← 상황별 동작)
- 비공개 목록은 새 폴더(`~/.config/claude-harness/company-patterns`)를 먼저 읽고, 없으면 옛 폴더를 읽고 옮기라는 안내 한 줄을 낸다. 옛 폴더 읽기는 사본 정리 PR에서 걷는다 (← 상황별 동작)

## 불변 규칙

- 레포 이름 · 플러그인 폴더 이름은 그대로다. 마켓플레이스 등록(`.claude-plugin/marketplace.json` `source`)은 바꾸지 않는다 (← 제약 · N1)
- 공개 파일에 이 맥 경로 · 사람 이름 · 회사 식별자를 쓰지 않는다 (← 제약)
- 받기 clone은 main이고 깨끗할 때만 pull 한다. 아니면 pull 하지 않고 종료 1 (← 상황별 동작)
- 옛 kitRef(`jtwjs/stack-kits/...`)가 있는 레포는 손대지 않는다. 보관 레포에서 그대로 받아진다 (← 상황별 동작)
- 옛 clone · 옛 plist는 사본 정리 PR 전까지 지우지 않는다(맥 전환 되돌리기 길) (← 상황별 동작)

## 코드 지도

| PR | 파일 | 이번에 하는 일 | 출처 |
|---|---|---|---|
| 경로 계약 | `plugins/claude-harness/paths.json` | 공개 계약. kit 주소는 아직 stack-kits 값 | 상세 설계 |
| 경로 계약 | `plugins/claude-harness/hooks/lib/paths.py` | `get <키>` · `machine <키>` · `private-list` CLI와 같은 이름의 함수 | 상세 설계 |
| 경로 계약 | `plugins/claude-harness/skills/project-new/scripts/kit_source.py` · `SKILL.md` | kit 목록 · 태그 · ref를 계약에서 읽는다(B1) | 상세 설계 · 검증 세션 |
| 경로 계약 | `templates/.claude/harness.json` · `templates/stacks/README.md` · `templates/stacks/fe/react-vite/pack.md` | kit 주소 예시를 계약 가리킴으로(B2) | 상세 설계 |
| 경로 계약 | `hooks/identifier-check.sh` · `hooks/lib/identifier_check.py` · `README.md` · `docs/glossary.md` | 비공개 목록 자리를 계약에서(B8) | 상세 설계 |
| kits | `kits/**` | stack-kits main 출발 커밋을 복사 | 상세 설계 |
| kits | `.github/workflows/kits.yml` · `.github/dependabot.yml` | `kits/**` 경로 필터 kit CI(B4) | 고른 안과 버린 안 |
| kits | `hooks/test-map.tsv` · `hooks/tests/kits-layout.sh` | `kits/**` 줄과 그 묶음(B5, AC-10) | 상세 설계 · 검증 세션 |
| kits | `paths.json` · `templates/stacks/**` 규칙 9줄 | kit 주소를 새 값으로 · 버전 인용을 `kits/<kit>/<파일>` 경로 인용으로(B3) | 상세 설계 |
| seat 이전 | harness-studio `seat/`(2026-12-19 dotfiles/로 옮김, ADR-075) · `docs/` · `install.sh` | seat.py · seat 테스트 · seat 설계 기록 · 설치 스크립트 | 상세 설계 |
| seat 이전 | claude-dotfiles `herdr/seat/` · `tests/` · `sync.sh` · `.claude/harness.json` | seat를 지우고 sync 테스트 5파일을 `tests/`로, `CONFIG_FILES`에서 seat 줄을 뺀다(B9) | 상세 설계 |
| home | `home/**` | dotfiles main 출발 커밋(seat 이전 뒤)을 복사 · `home/.gitignore` 허용 목록(B7) · `home/docs/`(B14) | 상세 설계 |
| home | `home/sync.sh` · `home/launchd/*` | 받기 clone · main · 깨끗함 확인(B6) · 계약에서 목록 경로 · `cleanupPeriodDays` · launchd 라벨(B11) | 상세 설계 |
| home | `home/claude/statusline-sdd.py` · `home/claude/bin/daily-hub` | `machine.json`을 닻으로 플러그인 폴더를 찾는다(X1 · C6) | 상세 설계 |
| home | `.claude/rules/home-*.md` · `home/CLAUDE.md` | dotfiles 규칙을 루트로 옮기고 `paths:`를 `home/**`로(B10, 열린 질문 7) | 열린 질문 |
| home | `hooks/test-map.tsv` · `hooks/tests/home.sh` | `home/**` 줄과 home 테스트 묶음(B5, AC-11) | 상세 설계 · 검증 세션 |
| 사본 정리 | 루트 `README.md` · 옛 README 둘 | 「세 레포의 관계」를 루트 README 한 곳으로(C1 · C5) | 상세 설계 |
| 사본 정리 | `paths.py` · 식별자 검사 · `home/sync.sh` | 옛 비공개 폴더 읽기를 걷는다 | 상세 설계 |

## 요청 하나 따라가기

`/project-new`로 fullstack kit을 받는 길이다(kits PR 뒤) (← 상황별 동작)

1. 에이전트가 `python3 "$(claude-harness root)/skills/project-new/scripts/kit_source.py" list`를 부른다
2. `kit_source.py`가 `paths.py`로 `kits.repoPath`(`jtwjs/claude-harness/kits`)를 읽고, 앞 두 마디(레포)와 나머지(폴더)로 나눠 `gh api repos/jtwjs/claude-harness/contents/kits`를 부른다 → kit 폴더 4개
3. `kit_source.py tags`가 `gh api repos/jtwjs/claude-harness/tags`에서 `kits.tagPrefix`(`kits-v`)로 시작하는 태그만 버전 내림차순으로 낸다 → `kits-v0.7.0`
4. `kit_source.py ref fullstack kits-v0.7.0` → `jtwjs/claude-harness/kits/fullstack#kits-v0.7.0`. 에이전트가 이 값으로 degit 하고 `stacks.kitRef`에 남긴다

## 테스트 전략

- 계약 · 읽는 함수: 임시 폴더에 `paths.json` · `machine.json`을 두고 CLI를 부른다(AC-1 · AC-2) (← 테스트 계획)
- project-new: `PATH` 앞에 가짜 `gh`를 두고 정해 둔 JSON을 돌려준다. 네트워크를 쓰지 않는다(AC-4) (← 검증 세션)
- 식별자 검사: 지금 `hooks/tests/identifier-check.sh`의 임시 HOME 꼴에 옛 폴더만 있는 경우를 더한다(AC-3) (← 테스트 계획)
- home: 지금 dotfiles 테스트 꼴(sync.sh 블록을 떼어 임시 HOME · 임시 git 레포에서 돈다)을 `home/tests/`로 옮기고, `hooks/tests/home.sh`가 부른다(AC-5 ~ AC-9) (← 검증 세션)
- 테스트 고르기: `hooks/tests/test-pick.sh` 꼴로 `kits/**` · `home/**`만 바꾼 브랜치를 만들어 `test_pick.py` 결과를 본다(AC-10 · AC-11) (← 테스트 계획)
- 사본 수: PR 본문에 `grep` 명령과 숫자를 적고 사람이 본다(AC-12 👤) (← 테스트 계획)
- 실제 환경: PR마다 리뷰 앞 마지막 step에서 진짜 `gh` · degit · 훅 입력으로 한 번 돌린다 (← 검증 세션)

## 배포와 롤백

- 경로 계약 · kits PR: 머지하면 플러그인 릴리스로 퍼진다. 되돌리기는 되돌림 PR 하나 (← 배포와 롤백)
- seat 이전: harness-studio(상태판은 2026-12-19 dotfiles/로 옮김, ADR-075) · dotfiles PR 각각 되돌림 PR 하나. 이 맥에 깔린 seat.py는 같은 파일이라 그대로 돈다 (← 검증 세션)
- home PR: 맥 전환 전까지 옛 dotfiles 잡이 그대로 돈다. 되돌리기는 되돌림 PR 하나 (← 배포와 롤백)
- 맥 전환: 옛 plist를 다시 올리면 되돌린다. 보관 레포는 GitHub에서 보관을 풀 수 있다 (← 배포와 롤백)

## ADR 문턱을 넘지 않은 결정

- `paths.json`에는 읽는 쪽이 있는 키만 둔다: `kits.repoPath` · `kits.tagPrefix` · `local.*` · `machineDefaults`. 설계서 초안의 `repo` · `marketplace` · `layout` · `kits.legacyRepo`는 읽는 쪽이 없어 뺀다. 플러그인 위치는 마켓플레이스 파일 `source`가 이미 정본이다. 주체: 검증 세션 (← 검증 세션)
- 설치본(상태줄 · daily-hub)은 `machine.json`이 없으면 기본 경로로 물러서지 않는다. 상태줄은 트랙 줄을 건너뛰고, daily-hub는 「`home/sync.sh --first`를 먼저」를 알리고 종료 1. 물러설 경로를 박으면 C6 사본이 남는다. 두 파일은 `--first`가 `machine.json`과 같이 깔아서, 깔린 맥에는 늘 `machine.json`이 있다. 주체: 검증 세션 (← 검증 세션)
- project-new의 kit 목록 · 태그 고르기는 스크립트(`kit_source.py`)로 한다. 스킬 글의 `gh api` 줄로는 AC-4를 테스트할 수 없다. 주체: 검증 세션 (← 검증 세션)
- 식별자 검사 훅은 목록 자리를 계약 함수(`paths.py private-list`)로 푼다. 목록이 없는 맥도 Bash 호출마다 python을 한 번 띄운다(실측: 10회 0.25초, 2026-12-18 이 맥). 버린 안: 셸에 경로 글자를 두고 테스트로 계약과 맞추기(사본이 하나 남는다). 주체: 검증 세션 (← 검증 세션)

## phase 나눔

- phase 다섯, PR 하나에 phase 하나: `mrgi-paths`(경로 계약) → `mrgi-kits`(kits, after paths) · `mrgi-seat`(seat 이전, after paths) → `mrgi-home`(home, after kits · seat) → 맥 전환(사람) → `mrgi-copies`(사본 정리, after home) (← 전체 구조)
- 구현 세션은 phase마다 하나다. `mrgi-kits`와 `mrgi-seat`는 바꾸는 레포가 달라 동시에 돌 수 있다. 다만 `mrgi-seat`는 열린 질문 9의 답을 받은 뒤 연다 (← 검증 세션)
- 뒤 phase의 step 파일은 앞 PR이 머지된 main 위에서 쓴다. 앞 PR이 경로를 바꾸므로, 미리 쓰면 「읽어야 할 파일」이 낡는다 (← 검증 세션)
