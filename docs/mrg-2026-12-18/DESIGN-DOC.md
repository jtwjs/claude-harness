# 세 레포 합치기(home · kits) 설계 문서 (mrg)

> 트랙 `mrg` · 시작점 main fe60fe5(0.83.0) · 2026-12-18 · 쓴 쪽: 세션 하나 모드(지휘가 연 트랙). 상태: 최종본(2판). 「정할 것」 0개 — 1 ~ 6 · 8은 사용자(AI 추천 수용, 2026-12-18), 지휘 경유. 7은 지휘(2026-12-18, A). 결정 기록 번호: ADR-071(지휘 발급 2026-12-18).
> 구현 트랙 `mrgi`(나눔 모드 검증 세션, 2026-12-18): 세 장 · 「아주 자세히」 세 칸을 채웠다. 9번 표에 9를 더했고 지휘가 A로 답했다(2026-12-18). 「정할 것」 0개.
> 갱신(2026-12-19, 사용자): 합친 dotfiles 폴더 이름은 `home/`이 아니라 `dotfiles/`다. 이 글의 `home/…`은 `dotfiles/…`로, 라벨 `local.claude-harness.home-sync`는 `local.claude-harness.dotfiles-sync`로 읽는다(ADR-071 갱신 줄).
> 갱신(2026-12-19, PR-4 구현): `dotfiles/sync.sh --first`도 main · 깨끗함을 먼저 보고 `machine.json`을 쓴다(아래 「앞머리 확인 순서」 2와 4의 순서가 바뀜 — 개발 checkout에서 잘못 불러도 아무것도 안 남게, 지휘 경유 검증 세션 판단). `daily-hub.json`의 지식 저장소 경로는 이번에 그대로 둔다(후속).
> 갱신(2026-12-19, PR-5): 다른 맥이 없어(사용자) 옛 비공개 폴더 읽기와 dotfiles README 「맥 전환」 · 「되돌리기」 절을 걷었다(0.87.1). 옛 사본 넷(옛 clone 둘 · 옛 plist · 옛 비공개 폴더)은 지휘가 치웠다. 레포 안 세 레포 관계 설명은 3자리 → 1자리.
> 같은 이름 `mrg`의 2026-12-06 폴더는 머지 가드 트랙이다. 이 폴더와 상관없다.
>
> 이 레포는 공개 레포다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 회사 식별자 · 지식 저장소 이름을 쓰지 않는다. 사용자는 「사용자」로 쓴다.
> 깨지는 곳 · 사본의 자리 전부는 [INVENTORY.md](INVENTORY.md)에 있다. 이 설계서는 번호(B · N · X · C)로 가리킨다.

## 가설

- 가설: claude-dotfiles를 `home/`, stack-kits를 `kits/`로 claude-harness에 합치고 레포 · 설치 경로를 계약 파일 한 곳에서 읽게 하면, 세 레포 안의 같은 사실 사본이 16자리에서 1자리로 준다(레포 밖 비공개 환경 쪽 8자리는 이 숫자에 넣지 않는다)
- 재는 법: [INVENTORY.md](INVENTORY.md) 「사본」 표를 구현 마지막 PR 뒤 같은 방법(`grep`)으로 다시 센다. before: 세 레포 안 16자리 · 레포 밖 8자리(2026-12-18). 미측정: after / 사본 정리 PR 머지 날
- 틀린 신호: 합친 뒤 한 달 안에 「한쪽만 고쳐 어긋난」 일이 다시 나온다(예: X1처럼 구조를 옮겼는데 다른 폴더 스크립트가 옛 경로를 본다)

## 간단히

### 1. 한 줄 요약

정했다: 세 레포를 한 레포에 합치되 히스토리는 옮기지 않고 복사로 가져오고, 자동 받기는 개발 checkout과 따로 둔 받기 전용 clone에서 돌리고, 레포 · 설치 경로는 플러그인 안 계약 파일 하나에서 읽게 한다. 구현은 PR 다섯 개와 맥 전환 한 번으로 나눈다.

### 2. 문제

- 플러그인을 `plugins/claude-harness/` 아래로 옮긴 날(2026-11-29) 뒤로, 지휘 자리 상태줄의 트랙 요약이 조용히 안 나온다. 상태줄 스크립트는 dotfiles 레포에 있고, 옛 플러그인 경로를 박아 두었다(X1). 하네스 레포에서 구조를 바꾼 사람은 다른 레포의 그 줄을 볼 길이 없었다
- 하네스 규칙은 kit 버전을 v0.5.0으로 인용한다. kit 레포는 이미 v0.6.0이다(B3). kit을 고친 PR과 규칙을 고친 PR이 다른 레포라 같이 움직이지 않는다
- 「세 레포의 관계」 설명이 세 README에 따로 있고, 점검 대상 레포 목록도 네 벌이다(C1 · C2). 하나를 고치면 나머지는 낡는다

### 맥락

넘겨받은 사실(지휘가 고름, 2026-12-18):

- 사용자 목표: 블랙박스 없이 자기 환경을 알아보고 고치는 루프. 첫 걸음으로 늘 같은 사실을 주고받는 세 레포를 한 레포에 모아 그 사실이 한 곳에 있게 한다
- 사용자 결정(다시 묻지 않는다): dotfiles → `home/`, stack-kits → `kits/` · 레포 이름과 플러그인 폴더는 그대로 · dotfiles `herdr/seat/`는 harness-studio로(2026-12-19 dotfiles/로 옮김, ADR-075) · 옛 두 레포는 지우지 않고 보관 · `cleanupPeriodDays` 90을 sync 대상 키에 넣는다 · 비공개 값은 레포 밖 `~/.config/claude-harness/`
- 경계(사용자 결정): claude-harness는 규칙 · 플러그인 · 전역 설정 정본 · kits · 기록만 남기는 훅. harness-studio는 세기 · 화면 · 칸 도구(상태판은 2026-12-19 dotfiles/로 옮김, ADR-075)
- degit 하위 폴더 받기는 여러 단 경로에서 된다. 이 맥 Node 18이라 경고가 난다
- `jtwjs-local` 마켓플레이스는 sync가 옮기지 않는다(새 맥에서 깨질 수 있음, 추정). 이 트랙 범위 밖
- dotfiles 자동 받기(15분마다 `sync.sh --yes`)가 오늘 들어갔다

코드에서 확인한 사실(파일:줄은 [INVENTORY.md](INVENTORY.md)):

