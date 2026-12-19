# ADR — mrg

> 번호는 지휘가 발급했다(ADR-071, 2026-12-18). 원문은 같은 폴더 `DESIGN-DOC.md`다.
> 줄 끝 `(← 칸 이름)`은 설계서 출처다. `(← 검증 세션)`은 설계서에 없는 줄이다.

## ADR-071 세 레포를 복사로 합치고, 경로는 계약 파일 둘에서 읽고, 자동 받기는 받기 전용 clone에서 돈다

- 상태: 결정 (2026-12-18)
- 맥락: 같은 사실이 세 레포(claude-harness · claude-dotfiles · stack-kits)에 따로 있어 한쪽만 고치면 조용히 낡는다. 플러그인을 `plugins/claude-harness/` 아래로 옮긴 뒤 dotfiles의 상태줄이 옛 경로를 봐서 트랙 요약이 안 나온다(X1). 합치면 깨지는 곳은 16종이고, 세 레포 안 사본은 16자리다 (← 문제 · 맥락)
- 갱신: ADR-034(PR · main push CI를 끄고 로컬 검증 체크를 올린다)에 예외 하나를 더한다. `kits/**`를 바꾼 브랜치 push(main 포함)는 GitHub의 kit CI가 돈다(결정 5) (← 고른 안과 버린 안)
- 갱신: 합친 dotfiles 폴더 이름을 `home/`에서 `dotfiles/`로 바꾼다(사용자 2026-12-19, AI 추천 수용 — 공개 레포에서 바로 알아보고 옛 레포 이름과 이어진다). 이 ADR과 같은 폴더 설계 기록의 `home/` · `home/**` · `home/sync.sh` · 라벨 `local.claude-harness.home-sync`는 각각 `dotfiles/` · `dotfiles/**` · `dotfiles/sync.sh` · `local.claude-harness.dotfiles-sync`로 읽는다. 본문 글자는 그 시점 기록이라 고치지 않는다. 결정 1 · 2 · 6의 내용은 그대로다
- ADR 조건(`design.md` 「끝」 3번): 되돌리기 비싸다(레포 셋 · 이 맥 잡 · 다른 맥까지 고친다) · 코드만 보면 왜 히스토리가 없는지 · 왜 clone이 둘인지 모른다 · 버린 방법이 있다 (← 검증 세션)

### 결정할 것

| # | 정할 것 | 선택지 | 추천 | 주체 |
|---|---|---|---|---|
| 1 | 옛 히스토리를 가져오나 | 복사로 가져오고 출발 커밋을 README에 / 경로를 바꾼 히스토리를 머지 커밋으로 | 복사 | 사용자(AI 추천 수용, 2026-12-18) |
| 2 | 자동 받기가 도는 자리 | 받기 전용 clone / 개발 checkout / 마켓플레이스 clone | 받기 전용 clone | 사용자(AI 추천 수용, 2026-12-18) |
| 3 | 경로 계약 파일의 꼴 | 플러그인 `paths.json` + 레포 밖 `machine.json` / settings.json `env` / 레포 루트 파일 | `paths.json` + `machine.json` | 사용자(AI 추천 수용, 2026-12-18) |
| 4 | kit 태그 꼴 | `kits-vX.Y.Z` 하나 / kit마다 / 플러그인 버전에 묶기 | `kits-vX.Y.Z` 하나 | 사용자(AI 추천 수용, 2026-12-18) |
| 5 | kit CI를 어디서 | `kits/**` 경로 필터 워크플로 / 로컬 검증에 넣기 / 수동 발동만 | 경로 필터 워크플로 | 사용자(AI 추천 수용, 2026-12-18) · 트리거 꼴은 지휘 판정(2026-12-19) |
| 6 | dotfiles 프로젝트 설정을 어디에 | 규칙은 루트 `.claude/rules/`에 `paths: home/**`로 · `home/CLAUDE.md` · 검증은 루트 테스트 표 / `home/.claude/` 그대로 | 루트로 | 지휘(2026-12-18, A) |
| 7 | harness-studio로 옮기는 seat(상태판은 2026-12-19 dotfiles/로 옮김, ADR-075)의 사람 이름 | 「사용자」로 바꿈 / 그대로 / 설계 기록만 | 「사용자」로 바꿈 | 사용자(결정 6 적용, 지휘 판정, 2026-12-18) |
| 8 | 경로 계약을 못 읽을 때 식별자 검사 | 통과 + 기록 error / 내보내는 명령만 막기 / 모든 Bash 막기 | 내보내는 명령만 막기 | 사용자(AI 추천 수용, 2026-12-18, 지휘 경유) |

