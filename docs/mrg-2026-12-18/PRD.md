# PRD — mrg (세 레포 합치기: home · kits)

> 원문은 같은 폴더 `DESIGN-DOC.md`(최종본 2판)다. 깨지는 곳 · 사본 번호(B · N · X · C)는 `INVENTORY.md`다.
> 줄 끝 `(← 칸 이름)`은 설계서 출처다. `(← 검증 세션)`은 설계서에 없는 줄이다. 구현 트랙 이름은 `mrgi`다.
> 이 레포는 공개 레포다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 회사 식별자를 쓰지 않는다. 사용자는 「사용자」로 쓴다.

## 날것

- 늘 같은 사실을 주고받는 세 레포(claude-harness · claude-dotfiles · stack-kits)를 한 레포에 모아 그 사실이 한 곳에 있게 한다. dotfiles는 `home/`, stack-kits는 `kits/`로 들이고, dotfiles의 seat는 harness-studio로 옮긴다(2026-12-19 dotfiles/로 옮김, ADR-075) (← 맥락)

## 무엇을

세 레포를 claude-harness 한 레포에 복사로 합치고, 레포 · 설치 경로를 계약 파일(플러그인 `paths.json` + 레포 밖 `machine.json`)에서 읽게 하고, 자동 받기는 받기 전용 clone에서 돌린다. (← 한 줄 요약)

## 왜

- 진짜 문제: 한 레포에서 구조를 바꾸면 다른 레포의 같은 사실이 조용히 낡는다. 플러그인을 `plugins/claude-harness/` 아래로 옮긴 뒤(2026-11-29) 지휘 자리 상태줄의 트랙 요약이 안 나온다(X1). 하네스 규칙은 kit 버전을 v0.5.0으로 인용하는데 kit은 v0.6.0이다(B3). 「세 레포의 관계」 설명이 세 README에 따로 있다(C1) (← 문제)
- 성공지표: 세 레포 안 같은 사실 사본 수. before 16자리 · 레포 밖 8자리(2026-12-18, `INVENTORY.md` 「사본」 표, `grep`). after: 미측정: 같은 방법 / 사본 정리 PR 머지 날 (← 가설)
- 보조 지표: 합치면 깨지는 곳. before 16종(B1 ~ B16) + 이미 깨진 곳 1종(X1). after 목표: 맥 · 후속 · 해당 없음으로 남기는 B12 · B15 · B16만 (← 상세 설계)
- 틀린 신호: 합친 뒤 한 달 안에 「한쪽만 고쳐 어긋난」 일이 다시 나온다 (← 가설)

## 참고 자료

- `INVENTORY.md`: 깨지는 곳 16종 · 사본 6묶음 24자리 · 기준 커밋 (← 맥락)
- 하네스 레포 ADR-034(PR · main push CI를 끄고 로컬 검증 체크를 올린다): kit CI는 이 결정의 예외 하나가 된다 (← 고른 안과 버린 안)
- 하네스 레포 ADR-042(트랙 쪽 머지 가드는 확인 창 대신 거절하고 squash를 바른 꼴로 본다) D3: 히스토리를 살리는 머지 커밋은 가드를 지나지 못한다 (← 맥락)
- 하네스 레포 ADR-070(테스트 표는 바뀐 줄의 묶음만 고른다): home · kits 줄을 표에 더할 때의 고르기 규칙 (← 검증 세션)
- `docs/design-notes.md:64`: kit은 CI로 「스스로 초록」이어야 한다 (← 고른 안과 버린 안)

## 키워드