- 합치면 깨지는 곳은 16종이다. 지시문 목록 7종에서 9종이 늘었다. 지시문의 「마켓플레이스 등록 주소」 · 「설치 경로를 박은 스크립트 셋」은 합쳐서 깨지지 않는다(N1 · N2). 셋 중 상태줄은 이미 깨져 있다(X1). 확인함
- 사본은 6묶음 24자리다. 확인함(launchd 정본 폴더 수는 비공개 레포 파일 이름으로 셈)
- 마켓플레이스 등록은 레포 이름과 루트 `.claude-plugin/marketplace.json`만 본다. 플러그인은 그 파일의 `source: ./plugins/claude-harness`에서 캐시로 복사된다. 확인함
- 설치된 플러그인 캐시에는 `plugins/claude-harness/`만 들어간다. 그래서 플러그인 훅 · 스킬은 레포 루트 파일을 못 읽는다(레포 `CLAUDE.md` 「구조」 의존 방향). 확인함
- sync.sh는 `REPO`를 자기 폴더로 잡는다(`sync.sh:9`). `home/sync.sh`로 두면 변경 검사 · 비밀값 검사는 `home/`만 본다. pull은 레포 전체에 걸린다. 확인함
- 하네스 머지 가드는 squash만 바른 꼴로 받는다(ADR-042(트랙 쪽 머지 가드는 확인 창 대신 거절하고 squash를 바른 꼴로 본다) D3). 히스토리를 살리는 머지 커밋은 가드를 지나지 못한다. 확인함
- 하네스 레포에는 git 태그가 0개다. kit 태그와 지금은 부딪히지 않는다. 확인함
- 이 맥의 하네스 레포 6개는 kitRef가 모두 비었다. 확인함. 다른 맥은 모름
- stack-kits CI는 ubuntu 러너만 쓴다. ADR-034가 PR CI를 끈 이유(macOS 러너 부족)와 다르다. 확인함

### 3. 전체 구조

합친 뒤 모습:

```mermaid
flowchart TB
  subgraph R["claude-harness 레포 (이름 그대로)"]
    P["plugins/claude-harness/<br/>플러그인 + paths.json(공개 계약)"]
    H["home/ (옛 dotfiles)<br/>sync.sh · claude/ · launchd/"]
    K["kits/ (옛 stack-kits)<br/>kotlin-spring · nextjs · fullstack · react-vite"]
    D["scripts/ · hooks/ · docs/ (개발 쪽)"]
  end
  M["~/.config/claude-harness/<br/>machine.json(이 맥 값) · company-patterns"]
  S["받기 전용 clone<br/>(main 고정, 자동 받기가 돈다)"]
  C["~/.claude/ (설치본)"]
  ST["harness-studio<br/>seat.py · 칸 도구"]
  NEW["새 프로젝트 레포"]
  S -- "home/sync.sh" --> C
  S -- "경로 기록" --> M
  C -- "상태줄 · daily-hub가 읽음" --> M
  P -- "project-new: degit kits/&lt;kit&gt;#kits-vX.Y.Z" --> NEW
  P -. "identifier-check가 읽음" .-> M
  ST -. "따로 설치" .-> C
```
상태판은 2026-12-19 dotfiles/로 옮겼다(ADR-075).

옮기는 순서:

```mermaid
flowchart LR
  A["PR-1 경로 계약<br/>(동작 같음)"] --> B["PR-2 kits/ 들이기<br/>+ kit CI · 태그"]
  A --> E["PR-3 seat 이전<br/>(harness-studio · dotfiles)"]
  E --> F["PR-4 home/ 들이기<br/>+ sync 고침"]
  B --> F
  F --> G["맥 전환<br/>(사람, 맥마다)"]
  G --> H["PR-5 사본 정리<br/>+ 옛 길 걷기"]
```
상태판은 2026-12-19 dotfiles/로 옮겼다(ADR-075).

### 4. 고른 안과 버린 안

| 주제 이름 | 고른 안 | 버린 안 | 이유 한 줄 | 결정 주체 |
|---|---|---|---|---|
| `merge-history` | 복사로 가져오고, 옛 레포는 보관 + 출발 커밋을 README에 적는다 | 경로를 바꾼 히스토리를 머지 커밋으로 들인다 | 머지 가드가 squash만 받고, 옛 히스토리는 보관 레포에서 계속 읽힌다 | 사용자(AI 추천 수용, 2026-12-18) |
| `sync-checkout` | 받기 전용 clone(main 고정) | 개발 checkout에서 받기 · 마켓플레이스 clone에서 받기 | 자동 받기가 개발 중인 브랜치 · 안 올린 변경 위에서 pull 하지 않는다 | 사용자(AI 추천 수용, 2026-12-18) |
| `path-contract` | 플러그인 안 `paths.json`(공개 계약) + 레포 밖 `machine.json`(이 맥 값) | settings.json 환경 변수 · 레포 루트 파일 | 설치된 플러그인이 읽을 수 있는 자리는 플러그인 폴더뿐이다 | 사용자(AI 추천 수용, 2026-12-18) |
| `kit-tag` | kit 전체에 태그 하나 `kits-vX.Y.Z`(v0.7.0부터) | kit마다 태그 · 플러그인 버전에 묶기 | 지금처럼 kit 넷이 한 번에 움직이고, 플러그인 릴리스와 섞이지 않는다 | 사용자(AI 추천 수용, 2026-12-18) |
| `kit-ci` | `kits/**` 경로 필터 워크플로(ubuntu)를 `kits/**`를 바꾼 브랜치 push(main 포함)에 돌린다. 체크는 kits 변경이 든 push의 머리 커밋에 붙는다 — 그 뒤 kits 변경 없는 push로 PR 머리가 바뀌면 없다(트리거 꼴은 지휘 판정, 2026-12-19, ADR-071 결정 5) | 로컬 검증에 kit 검증 넣기 · 수동 발동만 | kit은 「스스로 초록」이 정본 조건이고(`docs/design-notes.md:64`), Gradle · Testcontainers를 맥에서 매번 돌리기 무겁다 | 사용자(AI 추천 수용, 2026-12-18) |

그 밖의 결정: home 본문의 사람 이름은 「사용자」로 바꾸고 말투 파일 이름은 둔다(9번 표 6, 사용자(AI 추천 수용, 2026-12-18)) · dotfiles 규칙은 루트 `.claude/rules/`에 `paths: home/**`로(9번 표 7, 지휘) · `home/` 경로 작업의 학습 카드는 거른다(9번 표 8, 사용자(AI 추천 수용, 2026-12-18), 후속 트랙). · harness-studio로 옮기는 seat(상태판은 2026-12-19 dotfiles/로 옮김, ADR-075) 코드 · 기록의 사람 이름은 「사용자」로(9번 표 9, 사용자(결정 6 적용, 지휘 판정, 2026-12-18))