### 결정

1. dotfiles는 `home/`, stack-kits는 `kits/`로 출발 커밋의 트리를 복사해 들인다. 히스토리는 옮기지 않는다. 출발 커밋 sha를 옛 레포 README의 옮김 안내와 PR 본문에 적는다. 옛 레포는 보관한다 (← 고른 안과 버린 안)
2. 자동 받기(launchd 라벨 `local.claude-harness.home-sync`)는 main에 고정한 받기 전용 clone에서 `home/launchd/sync-auto.sh`를 부른다. `home/sync.sh`는 지금 레포 최상위가 `machine.json`의 `syncCheckout`과 다르면 멈추고 그 경로를 알린다. 받기 clone이 main이 아니거나 레포 어디든 안 올린 변경이 있으면 pull 하지 않는다 (← 고른 안과 버린 안 · 상황별 동작)
3. 공개 값(kit 주소 · 태그 접두 · 레포 밖 폴더 이름 · 이 맥 값의 기본값)은 `plugins/claude-harness/paths.json`, 이 맥 값(받기 clone 경로 · 지식 저장소 경로)은 `~/.config/claude-harness/machine.json`에 둔다. 읽는 함수는 `plugins/claude-harness/hooks/lib/paths.py` 하나다. 설치본(상태줄 · daily-hub)은 `machine.json`을 바로 읽고, 받기 clone의 마켓플레이스 파일 `source`로 플러그인 폴더를 찾는다 (← 고른 안과 버린 안 · 상세 설계)
4. kit 태그는 kit 넷에 한 번에 `kits-vX.Y.Z`를 붙인다. 첫 태그는 `kits-v0.7.0`이다. project-new는 `kits.tagPrefix`로 거른 태그 중 가장 높은 버전을 제안한다 (← 고른 안과 버린 안)
5. kit CI는 `.github/workflows/kits.yml` 하나다. `kits/**`를 바꾼 브랜치 push(main 포함)에서 ubuntu 러너로 kit마다 잡을 돌고 `ci-gate`로 묶는다. kit 체크는 `kits/**`나 `kits.yml` 변경이 든 push의 머리 커밋에 붙는다(그 경로를 바꾼 커밋 자체가 아니다). 그 뒤 kits 변경이 없는 push로 PR 머리가 바뀌면 머리에 kit 체크가 없어 머지 가드가 kit CI를 못 본다 — 그때는 `gh run list -R jtwjs/claude-harness --workflow kits.yml --branch <브랜치> -L 1 --json headSha,conclusion`으로 마지막 kit 실행을 보고, 그 `headSha`가 `kits/`를 마지막으로 바꾼 커밋을 품는지 `git merge-base --is-ancestor <그 커밋> <headSha>`로 본다(지휘 판정, 2026-12-19. PR-2 실측: kits 변경 0aa3b15를 담은 첫 push의 머리 23aeee1에 kit 체크 7개 · 0aa3b15에 0개, 그 뒤 kits 변경 없는 push의 머리 8286a7a에 0개). 트리거에 `pull_request`를 쓰지 않는다 — 로컬 검증 스크립트(`plugins/claude-harness/scripts/local_verify.py`)는 그 글자가 든 워크플로가 하나라도 있으면 PR CI가 있다고 보고 `local-test`를 올리지 않아, 모든 하네스 PR이 머지 조건 「PR CI 통과」를 잃는다. 태그 push에서는 돌지 않는다(`branches: ["**"]`). 로컬 검증(`hooks/test.sh`)은 kit 빌드를 돌리지 않는다 (← 고른 안과 버린 안. 트리거 꼴: 사용자 결정 5, 트리거 꼴은 지휘 판정(local-test 조건과의 충돌), 2026-12-19)
6. dotfiles의 프로젝트 규칙은 루트 `.claude/rules/`로 옮기고 `paths:`를 `home/**`로 단다. dotfiles `CLAUDE.md`는 `home/CLAUDE.md`, 검증 명령은 루트 테스트 표(`hooks/test-map.tsv`)의 `home/**` 줄로 옮긴다 (← 열린 질문 7)
7. harness-studio로 옮기는 seat(상태판은 2026-12-19 dotfiles/로 옮김, ADR-075) 코드 · 테스트 · 설계 기록의 사람 이름은 「사용자」로 바꾼다. 여러 설정이 이름으로 부르는 키는 그대로 두고 예외 한 줄을 둔다(PRD 결정 `home-person-name`과 같은 기준). harness-studio에 push 하기 전에 그 브랜치의 이름 grep 0건(예외 키 빼고) (← 열린 질문 9)
8. 식별자 검사 훅이 경로 계약 파일을 못 읽으면(JSON이 아님 · 값 타입이 틀림 · 파일 없음 · 목록 자리를 풀 키(`local` · `local.dir` · `local.privatePatterns`)가 없거나 빔 — 마지막 갈래는 PR-1 리뷰 2회차에서 「못 읽음」에 넣음: 사용자 결정 8의 적용, 지휘 판정, 2026-12-19) 내보내는 명령(`git push` · `gh` PR · 이슈 본문)만 종료 2로 막고, 다른 Bash는 통과시킨다. 막을 때 알림은 계약을 못 읽었다는 사실과 고치는 길을 쓴다. 훅 기록은 `nolist`가 아니라 `error`다. 목록 자리를 모르니 목록을 안 쓰는 사람의 push도 막힌다 — 계약이 깨지는 길(설치 손상 · `CLAUDE_HARNESS_PATHS`)은 드물고, 설계 「검사가 꺼지는 쪽으로 바뀌지 않는다」를 지킨다. ADR-061 결정 8(목록을 못 읽으면 모든 Bash 종료 2)과 달리 내보내는 명령만 막는 것은, 목록을 켠 사람인지 알 수 없어서 모든 사용자의 세션을 멈추지 않기 위해서다 (← 열린 질문 10, PR-1 새 맥락 리뷰 🟡)
9. seat 테스트는 harness-studio로 옮기지 않는다(2026-12-19 더함). (상태판은 2026-12-19 dotfiles/로 옮김, ADR-075) herdr 시험 세션을 띄우던 통합 테스트(`*_herdr.py`) 5개는 지우고, herdr 기능에 기대는 동작 여섯을 harness-studio `seat/HERDR-CHECK.md`의 손 확인 목록으로 남긴다. herdr를 업데이트할 때 한 번 돈다. 나머지 단위 테스트도 옮기지 않는다 — 같은 날 이 레포도 테스트를 지우고 재설계 때 필요한 것만 만들기로 했다(ADR-072). harness-studio의 판정은 문법 검사와 임시 HOME에 `install.sh`다. 결정 기록은 harness-studio `docs/decisions.md`(harness-studio a8e922f에 있음)에도 있다
10. dotfiles의 sync 테스트(`test_sync_*` 5개)는 지우지 않고 dotfiles `tests/`로 옮긴다(2026-12-19 더함). `sync.sh`가 이 맥 설정을 덮어쓰는 길을 지키는 검사는 이것뿐이다. PR-4에서 `home/`으로 같이 들어간다
- 결정 7 적용: seat의 board.json 모델 키(사람 이름이던 것)는 `my_turn`으로, 탭 줄 글자는 「내 차례 N」으로 바꿨다. 이 키를 읽는 코드는 seat.py뿐이라 예외 키로 두지 않았다(지휘 확인, 2026-12-19). 남긴 이름은 GitHub 계정 · 레포 이름(`jtwjs-…`)뿐이다