| 용어 | 이 기능에서의 뜻 | 출처 |
|---|---|---|
| `home/` | 옛 claude-dotfiles 레포를 복사해 들인 폴더. 이 맥 `~/.claude`를 주고받는 sync가 산다 | 전체 구조 |
| `kits/` | 옛 stack-kits 레포를 복사해 들인 폴더. kit 넷(kotlin-spring · nextjs · fullstack · react-vite) | 전체 구조 |
| 경로 계약 | 레포 · 설치 · kit · 비공개 폴더 경로를 적은 파일 둘. 공개 `plugins/claude-harness/paths.json` · 레포 밖 `~/.config/claude-harness/machine.json` | 고른 안과 버린 안 |
| 받기 전용 clone | main에 고정해 자동 받기만 도는 이 레포의 두 번째 clone. 개발 checkout과 따로 둔다 | 고른 안과 버린 안 |
| 자동 받기 | launchd가 15분마다 부르는 `sync-auto.sh` → `sync.sh --yes` | 맥락 |
| 비공개 목록 | 식별자 검사 · sync 비밀값 검사가 읽는 회사 식별자 정규식 목록(`company-patterns`). 레포 밖 | 맥락 |
| kit 태그 | kit 넷에 한 번에 붙는 태그 `kits-vX.Y.Z`(v0.7.0부터) | 고른 안과 버린 안 |
| 맥 전환 | 맥마다 사람이 한 번 하는 일: 받기 전용 clone 만들기 → 새 launchd 잡 → 옛 잡 내림 | 상세 설계 |

## 사용자 시나리오

- 사용자가 하네스 레포에서 플러그인 경로를 바꾼다. 상태줄 · 새 레포 만들기 · 식별자 검사는 계약 파일에서 경로를 읽어 그대로 돈다 (← 문제)
- 사용자가 `/project-new`로 새 레포를 만든다. 스킬이 계약의 kit 주소 · 태그 접두로 kit 목록과 최신 태그를 읽고 `kits/<kit>#kits-vX.Y.Z`를 받고 kitRef를 새 꼴로 남긴다 (← 상황별 동작)
- 사용자가 kit을 고친 PR을 올린다. kit CI가 돌고, 하네스 전체 테스트는 돌지 않는다 (← 상황별 동작)
- 하네스 main에 PR이 머지된다. 받기 전용 clone의 자동 받기가 받고, `home/` 변경이 없으면 바꿀 파일이 없다 (← 상황별 동작)
- 새 맥에서 받기 전용 clone 하나로 `~/.claude`가 지금과 같아진다 (← 사람이 볼 것)

## 사용자 흐름

```mermaid
flowchart LR
  subgraph R[claude-harness 레포]
    P[plugins/claude-harness<br/>paths.json]
    H[home/ sync.sh]
    K[kits/]
  end
  M[(machine.json<br/>레포 밖)]
  S[받기 전용 clone] -->|15분마다 sync.sh --yes| C[~/.claude]
  S -->|--first가 기록| M
  C -->|상태줄 · daily-hub| M
  P -->|project-new degit| N[새 레포]
  K -.->|kits-vX.Y.Z| N
  P -.->|식별자 검사| L[(company-patterns<br/>레포 밖)]
```

## 범위

- 포함: 경로 계약 파일과 읽는 함수 · project-new · 템플릿 예시 · 식별자 검사 목록 경로를 계약에서 읽기 · stack-kits를 `kits/`로 복사 · kit CI 경로 필터 워크플로 · 테스트 표 home · kits 줄 · kit 버전 인용을 경로 인용으로 · seat를 harness-studio로 옮김(2026-12-19 dotfiles/로 옮김, ADR-075) · dotfiles를 `home/`로 복사 · sync 받기 clone 확인 · launchd 라벨 · 상태줄 경로 · `cleanupPeriodDays` · home 사람 이름 본문 · dotfiles 규칙을 루트로 · 사본 정리 · 맥 전환 절차 문서 (← 목표)
- 하지 않을 것 (← 비목표):
  - harness-studio의 seat(상태판은 2026-12-19 dotfiles/로 옮김, ADR-075) 설계 · 기능 변경. 파일을 옮기고 설치 길만 잇는다. 다시 볼 조건: seat 이전 PR에서 테스트가 깨지면
  - 비공개 환경 레포(자동화 잡 · launchd 정본 · `repos.tsv`) 합치기. 이 레포는 고칠 목록(B12 · C3)만 넘긴다
  - `jtwjs-local` 마켓플레이스를 sync에 넣기. 다시 볼 조건: 새 맥 설치에서 깨진 것을 한 번이라도 확인하면
  - 지휘 설정(`conductor.json`)의 지식 저장소 경로를 `machine.json`으로 옮기기. 남는 사본 1자리로 센다. 다시 볼 조건: 두 값이 어긋난 일이 한 번 나오면
  - 옛 레포의 이슈 · PR · 위키 옮기기
  - kit 내용 고치기(Node 버전 · 의존성)
  - `home/` 경로 작업의 학습 카드 거르기(후속 트랙, 열린 질문 8)