### 5. 트레이드오프

- 복사로 가져오면: 머지 가드 · squash 흐름을 그대로 쓴다. 대신 `home/` · `kits/` 파일의 `git blame`은 합친 커밋에서 멈춘다. 그 전 이유는 보관 레포에서 찾아야 한다
- 받기 전용 clone을 두면: 개발과 받기가 서로 안 건드린다. 대신 같은 레포 clone이 맥에 둘이 되고, 이 맥 설정을 레포로 내보낸 변경은 그 clone에서 브랜치 · PR로 올려야 한다(지금 dotfiles도 PR로 올린다)
- 계약 파일을 둘로 나누면: 공개 레포에 이 맥 경로가 들어가지 않는다. 대신 읽는 쪽이 파일 둘을 합쳐 읽는 함수 하나가 생긴다
- kit 태그를 하나로 묶으면: 고정 ref 꼴이 단순하다. 대신 kit 하나만 고쳐도 네 kit 모두 새 태그를 받는다(지금 stack-kits와 같다)
- kit CI를 다시 켜면: kit PR에 기계 신호가 생긴다. 대신 ADR-034의 「PR CI 없음」에 예외가 하나 생긴다(`kits/**`만)

### 우리 칸

- 제약
  - 레포 이름 `claude-harness`와 플러그인 폴더 `plugins/claude-harness`는 그대로다(사용자 결정)
  - 옛 dotfiles · stack-kits 레포는 지우지 않고 보관한다(사용자 결정)
  - 비공개 값은 레포 밖 `~/.config/claude-harness/`(사용자 결정)
  - 플러그인 훅 · 스크립트는 개발 쪽 파일을 불러오지 않는다(레포 `CLAUDE.md` 「구조」)
  - 이번 트랙은 설계서까지. 구현은 hfp 머지 뒤 지휘가 따로 연다
- 가정
  - 레포 루트가 아닌 `home/.claude/`의 규칙 · 설정은 프로젝트 설정으로 읽히지 않는다. 확인 방법: 구현 PR-4 전에 임시 레포에서 `home/.claude/rules/x.md`가 실리는지 본다
  - Claude Code는 마켓플레이스 clone을 레포 전체로 받는다. `home/` · `kits/`가 더해져도 설치 · 갱신이 그대로 돈다. 확인 방법: PR-2 머지 뒤 `claude plugin marketplace update`와 캐시 버전을 본다
  - degit은 `jtwjs/claude-harness/kits/<kit>#kits-vX.Y.Z`를 받는다(지휘가 넘긴 사실: 여러 단 경로 받기는 됨). 태그 이름에 `-`가 든 꼴은 아직 받아 보지 않았다. 확인 방법: PR-2에서 임시 태그로 한 번 받는다
  - 다른 맥 · 회사 레포에 옛 kitRef가 있어도, 보관 레포는 읽기가 되어 옛 kitRef로 계속 받아진다
- 비기능 수치
  - 맥 전환 중 자동 받기가 멈추는 시간: 한 맥에 15분 주기 1회 이하(가정: 옛 잡을 내리고 새 잡을 올리는 사이)
  - home · kits만 고친 PR의 로컬 검증 시간: 하네스 전체 테스트를 돌지 않는다(B5 고친 뒤). 미측정: 지금 전체 테스트 시간 / PR-4 전
  - 마켓플레이스 clone이 늘어나는 크기: stack-kits main 묶음 약 1.9MB(확인함: `git archive` 바이트 수) + dotfiles 묶음. 미측정: dotfiles 묶음 / PR-4 전
- 사람이 볼 것
  - 👤 새 맥에서 받기 전용 clone 하나로 `~/.claude`가 지금과 같아진다
  - 👤 `/project-new`가 새 주소의 kit을 받고 kitRef를 새 꼴로 남긴다
  - 👤 지휘 자리 상태줄에 트랙 요약이 다시 나온다(X1)

## 자세히

### 6. 목표와 비목표

#### 목표

- 깨지는 곳 16종(B1 ~ B16)을 모두 고치거나, 고치지 않는 이유를 남긴다
- 이미 깨진 상태줄 트랙 요약(X1)을 계약 파일로 고친다
- 레포 · 설치 · kit · 비공개 폴더 · 지식 저장소 경로를 계약 파일 두 개(공개 `paths.json` · 이 맥 `machine.json`)에서 읽게 한다
- 세 레포 안 사본 16자리를 1자리(루트 README의 레포 구성 설명)로 줄인다. kit 버전 인용은 같은 레포 경로 인용으로 바꿔 버전을 적지 않는다
- 옮기는 동안 맥마다 플러그인 설치와 자동 받기가 끊기지 않는다
- `cleanupPeriodDays` 90을 sync가 옮기는 키에 넣는다

#### 비목표

- harness-studio의 seat(상태판은 2026-12-19 dotfiles/로 옮김, ADR-075) 설계 · 기능 변경. 이번에는 파일을 옮기고 설치 길만 잇는다. 다시 볼 조건: seat 이전 PR에서 테스트가 깨지면
- 비공개 환경 레포(자동화 잡 · launchd 정본 · `repos.tsv`)를 합치기. 비공개 값이라 공개 레포에 넣을 수 없다. 이 레포는 그 레포가 고칠 목록(B12 · C3)만 넘긴다
- `jtwjs-local` 마켓플레이스를 sync에 넣기. 지휘가 넘긴 별도 문제다. 다시 볼 조건: 새 맥 설치에서 깨진 것을 한 번이라도 확인하면
- 지휘 설정(`conductor.json`)의 지식 저장소 경로를 `machine.json`으로 옮기기. 플러그인 지휘 기능의 계약이라 이번 범위가 커진다. 남는 사본 1자리로 센다. 다시 볼 조건: 두 값이 어긋난 일이 한 번 나오면
- 옛 레포의 이슈 · PR · 위키 옮기기. 보관 레포에 남는다
- kit 내용 고치기(Node 버전 · 의존성). 옮기기만 한다

### 7. 대안 비교

| 기준 | 히스토리: 복사(추천) | 히스토리: 경로 바꾼 머지 커밋 |
|---|---|---|
| 머지 가드와 맞나 | 맞다(squash) | 안 맞다. 사람이 가드 밖에서 머지 커밋을 한 번 올린다 |
| `git blame` · `log` | 합친 커밋에서 멈춤 | `home/` 경로로 옛 커밋까지 이어진다 |
| 필요한 도구 | 없음 | `git filter-repo`(이 맥에 없음) |
| 되돌리기 | PR 되돌리기 하나 | 머지 커밋 되돌리기(히스토리는 남음) |