- 설계 문서 주제: merge-history(1) · sync-checkout(2) · path-contract(3) · kit-tag(4) · kit-ci(5). 결정 6 · 7 · 8은 설계서 「고른 안과 버린 안」 아래 「그 밖의 결정」의 9번 표 7 · 9 · 10이다
- 결정 주체: 1 ~ 5 사용자(AI 추천 수용, 2026-12-18, 지휘 경유) · 6 지휘(2026-12-18, A) · 7 사용자(결정 6 적용, 지휘 판정, 2026-12-18) · 8 사용자(AI 추천 수용, 2026-12-18, 지휘 경유). 그중 「목록 자리 키 없음」 갈래는 사용자 결정 8의 적용, 지휘 판정(2026-12-19). 결정 5의 트리거 꼴(브랜치 push, `pull_request` 없음)은 사용자 결정 5, 트리거 꼴은 지휘 판정(local-test 조건과의 충돌, 2026-12-19) · 9 · 10 사용자(AI 추천 수용, 2026-12-19, 지휘 경유)

### 대안

- 경로를 바꾼 히스토리를 머지 커밋으로(1): 버린 이유: 머지 가드는 squash만 바른 꼴로 받아(ADR-042 D3) 가드 예외를 한 번 열어야 하고, `git filter-repo`가 이 맥에 없다 (← 대안 비교)
- 개발 checkout에서 받기(2): 버린 이유: 15분마다 개발 중 브랜치 · 안 올린 변경 위에서 pull 한다 (← 대안 비교)
- 마켓플레이스 clone에서 받기(2): 버린 이유: Claude Code가 그 clone을 덮어써 이 맥 설정을 내보낼 자리가 없다 (← 대안 비교)
- settings.json `env`(3): 버린 이유: launchd 잡이 못 읽고, 이 맥 경로가 공개 레포 settings.json에 들어간다 (← 대안 비교)
- 레포 루트 파일(3): 버린 이유: 설치된 플러그인 캐시에 없어 못 읽는다 (← 대안 비교)
- kit마다 태그 · 플러그인 버전에 묶기(4): 버린 이유: 태그가 늘거나, kit이 안 바뀐 릴리스도 새 ref가 된다 (← 대안 비교)
- 로컬 검증에 kit 검증 넣기(5): 버린 이유: Gradle · Testcontainers · Playwright를 맥에서 매번 돌린다 (← 대안 비교)
- 수동 발동만(5): 버린 이유: kit PR에 기계 신호가 없어 깨진 뼈대가 태그로 나갈 수 있다 (← 대안 비교)
- `home/.claude/` 그대로(6): 버린 이유: 레포 루트가 아닌 `.claude/`의 규칙은 실리지 않을 수 있다(추정) (← 열린 질문 7)

### 결과

- 얻는 것: 머지 가드 · squash 흐름을 그대로 쓴다. 개발과 받기가 서로 안 건드린다. 공개 레포에 이 맥 경로가 안 들어가고, 경로가 바뀌면 고칠 곳이 계약 파일 한 곳이다. kit을 바꾼 push에 기계 신호가 생긴다(PR 머리에 늘 붙지는 않는다, 결정 5) (← 트레이드오프)
- 잃는 것: `home/` · `kits/` 파일의 `git blame`은 합친 커밋에서 멈춘다. 같은 레포 clone이 맥에 둘이 되고, 이 맥 설정을 내보낸 변경은 받기 clone에서 브랜치 · PR로 올린다. 읽는 쪽이 파일 둘을 합쳐 읽는 함수가 하나 생긴다. kit 하나만 고쳐도 네 kit이 새 태그를 받는다. ADR-034의 「PR CI 없음」에 예외가 하나 생긴다. kit을 고친 PR의 머리가 kits 변경 없는 push로 바뀌면 머지 가드가 kit CI를 못 봐서, 머지 전에 사람이 마지막 kit 실행이 `kits/` 마지막 변경을 품는지 본다(결정 5, 2026-12-19 고침) (← 트레이드오프)