- 트랙이 직접 하지 않는 것: 옛 레포 보관 처리 · 이 맥의 전환 · kit 태그 만들기. 지휘 승인을 먼저 받는다 (← 검증 세션)

## 비기능

- 맥 전환 중 자동 받기가 멈추는 시간: 한 맥에 15분 주기 1회 이하(가정: 옛 잡을 내리고 새 잡을 올리는 사이) (← 우리 칸)
- home · kits만 고친 PR의 로컬 검증은 하네스 전체 테스트를 돌지 않는다. 지금 전체 테스트 시간: 미측정 / home PR 전 (← 우리 칸)
- 마켓플레이스 clone이 늘어나는 크기: stack-kits main 묶음 약 1.9MB(`git archive` 바이트 수) + dotfiles 묶음. dotfiles 묶음: 미측정 / home PR 전 (← 우리 칸)

## 제약

- 레포 이름 `claude-harness`와 플러그인 폴더 `plugins/claude-harness`는 그대로다 (← 우리 칸)
- 옛 dotfiles · stack-kits 레포는 지우지 않고 보관한다 (← 우리 칸)
- 비공개 값은 레포 밖 `~/.config/claude-harness/`에 둔다 (← 우리 칸)
- 플러그인 훅 · 스크립트는 개발 쪽 파일을 불러오지 않는다 (← 우리 칸)
- 합치는 동안 dotfiles main에는 이 트랙의 seat 이전 PR 말고 새 머지를 넣지 않는다. 자동 받기가 이 맥에서 dotfiles main을 받고 있다 (← 검증 세션)

## 가정

- 레포 루트가 아닌 `home/.claude/`의 규칙 · 설정은 프로젝트 설정으로 읽히지 않는다. 확인: home PR 전에 임시 레포에서 `home/.claude/rules/x.md`가 실리는지 본다 (← 우리 칸)
- Claude Code는 마켓플레이스 clone을 레포 전체로 받는다. `home/` · `kits/`가 더해져도 설치 · 갱신이 그대로 돈다. 확인: kits PR 머지 뒤 `claude plugin marketplace update`와 캐시 버전을 본다 (← 우리 칸)
- degit은 `jtwjs/claude-harness/kits/<kit>#kits-vX.Y.Z`를 받는다. 태그 이름에 `-`가 든 꼴은 아직 받아 보지 않았다. 확인: kits PR에서 브랜치 ref로 받고, 태그를 만든 뒤 태그 ref로 한 번 받는다 (← 우리 칸)
- 다른 맥 · 회사 레포에 옛 kitRef가 있어도, 보관 레포는 읽기가 되어 옛 kitRef로 계속 받아진다 (← 우리 칸)

## 결정

- 주제 `home-person-name`: 목적 — 이 레포 규칙은 사람 이름을 넣지 않는다. 결정 — home 본문의 사람 이름은 「사용자」로 바꾸고, 말투 파일 이름은 여러 자리가 이름으로 부르는 설정 키라 그대로 둔다(규칙에 예외 한 줄). 결정 주체 — 사용자(AI 추천 수용, 2026-12-18). 버린 방법 — 말투 이름까지 바꾸기(깨지는 곳이 는다) · 그대로 두기(home만 규칙 예외) (← 열린 질문 6)
- 주제 `home-learning-card`: 목적 — 지식 저장소는 dotfiles 일을 모으지 않기로 했다. 결정 — `home/` 경로 작업 카드는 거른다. 이 트랙 몫이 아니고 후속 트랙이다. 결정 주체 — 사용자(AI 추천 수용, 2026-12-18). 버린 방법 — 그대로 모으기 (← 열린 질문 8)
- 주제 `cleanup-period`: 목적 — 세션 기록 보관 기간을 맥마다 같게 한다. 결정 — `cleanupPeriodDays` 90을 sync가 옮기는 키에 넣는다. 결정 주체 — 사용자(2026-12-18). 버린 방법 — 없음 (← 맥락)
- 주제 `archive-old-repos`: 목적 — 옛 kitRef · 옛 히스토리를 계속 읽게 한다. 결정 — 옛 두 레포는 지우지 않고 보관한다. 결정 주체 — 사용자(2026-12-18). 버린 방법 — 없음 (← 맥락)