| 기준 | 받기 자리: 받기 전용 clone(추천) | 개발 checkout | 마켓플레이스 clone |
|---|---|---|---|
| 개발 중 변경과 부딪히나 | 안 부딪힘 | 브랜치 · 안 올린 변경 위에서 pull | 안 부딪힘 |
| 이 맥 설정 내보내기 | 그 clone에서 PR | 개발 checkout에서 PR | 못 함(Claude Code가 덮어씀) |
| 맥에 clone 수 | 2 | 1 | 1 + 내보내기용 별도 |

| 기준 | 계약: 플러그인 `paths.json` + `machine.json`(추천) | settings.json 환경 변수 | 레포 루트 파일 |
|---|---|---|---|
| 설치된 플러그인이 읽나 | 읽음 | 읽음(세션 · 훅만) | 못 읽음(캐시에 없음) |
| launchd 잡이 읽나 | 읽음 | 못 읽음 | 받기 clone에서만 |
| 공개 레포에 이 맥 경로 | 없음 | settings.json에 들어감 | 들어감 |

| 기준 | kit 태그: `kits-vX.Y.Z` 하나(추천) | kit마다 태그 | 플러그인 버전에 묶기 |
|---|---|---|---|
| kitRef 꼴 | `jtwjs/claude-harness/kits/<kit>#kits-v0.7.0` | `…#kits-nextjs-v1.0.0` | `…#v0.84.0` |
| 태그 수 | kit 변경 1번에 1개 | kit마다 | 플러그인 릴리스마다 |
| project-new 최신 태그 고르기 | 접두 하나로 거름 | kit별로 거름 | kit이 안 바뀐 릴리스도 새 ref |

| 기준 | kit CI: 경로 필터 워크플로(추천) | 로컬 검증에 넣기 | 수동 발동만 |
|---|---|---|---|
| kit PR에 기계 신호 | 생김 | 로컬 체크 하나에 섞임 | 없음 |
| ADR-034와 | 예외 하나(`kits/**`) | 맞음 | 맞음 |
| 맥 부담 | 없음 | Gradle · Testcontainers · Playwright를 맥에서 | 없음 |

### 8. 상황별 동작

| 이럴 때 | 이렇게 |
|---|---|
| 하네스 main에 플러그인 PR이 머지됨 | 받기 전용 clone의 자동 받기가 돈다. `home/` 변경이 없으면 받기 단계는 바꿀 파일이 없다 |
| 받기 전용 clone이 main이 아니거나 안 올린 변경이 있음 | `sync.sh`가 pull 하지 않고 멈춘다. 자동 받기는 알림 1번 |
| 개발 checkout에서 `home/sync.sh`를 부름 | `machine.json`의 받기 clone 경로와 지금 레포 최상위가 다르면 멈추고 받기 clone 경로를 알려 준다 |
| `machine.json`이 없음(새 맥 첫 받기) | `sync.sh --first`가 지금 clone을 받기 clone으로 적고 만든다 |
| 비공개 목록이 새 폴더에 없고 옛 폴더에 있음 | 전환 기간에는 옛 폴더를 읽고 옮기라는 안내 한 줄. PR-5에서 옛 폴더 읽기를 걷는다 |
| `/project-new`가 kit을 받음 | `paths.json`의 kit 주소 · 태그 접두로 목록 · 최신 태그를 읽고 `kits/<kit>#kits-vX.Y.Z`를 받는다 |
| 옛 kitRef(`jtwjs/stack-kits/...`)가 있는 레포 | 손대지 않는다. 보관 레포에서 그대로 받아진다 |
| `kits/**`가 바뀐 PR | kits 변경이 든 push마다 kit CI가 돌고 그 push의 머리 커밋에 `ci-gate`가 체크로 붙는다(그 뒤 kits 변경 없는 push로 머리가 바뀌면 머리에는 없다, 2026-12-19 고침). 로컬 검증은 하네스 테스트를 돌지 않는다 |
| `home/**`만 바뀐 PR | 로컬 검증이 home 테스트 묶음만 돈다 |
| dotfiles가 전환 전에 새 커밋을 받음 | PR-4가 들인 출발 커밋과 dotfiles main이 다르면 전환을 멈추고 차이를 다시 들인다 |
| 전환한 맥에서 새 잡이 실패 | 옛 잡을 다시 올린다(옛 clone · plist는 PR-5 전까지 지우지 않는다) |
| home 작업으로 학습 카드가 나감 | `home/` 경로 작업 카드는 거른다(후속 트랙) |

### 테스트 계획

이 트랙은 설계서까지다. 아래는 구현 트랙이 먼저 쓸 테스트의 입력이다.

| AC | Given | When | Then |
|---|---|---|---|
| AC-1 | `paths.json`이 있는 플러그인 | 읽는 함수에 키 `kits.repoPath`를 물음 | `jtwjs/claude-harness/kits`를 돌려준다. 없는 키는 오류 종료 |
| AC-2 | `machine.json`이 없는 맥 | 읽는 함수에 이 맥 값을 물음 | 정해 둔 기본값을 돌려주고 종료 0 |
| AC-3 | 비공개 목록이 옛 폴더에만 있음 | 식별자 검사 훅이 돎 | 옛 폴더 목록으로 검사하고 안내 한 줄을 낸다 |
| AC-4 | `kits/` 아래 kit 4개와 `kits-v0.7.0` 태그 | project-new가 목록 · 태그를 읽음 | kit 4개와 `kits-v` 접두 태그만 고른다 |
| AC-5 | 받기 clone이 main이 아님 | `home/sync.sh --yes` | pull 하지 않고 종료 1 |
| AC-6 | 개발 checkout(받기 clone 아님) | `home/sync.sh` | 받기 clone 경로를 알리고 종료 1 |
| AC-7 | `home/` 밖에 안 올린 변경이 있는 받기 clone | `home/sync.sh` | 변경 검사가 `home/` 밖 변경도 막는다 |
| AC-8 | 상태줄 스크립트 · 지휘 자리 | 상태줄이 돎 | 트랙 요약 줄이 나온다(X1) |
| AC-9 | `~/.claude/settings.json`에 `cleanupPeriodDays` 90 | export → import | 키가 레포에 남고 다른 맥에 같은 값으로 들어간다 |
| AC-10 | `kits/**`만 바꾼 브랜치 | `bash hooks/test.sh --since <시작점>` | 전부 돌지 않는다 |
| AC-11 | `home/**`만 바꾼 브랜치 | `bash hooks/test.sh --since <시작점>` | home 묶음만 돈다 |
| AC-12 | 합친 레포 | `grep`으로 「세 레포의 관계」 · kit 버전 인용 · 하네스 설치 경로 · 레포 목록을 셈 | 레포 안 사본 1자리 👤 사본 수는 사람이 숫자로 본다 |

### 9. 열린 질문과 누가 정하나

| # | 정할 것 | 선택지(고르면 생기는 일) | 추천 + 이유 체인 | 근거 파일:줄 | 개인 기록 관련 사실 | 주체 · 이유 |
|---|---|---|---|---|---|---|
| 1 | 옛 히스토리를 가져오나 | A 복사로 가져오고 옛 레포 출발 커밋을 README에 적는다: squash 흐름 그대로, `blame`은 합친 커밋에서 멈춤 / B 경로를 바꾼 히스토리를 머지 커밋으로: `blame`이 이어짐, 사람이 머지 가드 밖에서 한 번 머지 · `git filter-repo` 설치 | A: 머지 가드가 squash만 받는다 → B는 가드 예외를 한 번 연다 → 옛 이유는 보관 레포 · 설계 기록(`home/docs/`)에 남는다 → 궁극: 가드 예외 없이 합치고, 「왜」는 문서로 찾는다 | `plugins/claude-harness/hooks/lib/pr_merge_ok.py`(ADR-042 D3) | 없음 || 사용자(AI 추천 수용, 2026-12-18) |
| 2 | 자동 받기가 도는 자리 | A 받기 전용 clone(main 고정): 맥에 clone 둘 / B 개발 checkout: clone 하나, 15분마다 개발 중 브랜치에서 pull 시도 / C 마켓플레이스 clone에서 받기만: 내보내기 자리가 따로 필요 | A: 자동 받기는 15분마다 사람 없이 돈다 → 개발 checkout은 브랜치 · 안 올린 변경이 늘 있다 → 받기가 그 위에서 멈추거나 섞인다 → 궁극: 환경 받기가 개발과 서로 깨뜨리지 않아야 「고치는 루프」가 믿을 만하다 | dotfiles `sync.sh:232-233` · `launchd/sync-auto.sh` | 없음 || 사용자(AI 추천 수용, 2026-12-18) |
| 3 | 경로 계약 파일의 꼴 | A 플러그인 안 `paths.json`(공개) + `~/.config/claude-harness/machine.json`(이 맥): 읽는 함수 하나 / B settings.json `env`: launchd · 상태줄 밖에서 못 읽음 / C 레포 루트 파일: 설치된 플러그인이 못 읽음 | A: 플러그인 · 상태줄 · launchd 셋 다 읽어야 한다 → 셋이 다 닿는 자리는 플러그인 폴더(공개 값)와 레포 밖 폴더(이 맥 값)다 → 이 맥 경로가 공개 레포에 안 들어간다 → 궁극: 경로가 바뀌면 고칠 곳이 한 곳이라 X1 같은 조용한 깨짐이 안 생긴다 | 레포 `CLAUDE.md` 「구조」 · dotfiles `claude/statusline-sdd.py:13-15` | 없음 || 사용자(AI 추천 수용, 2026-12-18) |
| 4 | kit 태그 꼴 | A kit 전체에 `kits-vX.Y.Z` 하나(v0.7.0부터): stack-kits와 같은 리듬 / B kit마다 `kits-<kit>-vX.Y.Z`: kit별 리듬, 태그 많음 / C 플러그인 버전 태그에 묶기: kit이 안 바뀐 릴리스도 새 ref | A: 지금 kit 넷이 한 태그로 움직인다 → 접두 하나로 project-new가 최신을 고른다 → 플러그인 태그(아직 0개)가 생겨도 안 섞인다 → 궁극: 새 레포가 받은 뼈대를 kitRef 하나로 정확히 되짚는다 | stack-kits 태그 v0.2.1 ~ v0.6.0 · `plugins/claude-harness/skills/project-new/SKILL.md:13` | 없음 || 사용자(AI 추천 수용, 2026-12-18) |
| 5 | kit CI를 어디서 돌리나 | A `kits/**` 경로 필터 워크플로(ubuntu, PR · main): ADR-034에 예외 하나 / B 로컬 검증에 kit 검증 넣기: 맥에서 Gradle · Testcontainers · Playwright / C 수동 발동만: kit PR에 기계 신호 없음 | A: kit은 「스스로 초록」이 조건이다 → ADR-034가 끈 이유는 macOS 러너 부족이고 kit CI는 ubuntu다 → 경로 필터라 플러그인 PR에는 안 돈다 → 궁극: kit을 고친 PR이 깨진 뼈대를 태그로 내보내지 않는다 | stack-kits `.github/workflows/ci.yml` · `docs/local-ci-2026-12-04/ADR.md` · `docs/design-notes.md:64` | 없음 || 사용자(AI 추천 수용, 2026-12-18) |
| 6 | home에 남는 사람 이름 | A 본문 14곳은 「사용자」로 바꾸고, 말투 파일 이름은 설정 키라 그대로 둔다(예외 한 줄을 규칙에) / B 말투 이름까지 바꾼다: 설정 · 전역 지침 · 다른 자리의 말투 이름도 같이 / C 그대로 둔다: home만 이 레포 규칙의 예외 | A: 이 레포 규칙은 사람 이름을 안 넣는다 → 본문은 바꿔도 뜻이 같다 → 말투 이름은 여러 자리가 이름으로 부르는 키라 바꾸면 깨지는 곳이 늘어난다 → 궁극: 규칙을 지키면서 합치기의 깨지는 곳을 늘리지 않는다 | `.claude/rules/non-obvious-patterns.md` · INVENTORY B13 | 없음 || 사용자(AI 추천 수용, 2026-12-18) |
| 7 | dotfiles 프로젝트 설정(`.claude/` · `CLAUDE.md`)을 어디에 | A 규칙은 루트 `.claude/rules/`로 옮기고 `paths:`를 `home/**`로, `CLAUDE.md`는 `home/CLAUDE.md`로, `harness.json` 검증은 루트 테스트 표로 / B `home/.claude/` 그대로: 실리지 않을 수 있음(추정) | A: 규칙은 실려야 쓸모가 있다 → 루트에 두고 `paths:`로 home 파일에만 싣는다 → 검증은 테스트 표 한 곳에서 고른다 → 궁극: home을 고치는 세션이 옛 레포에서 받던 규칙을 그대로 받는다 | INVENTORY B10 · `hooks/test-map.tsv` | 없음 | 지휘(2026-12-18, A) |
| 8 | home 작업의 학습 카드 | A 경로가 `home/`인 작업 카드는 거른다(hfp의 레포 거르기 옆에 경로 거르기, 후속 트랙) / B 그대로 모은다: dotfiles 카드를 안 모으기로 한 결정이 바뀐다 | A: 지식 저장소는 dotfiles 일을 모으지 않기로 했다 → 합친 뒤 레포 이름으로는 못 거른다 → 경로로 거르면 결정이 그대로 산다 → 궁극: 카드가 「쌓인 것처럼 읽히는데 안 쌓이는」 일이 다시 안 생긴다 | hfp `skipRepos`(main fe60fe5) · `docs/hfp-2026-12-18/DESIGN-DOC.md` 「2. 문제」 | 지휘가 넘긴 사실: 저장소는 dotfiles 레포를 모으지 않기로 했다(hfp) || 사용자(AI 추천 수용, 2026-12-18) |
| 9 | harness-studio로 옮기는 seat(상태판은 2026-12-19 dotfiles/로 옮김, ADR-075) 코드 · 기록의 사람 이름(구현 트랙 mrgi가 더함, 2026-12-18) | A 옮기면서 「사용자」로 바꾼다: 화면 글자 「<이름> N」이 「내 차례 N」 꼴로 바뀌고 모델 키 이름도 바뀐다(비목표 「seat 기능 변경」에 작은 예외 하나) · 테스트 기대 글자도 같이 / B 그대로 옮긴다: harness-studio만 「레포에 사람 이름을 쓰지 않는다」의 예외 / C 코드는 그대로, 설계 기록(`docs/` · `phases/`)만 바꾼다 | A: harness-studio도 공개 레포다 → 트랙 지시문은 push 전 사람 이름 grep 0건을 요구한다 → 화면 글자 하나 · 키 이름 하나라 seat 동작(무엇을 언제 보이나)은 그대로다 → 궁극: 공개 레포 셋 모두 같은 규칙으로 남고, 옮기는 김에 이름이 퍼지지 않는다 | dotfiles `herdr/seat/seat.py:857` · `:2647`(화면 글자) · 이름이 든 파일: seat 코드 · 테스트 10파일 69곳, `docs/` · `phases/` 29파일 146곳(seat 아닌 기록 포함, 대소문자 무시 grep, dotfiles main a566241) | 없음 | 사용자(결정 6 적용, 지휘 판정, 2026-12-18, A). 화면 글자 · 테스트 기대 글자 · 옮기는 `docs/` · `phases/`의 이름은 「사용자」로. 모델 키가 여러 곳에서 이름으로 부르는 키면 결정 6처럼 그대로 두고 예외 한 줄. harness-studio push 전 grep 0건(예외 키 빼고) |
| 10 | 경로 계약 파일을 못 읽을 때 식별자 검사(PR-1 새 맥락 리뷰 🟡에서 나옴, 구현 트랙 mrgi가 더함, 2026-12-18) | A 통과시키고 훅 기록에 `error`: 지금 구현에 가깝다. 목록을 켠 맥에서 계약이 깨지면 검사가 꺼진다(11. 보안 「꺼지는 쪽으로 바뀌지 않는다」의 예외) / B 내보내는 명령(`git push` · `gh` PR · 이슈 본문)만 막고 다른 Bash는 통과: 꺼지는 길이 새로 생기지 않는다. 목록을 안 쓰는 사람도 계약이 깨지면 push가 막혀 설치를 고쳐야 한다. 검사 스크립트에 갈래 하나 / C 모든 Bash를 막는다(ADR-061 결정 8과 같은 꼴): 플러그인 설치가 깨지면 목록이 없는 사람의 세션도 멈춘다 | B: 계약이 깨지는 길은 설치 손상 · 환경 변수 `CLAUDE_HARNESS_PATHS` 둘뿐이라 드물다 → 드물어도 A는 사용자가 켠 검사를 말없이 끈다 → B는 내보낼 때만 멈춰서 평소 Bash는 그대로다 → 궁극: 「검사가 꺼지는 쪽으로 바뀌지 않는다」(11. 보안)가 계약 파일이 생긴 뒤에도 참이다 | `plugins/claude-harness/hooks/identifier-check.sh:27`(paths.py가 실패하면 통과) · `plugins/claude-harness/hooks/lib/paths.py:138-146`(`private-list`는 계약을 못 읽어도 종료 0이라 기록이 `nolist`) · 이 문서 11. 보안 셋째 줄 · `docs/idc-2026-12-16/ADR.md:33`(ADR-061 결정 8) · 재현: 계약을 깨진 JSON으로 두고 새 자리 목록 + push 입력 → 종료 0 · 기록 `nolist` | 없음 | 사용자(AI 추천 수용, 2026-12-18, 지휘 경유, B). 기록은 `error`. ADR-071 결정 8 |