## 수용 조건

- [ ] AC-1 계약 파일이 있는 플러그인에서 읽는 함수에 키(`kits.repoPath`)를 물으면 그 값을 돌려준다. 없는 키는 오류 종료 (← 테스트 계획)
- [ ] AC-2 `machine.json`이 없는 맥에서 읽는 함수에 이 맥 값을 물으면 정해 둔 기본값을 돌려주고 종료 0 (← 테스트 계획)
- [ ] AC-3 비공개 목록이 옛 폴더에만 있으면 식별자 검사 훅이 옛 폴더 목록으로 검사하고, 막을 때 옮기라는 안내 한 줄을 붙인다. 막지 않는 호출에는 안내를 내지 않는다 (← 테스트 계획, 막을 때만은 PR-1 새 맥락 리뷰 🟡 반영)
- [ ] AC-4 `kits/` 아래 kit 4개와 `kits-v0.7.0` 태그가 있으면 project-new가 kit 4개와 `kits-v` 접두 태그만 고른다 (← 테스트 계획)
- [ ] AC-5 받기 clone이 main이 아니면 `home/sync.sh --yes`가 pull 하지 않고 종료 1 (← 테스트 계획)
- [ ] AC-6 개발 checkout(받기 clone 아님)에서 `home/sync.sh`를 부르면 받기 clone 경로를 알리고 종료 1 (← 테스트 계획)
- [ ] AC-7 `home/` 밖에 안 올린 변경이 있는 받기 clone에서 `home/sync.sh`의 변경 검사가 `home/` 밖 변경도 막는다 (← 테스트 계획)
- [ ] AC-8 지휘 자리에서 상태줄 스크립트가 돌면 트랙 요약 줄이 나온다(X1) 👤 지휘 자리 상태줄에 트랙 요약이 다시 나온다 (← 테스트 계획)
- [ ] AC-9 `~/.claude/settings.json`의 `cleanupPeriodDays` 90이 export → import를 거쳐 레포에 남고 다른 맥에 같은 값으로 들어간다 (← 테스트 계획)
- [ ] AC-10 `kits/**`만 바꾼 브랜치에서 `bash hooks/test.sh --since <시작점>`이 전부 돌지 않는다 (← 테스트 계획)
- [ ] AC-11 `home/**`만 바꾼 브랜치에서 `bash hooks/test.sh --since <시작점>`이 home 묶음만 돈다 (← 테스트 계획)
- [ ] AC-12 합친 레포에서 「세 레포의 관계」 · kit 버전 인용 · 하네스 설치 경로 · 레포 목록 사본을 `grep`으로 세면 레포 안 사본이 1자리다 👤 사본 수는 사람이 숫자로 본다 (← 테스트 계획)
- [ ] AC-13 경로 계약 파일을 못 읽으면 식별자 검사 훅이 내보내는 명령(`git push` · `gh` PR · 이슈)은 종료 2로 막고 다른 Bash는 종료 0으로 통과시킨다. 훅 기록은 `error`다 (← 열린 질문 10, ADR-071 결정 8)
- [ ] 👤 새 맥에서 받기 전용 clone 하나로 `~/.claude`가 지금과 같아진다 (← 사람이 볼 것)
- [ ] 👤 `/project-new`가 새 주소의 kit을 받고 kitRef를 새 꼴로 남긴다 (← 사람이 볼 것)

## 남은 ⚠️

- 없음 — 열린 질문 9 · 10은 지휘가 답했다(ADR-071 결정 7 · 8) (← 검증 세션)