## 아주 자세히

> 구현 트랙(mrgi, 검증 세션)이 세 장(PRD · ARCHITECTURE · ADR-071)을 쓴 뒤 채웠다(2026-12-18). 설계서에 없던 세부는 ARCHITECTURE 「ADR 문턱을 넘지 않은 결정」에 주체와 같이 있다.

### 10. 상세 설계

**구현 단계 — PR 단위**

| PR | 구현 phase | 레포 | 무엇 | 끝 기준 | 재는 법(before) |
|---|---|---|---|---|---|
| PR-1 경로 계약 | `mrgi-paths` | claude-harness | `plugins/claude-harness/paths.json` · 읽는 함수 `hooks/lib/paths.py`(셸은 그 CLI) · project-new kit 고르기 스크립트(B1) · 템플릿 예시(B2) · 식별자 검사 목록 경로(B8, 옛 폴더 읽기 포함). kit 주소는 아직 stack-kits 값 | AC-1 ~ AC-3 통과 · 동작이 같다(project-new가 stack-kits를 그대로 받음) | 박힌 자리: kit 주소 7자리(B1 4 + B2 3) · 비공개 목록 경로 7자리(B8 중 하네스 5). 머지 뒤 계약 밖 박힌 자리 수를 `grep`으로 다시 센다 |
| PR-2 kits | `mrgi-kits` | claude-harness(+ stack-kits 안내 PR) | stack-kits main 출발 커밋을 `kits/`로 복사 · `.github/workflows/kits.yml`(경로 필터) · `dependabot.yml` 경로 · 테스트 표에 `kits/**` 줄과 그 묶음 · 계약 kit 주소를 새 값으로 · 규칙 인용 9줄(B3)을 버전 없는 `kits/` 경로 인용으로 · stack-kits README에 옮김 안내 | AC-4 · AC-10 통과 · kit CI `ci-gate` 초록 · 임시 폴더에 브랜치 ref로 degit 4 kit 성공. 태그 `kits-v0.7.0`은 머지 뒤 지휘 승인으로 만들고 태그 ref로 한 번 더 받는다 | kit 버전 인용 9줄 → 0줄 |
| PR-3 seat 이전 | `mrgi-seat` | harness-studio + claude-dotfiles | harness-studio에 `seat/`(2026-12-19 dotfiles/로 옮김, ADR-075)(seat.py · herdr 손 확인 목록. 테스트 · 고르기 스크립트는 옮기지 않음, 2026-12-19 결정 9) · seat 설계 기록 · 설치 스크립트 `install.sh`. dotfiles는 `herdr/seat/`를 지우고 sync 테스트 5파일(과 그것이 기대는 도움 파일)을 `tests/`로, `CONFIG_FILES`에서 seat 줄을 빼고 `verify`를 고친다. 사람 이름은 열린 질문 9의 답대로 | harness-studio 문법 검사 통과(테스트는 옮기지 않음, ADR-071 결정 9) · dotfiles 테스트(sync 5파일, `tests/`) 통과 · 임시 HOME에 `install.sh`로 깐 seat.py가 이 맥 `~/.config/herdr/seat/seat.py`와 이름 바꾼 줄만 다르다(2026-12-19 고침: 결정 7로 이름 줄이 바뀌어 「같은 파일」은 성립하지 않는다, 지휘 승인) | dotfiles 사람 이름(대소문자 무시) 44파일 234곳(a566241) → home에 남을 파일 수 · 곳 수 |
| PR-4 home(→ dotfiles/) | `mrgi-dotfiles` | claude-harness | dotfiles main 출발 커밋(PR-3 뒤)을 `home/`로 복사 · `home/.gitignore`(허용 목록, B7) · `home/docs/`(B14) · 규칙 루트로(9번 표 7) · `sync.sh` 받기 clone · main · 깨끗함 확인(B6) · 목록 경로를 계약에서(B8) · `sync-auto.sh` 경로 · launchd 라벨 `local.claude-harness.home-sync`(B11) · 상태줄 · daily-hub가 `machine.json`을 닻으로(X1 · C6) · `cleanupPeriodDays` · 사람 이름 본문을 「사용자」로(9번 표 6) · 맥 전환 절차 문서(테스트 표 `home/**` 줄은 ADR-072로 표가 없어져 뺌) | 문법 검사 통과 + 사본 · 임시 HOME에서 `home/sync.sh` 받기(AC-5 · 6 · 7 · 9 상황) · `sync-auto.sh` 한 번 돌린 출력 + `home/tests` sync 테스트 5개 통과(2026-12-19 고침: 테스트 없음 규칙 ADR-072, 지휘 승인). AC-8은 👤 지휘 자리 상태줄 · AC-11은 해당 없음 | 깨지는 곳 16종 중 남은 수(목표: B12 · B15 · B16만 남음 — 맥 · 후속 · 해당 없음) |
| 맥 전환 | (사람, 지휘 승인) | 맥마다 | 받기 clone 만들기 → `home/sync.sh --first` → 새 plist 올림 → 옛 plist 내림 → `conductor.json` · 자동화 `repos.txt` · 비공개 환경 레포 목록 고침(B12) → dotfiles · stack-kits 보관 | 새 잡 기록 1회 성공 · 옛 잡 없음 · `~/.claude` export 차이 0 | 맥 수(미측정: 사용자가 쓰는 맥 수 / 전환 전) |
| PR-5 사본 정리 | `mrgi-copies` | claude-harness | 「세 레포의 관계」 셋을 루트 README 한 곳으로(C1 · C5) · 옛 비공개 폴더 읽기 걷기 · 옛 clone · plist 안내 걷기 · 사본 다시 세기 | AC-12 통과 | 세 레포 안 사본 16자리 → 1자리 |

**`paths.json` 꼴** — 읽는 쪽이 있는 키만 둔다(ARCHITECTURE 「ADR 문턱을 넘지 않은 결정」)

```json
{
  "version": 1,
  "kits": { "repoPath": "jtwjs/stack-kits", "tagPrefix": "v" },
  "local": {
    "dir": "~/.config/claude-harness",
    "machine": "machine.json",
    "privatePatterns": "company-patterns",
    "legacyDir": "~/.config/claude-dotfiles"
  },
  "machineDefaults": { "syncCheckout": "", "vault": "" }
}
```

- PR-1은 `kits`를 stack-kits 값으로 둔다(동작이 같다). PR-2가 `{"repoPath": "jtwjs/claude-harness/kits", "tagPrefix": "kits-v"}`로 바꾼다
- `kits.repoPath`의 앞 두 마디는 GitHub 레포, 나머지는 레포 안 폴더(비면 최상위)다
- `local.legacyDir`는 PR-5에서 지운다

**`machine.json` 꼴**(레포 밖, `home/sync.sh --first`가 만든다)

```json
{ "version": 1, "syncCheckout": "~/<받기 clone>", "vault": "~/<지식 저장소>" }
```

**읽는 함수 `plugins/claude-harness/hooks/lib/paths.py`**

| CLI | 함수 | 돌려주는 것 | 종료 |
|---|---|---|---|
| `paths.py get <점 키>` | `get(key)` | `paths.json`의 그 값(글자면 그대로, 객체 · 배열이면 JSON 한 줄) | 0 · 없는 키 1 · 계약 파일을 못 읽음 2 |
| `paths.py machine <키>` | `machine(key)` | `machine.json`의 그 값, `~`는 홈으로 편다. 파일 · 키가 없으면 `machineDefaults`의 값 | 0 · `machineDefaults`에도 없는 키 1 |
| `paths.py private-list` | `private_list()` | 비공개 목록 파일 경로. 새 폴더에 있으면 그 경로, 없고 옛 폴더에 있으면 옛 경로 + stderr 안내 한 줄, 둘 다 없으면 출력 없음 | 0 |

- 테스트가 다른 파일을 읽게 하는 환경 변수: `CLAUDE_HARNESS_PATHS`(계약 파일). `machine.json`은 `HOME`으로 바꾼다
- 표준 라이브러리만 쓴다. 이 파일은 개발 쪽 파일을 불러오지 않는다

**읽는 쪽**

| 읽는 쪽 | 무엇을 | 어떻게 | PR |
|---|---|---|---|
| project-new 스킬 | `kits.*` | `python3 "$(claude-harness root)/skills/project-new/scripts/kit_source.py" list \| tags \| ref <kit> <tag>`(안에서 `paths.py`를 import) | PR-1 |
| 식별자 검사 훅 | `local.*` | `CLAUDE_PRIVATE_WORDS`가 없으면 `paths.py private-list` | PR-1 |
| `home/sync.sh` | `local.*` · `machine.json` | 같은 레포 `plugins/claude-harness/hooks/lib/paths.py`를 실행 | PR-4 |
| 상태줄 · daily-hub(설치본) | `machine.json` `syncCheckout` | `machine.json`을 바로 읽고, 그 clone의 `.claude-plugin/marketplace.json`에서 `claude-harness`의 `source`로 플러그인 폴더를 찾는다. 없으면 상태줄은 트랙 줄을 건너뛰고 daily-hub는 종료 1 | PR-4 |
| daily-hub 설정(`daily-hub.json`) | `machine.json` `vault` | PR-4 step에서 정한다(지금 설정은 지식 저장소 경로를 글자로 갖는다) | PR-4 |
| 자동화 잡(세 레포 밖) | `machine.json` | 비공개 환경 레포가 고친다(비목표) | — |

**`home/sync.sh` 앞머리 확인 순서**(PR-4)

1. `TOP` = `git -C <sync.sh 폴더> rev-parse --show-toplevel`
2. `--first`이고 `machine.json`이 없으면 `syncCheckout`을 `TOP`(홈 아래면 `~/…` 꼴)으로 적어 만든다
3. `machine.json`의 `syncCheckout`이 `TOP`과 다르면 「받기 clone은 <경로>」를 알리고 종료 1(AC-6)
4. 브랜치가 main이 아니면 종료 1(AC-5). 레포 어디든 안 올린 변경이 있으면 종료 1(AC-7). 둘 다 export 전에 본다
5. 그다음은 지금 순서(export → 변경 검사 → pull → import)

**kit CI `kits.yml`**(PR-2) — stack-kits `ci.yml`의 잡 6개 + `ci-gate`를 그대로 옮기고 `working-directory` · 캐시 경로 앞에 `kits/`를 붙인다. 트리거는 `push`(`branches: ["**"]`)에 `paths: ["kits/**", ".github/workflows/kits.yml"]` 하나다. `pull_request`는 파일 어디에도 쓰지 않는다 — `local_verify.py`가 그 글자로 PR CI를 가려 `local-test`를 안 올린다(ADR-071 결정 5, 2026-12-19 고침)

**테스트 표 줄**(PR-2 · PR-4)

```
kits/**	tests/kits-layout.sh
home/**	tests/home.sh
plugins/claude-harness/paths.json	@docs tests/kits-layout.sh tests/home.sh tests/identifier-check.sh
```

- `tests/kits-layout.sh`: kit 4개 폴더 · 계약 kit 주소 · `kits.yml` 잡이 kit마다 있는지 본다. kit 빌드는 돌리지 않는다
- `tests/home.sh`: `home/tests/`의 unittest와 home lint(옛 dotfiles `verify.lint`)를 돈다

### 11. 공통 관심사

- 보안 · 개인정보
  - 공개 레포 넷(claude-harness · claude-dotfiles · stack-kits · harness-studio)에 사람 이름 · 홈 절대 경로 · 회사 식별자를 쓰지 않는다. PR마다 push 전에 그 브랜치가 더한 줄을 `grep`해 0건을 본다
  - 이 맥 값은 레포 밖 `machine.json`에만 둔다. 비공개 목록 낱말은 레포에 쓰지 않고, 식별자 검사 알림에도 원문을 쓰지 않는다(지금 그대로)
  - 비공개 목록이 새 폴더 · 옛 폴더 둘 다 없으면 식별자 검사는 꺼진다(지금과 같다). 옛 폴더만 있으면 검사는 돌고 안내 한 줄을 낸다. 꺼지는 쪽으로 바뀌지 않는다
  - 받기 clone에서만 pull 한다. 개발 checkout의 안 올린 변경을 자동 받기가 덮지 않는다
- 운영
  - 맥 전환 중 자동 받기 멈춤: 한 맥에 15분 주기 1회 이하(가정)
  - 자동 받기 기록 파일 이름이 바뀐다(`~/Library/Logs/` 아래 `claude-harness-home-sync.log`). 옛 기록은 지우지 않는다
  - 식별자 검사 훅이 Bash 호출마다 python을 한 번 더 띄울 수 있다(목록이 없는 맥). 실측 10회 0.25초(2026-12-18 이 맥)
- 비용
  - kit CI는 ubuntu 러너만 쓰고 `kits/**`를 바꾼 브랜치 push(main 포함)에만 돈다. 플러그인 PR에는 돌지 않는다
  - 마켓플레이스 clone 크기: stack-kits 묶음 약 1.9MB가 는다. dotfiles 묶음: 미측정 / PR-4 전
  - 로컬 검증: home · kits만 고친 PR은 하네스 전체 테스트를 돌지 않는다(AC-10 · AC-11)

### 12. 배포와 롤백

**순서**

1. PR-1 머지 → 플러그인 릴리스(지휘). project-new · 식별자 검사가 계약을 읽는다. 동작은 그대로다
2. PR-2 머지 → 지휘 승인으로 태그 `kits-v0.7.0` → 태그 ref로 degit 확인 → 플러그인 릴리스. stack-kits README 옮김 안내 PR
3. PR-3: harness-studio PR(상태판은 2026-12-19 dotfiles/로 옮김, ADR-075) → dotfiles PR. dotfiles 머지는 이 맥 자동 받기가 받는다(바뀌는 것: seat.py를 더 깔지 않음, 깔린 파일은 그대로)
4. PR-4 머지. 이 맥은 아직 옛 dotfiles 잡이 돈다
5. 맥 전환(맥마다, 사람). 절차 문서는 PR-4가 `home/README.md`에 둔다. 지휘가 사용자에게 보인다
6. 모든 맥 전환 뒤 PR-5 머지 · 옛 레포 보관(지휘 승인)

**되돌리기**

| 단계 | 되돌리는 법 | 남는 것 |
|---|---|---|
| PR-1 · PR-2 · PR-5 | 되돌림 PR 하나 + 패치 릴리스 | 만든 태그는 남는다(옛 project-new는 접두가 달라 안 고른다) |
| PR-3 | harness-studio(상태판은 2026-12-19 dotfiles/로 옮김, ADR-075) · dotfiles 되돌림 PR 각각 | 이 맥 seat.py는 같은 파일이라 그대로 돈다 |
| PR-4 | 되돌림 PR 하나. 맥 전환 전이면 옛 잡이 그대로 돈다 | 없음 |
| 맥 전환 | 새 plist를 내리고 옛 plist를 다시 올린다. 옛 clone · plist는 PR-5 전까지 지우지 않는다 | 받기 clone · `machine.json`(옛 잡은 읽지 않는다) |
| 레포 보관 | GitHub에서 보관을 푼다 | 없음 |
