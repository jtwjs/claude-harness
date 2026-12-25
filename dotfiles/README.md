# dotfiles

> 이 폴더는 2026-12 claude-dotfiles(646a65b)에서 옮겨 왔다.
> 옛 히스토리는 claude-dotfiles 레포에 있다.

세 폴더의 관계는 [루트 README](../README.md#폴더-셋의-관계)에 있다.

내 맥의 Claude Code 환경을 다른 맥에서도 그대로 쓰기 위한 폴더다. 명령은 `dotfiles/sync.sh` 하나다.

## 빠른 시작

새 맥에서 Claude Code를 설치하고 한 번 로그인한 뒤([설치 방법](https://code.claude.com/docs/en/setup)) 실행한다. 상태줄 3줄째는 `python3`가 필요하다(Xcode 명령줄 도구의 `/usr/bin/python3`로 충분).

```bash
brew install jq oven-sh/bun/bun
brew install herdr     # 지휘 자리 seat.py · herdr 연동 SessionStart 훅
brew install gh        # seat.py · 하네스(인증은 아래 체크리스트의 gh auth login)
brew install --cask ghostty         # ghostty/config.ghostty를 받는 터미널
# Node(npx)는 `npx skills`로 스킬을 더 받을 때만 필요하다(설치 방법은 자유, brew · nvm 등)
brew install --cask font-d2coding   # Ghostty 한글 글꼴(ghostty/config.ghostty)
bun add -g ccstatusline@2.2.19
curl -fsSL https://plannotator.ai/install.sh -o /tmp/pn-install.sh && bash /tmp/pn-install.sh --minimal --verify-attestation   # plannotator 바이너리만(훅·설정은 플러그인이 맡는다)
git clone https://github.com/jtwjs/claude-harness <받기 clone 자리>   # 자동 받기 전용. 개발 checkout과 다른 폴더
mkdir -p ~/.config/claude-harness   # 비공개 목록 자리: ~/.config/claude-harness/company-patterns
<받기 clone 자리>/dotfiles/sync.sh --first
```

## 무엇이 들었나

| 옮기는 것 | 레포 위치 |
|---|---|
| 상태줄 3줄: ① 모델·컨텍스트·5시간·주간 사용량 ② worktree·브랜치·변경·세션 이름 ③ SDD 진행·마지막 요청(지휘 자리면 트랙 요약) | `ccstatusline/settings.json`, `claude/statusline-*` |
| effort(기본 모델 `model`은 맥마다 따로 둬서 안 넣는다), Opus 5.5 자동 압축 400k(2026-10-31), 전체 화면 TUI, 알림 토글(푸시 둘 다 끔), 미리 허용한 명령 | `claude/settings.json` |
| 한국어 답변 훅: 세션이 영어로 쓰면 한국어로 돌아오게 알린다(판정 · 예외 · 한계는 파일 머리 주석). 나르는 목록에 처음 더한 받기에서는 설정만 깔리고 파일이 빠진다. `sync.sh`를 한 번 더 돌리면 켜진다 | `claude/hooks/korean-reply.py`, `claude/settings.json` |
| 플러그인 4개 켬: claude-harness, karpathy-skills, claude-md-management, plannotator (understand-anything은 등록만, 꺼 둠) | `claude/settings.json` |
| 전역 `CLAUDE.md` | `claude/CLAUDE.md` |
| output style (`finn-brief` 등) | `claude/output-styles/` |
| `npx skills`로 받은 스킬: find-skills 등 | `agents/skills/` |
| 두 폴더에 다 있는 스킬: 내용이 같으면 `agents/skills/`에만 두고 `~/.claude/skills`에는 링크로 잇는다. `plannotator-annotate` · `-inbox` · `-last` · `-review`는 사본이 아니다. plannotator 설치기가 Claude용과 공용을 다르게 깔아서 두 벌을 둔다 | `agents/skills/`, `claude/skills/` |
| MCP 서버 context7(원격 주소, 키 없이 붙는다). 물을 때 라이브러리 번호와 버전을 같이 적으면(예: `/vercel/next.js` 15) 라이브러리 찾기를 건너뛴다 | `claude/mcp-servers.json` |
| herdr 설정(자체 알림 · 소리 끔) → `~/.config/herdr/config.toml` | `herdr/config.toml` |
| Ghostty 설정(글꼴) → `~/.config/ghostty/config.ghostty` | `ghostty/config.ghostty` |
| 지휘 자리 스크립트 `up` · `track` · `board` → `~/.config/herdr/seat/seat.py` | `herdr/seat/seat.py` |
| 셸 alias 7개 → `~/.config/zsh/aliases.zsh`. `~/.zshrc`에 부르는 줄이 없으면 받기 때 끝에 한 줄 더한다(아래 「셸 alias」) | `zsh/aliases.zsh` |
| herdr 연동 SessionStart 훅 줄(herdr가 Claude 세션을 칸에 잇는다). 훅이 부르는 `~/.claude/hooks/herdr-agent-state.sh`는 herdr가 관리하는 파일이라 옮기지 않고, 새 맥에서 `herdr integration install claude`로 깐다 | `claude/settings.json` |

옮기지 않는 것: autoMode 규칙(회사 정보 포함), aside-browser 스킬(Aside 앱 관리), 로그인·대화 기록·캐시, claude.ai 커넥터와 동기화 스킬(계정에 따라온다), 아래 키 3개.

자동화 잡·launchd·상태 파일·메모리·아티팩트 원본은 회사 식별자가 섞여서 비공개 레포 `jtwjs/claude-env-private`가 맡는다(`bootstrap.sh`).

## 새 맥 · 새 Claude 계정 체크리스트

```
1. Claude Code 설치 → claude 로그인(구독 계정. launchd의 claude -p 도 이 로그인으로 돈다)
2. 위 빠른 시작 → ./sync.sh --first
   회사 식별자 목록 ~/.config/claude-harness/company-patterns 를 만든다(없으면 sync.sh가 회사 식별자 검사를 건너뛴다)
   herdr를 쓰면 → herdr integration install claude (settings 의 SessionStart 훅이 부르는 스크립트를 깐다)
3. gh auth login(개인 jtwjs + 새 회사 계정) → claude-env-private clone → ./bootstrap.sh (새 회사는 portable 만 · 같은 회사 기기 교체는 --company <이름>)
4. claude.ai 커넥터 다시 연결: Slack · Atlassian · GitBook · Claude Docs · Chrome 확장
5. 확인: claude -p 로 Slack 자기 DM 1건 → 오면 루틴·자동화 잡이 돈다
6. 새 계정이면 아티팩트를 claude-env-private/artifacts 에서 다시 올린다(URL이 바뀜 → map.tsv)
7. vault·작업 레포 clone(repos.tsv), 레포별 .env 는 env-keys.md 키 이름 보고 비밀번호 관리자에서 채운다
```

확인 생략 키 3개 `skipDangerousModePermissionPrompt`, `skipAutoPermissionPrompt`, `remoteControlAtStartup`는 필요하면 새 맥의 `~/.claude/settings.json`에 직접 넣는다.

## 어떻게 도나

```
./sync.sh
  이 맥 → 레포로 내보낸다. 변경이 생겼나?
    예     → 원격 main과 모두 똑같은가?
               예     → 되돌리고, 견준 그 커밋을 받는다 → 이 맥에 적용 → Claude Code 재시작
               아니오 → 그대로 두고 멈춘다. git diff 확인 → commit·push → 다시 ./sync.sh
    아니오 → git pull → 이 맥에 적용 → Claude Code 재시작
```

내보내기 전부터 있던 안 올린 변경도 같은 법으로 본다. 파일의 내용 · 실행 권한 · 새 파일 · 지운 파일을 모두 견준다. 하나라도 다르거나, 스테이징된 것이 있거나, `.gitignore` · `.gitattributes`가 바뀌었거나(원격과 똑같아도), 원격에 닿지 못하면 아무것도 되돌리지 않고 까닭 한 줄과 함께 멈춘다. 같은 것만 골라 되돌리지 않는다. 손으로 돌릴 때도 같다.

예외가 하나 있다. 내보내기가 멈추면(변경 검사 · 비밀값 검사) 내보낸 파일이 받기 clone에 남는다. `sync.sh`는 내보낸 직후의 작업 트리를 해시 하나로 `dotfiles/.export-left`(git이 무시한다)에 적어 둔다. 다음에 시작할 때 작업 트리의 해시가 그대로면 멈추지 않고 다시 내보낸다. 이 맥의 값이 원래대로 돌아왔으면 남은 변경이 그때 사라지고 이어서 받는다. 그 사이 누가 한 글자라도 고쳤거나 새 파일을 뒀거나, 기록을 못 읽으면 위와 같이 멈춘다. `--first`는 내보내기를 안 돌려서 이 예외를 쓰지 않는다. 내보내기가 도중에 죽어도(파일 복사 실패 등) 끝날 때 같은 기록을 남긴다. 강제 종료나 전원 차단으로 죽은 내보내기는 기록이 없어 사람이 푼다. `sync.sh`가 도는 몇 초 사이에 받기 clone에서 고친 내보내기 대상 파일은 내보내기가 만든 것으로 적혀 다음 실행에서 덮인다.

herdr · Ghostty 설정, 상태판(`seat.py`), 셸 alias는 레포가 정본이라 레포에서 고치고 `./sync.sh`로 받는다(맥에서 고치면 다음 sync 때 diff로 묻는다). `claude/` · `agents/`와 방향이 반대다.

`--first`는 내보내기를 건너뛰고 받기만 한다. `--yes`는 실행되는 설정 확인(y/N)을 묻지 않고 적용한다(자동 받기가 쓴다). 둘은 같이 쓸 수 있다. 같은 레포에서 `sync.sh`가 이미 돌고 있으면 둘째는 바로 끝난다(종료 75). 재시작 후 플러그인이 안 보이면 `/reload-plugins`, 설정 출처는 `/status`로 본다.

모델 선택이나 슬래시 명령(effort · autocompact 등)으로 바꾼 값은 `settings.json`의 `modelSettings`에 직접 써질 수 있어(추정) 내가 고치지 않은 변경이 diff에 섞일 수 있다. 모르는 변경이 보이면 커밋 전에 확인한다.

## 자동 받기

하네스 레포 PR이 main에 머지되면 이 맥이 스스로 받는다. launchd `local.claude-harness.dotfiles-sync`가 15분마다(그리고 로그인 때) 받기 전용 clone의 `dotfiles/launchd/sync-auto.sh`를 부른다.

```
sync-auto.sh
  git fetch origin main  (실패하면 기록만, 알리지 않는다: 오프라인일 때 알림이 쌓이지 않게)
  원격 main이 이 맥보다 앞섰나?
    아니오 → 아무것도 하지 않는다
    예     → 레포가 main인가? 아니면 알린다
             dotfiles/sync.sh --yes  (확인 y/N만 건너뛴다. 비밀값 검사 · 변경 검사는 그대로)
               안 올린 변경이 원격 main과 모두 똑같으면 되돌리고 이어서 받는다. 하나라도 다르면 그대로 두고 멈춘다
             실패(내보내기 멈춤 · 안 올린 변경 · pull 실패 · 비밀값 검사 등) → 맥 알림 + 기록
```

- 기록은 `~/Library/Logs/claude-harness-dotfiles-sync.log`다. 같은 실패가 이어지면 알림은 한 번만 뜨고, 받기에 성공하면 다시 알린다.
- 레포 작업 트리에 원격 main과 다른 안 올린 변경이 있으면 받지 않고 알린다. export가 그 수정을 덮어 지우기 때문이다. 모두 똑같으면(승인된 설정을 이 맥에 먼저 깐 때) 되돌리고 이어서 받는다. 지난 내보내기가 남긴 그대로인 변경은 다시 내보내 푼다(위 「어떻게 도나」의 예외).
- 새 커밋을 1시간 넘게 못 받으면 상태판의 「볼트와 릴리스」에 「설정 자동 받기 멈춤」이 보인다. 맥이 자다 깨면 다음 받기(15분 안)까지 잠깐 보일 수 있다.
- 자동 받기는 커밋 · push를 하지 않는다. 「내보내기 멈춤」이나 「안 올린 변경」 알림이 오면(내보내기 멈춤 뒤 받기 clone을 더 고쳤으면 뒤의 글로 바뀐다) 레포의 변경을 확인해 손으로 commit · push한다. 그 뒤 다음 주기에 다시 받는다.
- 오가는 키를 목록에서 빼는 PR은 맥마다 옛 `sync.sh`가 받는다. 그 키의 값이 레포와 다른 맥은 그 PR을 받다가 「내보내기 멈춤」으로 멈춘다. 그때 한 번만 손으로 푼다: 받기 clone에서 `git diff`로 남은 것이 그 키뿐인지 보고 `git checkout -- dotfiles` 뒤 `dotfiles/sync.sh --first`를 돌린다. `--first`는 내보내기를 건너뛰어, 이 맥에서만 바꾼 다른 오가는 값(`effortLevel` · 스킬 등)을 레포 값으로 덮는다.
- 손으로 `./sync.sh`를 돌리면 지금처럼 확인을 묻는다.

켜기(받기 clone 최상위 폴더에서 한 번. `__REPO__`는 받기 clone 최상위 경로다):

```bash
sed "s|__REPO__|$PWD|" dotfiles/launchd/local.claude-harness.dotfiles-sync.plist > ~/Library/LaunchAgents/local.claude-harness.dotfiles-sync.plist
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/local.claude-harness.dotfiles-sync.plist
```

끄기: `launchctl bootout gui/$(id -u)/local.claude-harness.dotfiles-sync` 뒤 plist 파일을 지운다. 이 launchd는 회사 식별자가 없어 이 레포에 둔다(다른 자동화 잡은 `claude-env-private`).

옛 claude-dotfiles 레포로 받던 맥의 전환 절차는 이 폴더를 들인 PR(#260)에 있다.

## 상태판

지휘 자리를 만들고 트랙 상태를 그리는 프로그램이다. `herdr/seat/seat.py`를 고치고 `./sync.sh`로 받는다.

- 고친 뒤에는 레포 최상위에서 `bash scripts/syntax-check.sh`를 돌린다. herdr를 업데이트하면 `herdr/seat/HERDR-CHECK.md`를 한 번 돈다.
- 고친 PR이 머지되면 자동 받기가 묻지 않고 깐다. 떠 있는 상태판과 보는 칸은 깔린 `seat.py`가 바뀐 것을 보고 스스로 새 코드로 다시 뜬다. 보는 칸은 다시 뜨면 첫 탭으로 돌아간다. 새 코드가 안 돌면 옛 코드로 돌면서 「새 코드 못 읽음 · 옛 코드로 도는 중」을 보인다.
- `sync.sh`가 바뀐 PR(동기화 목록 `CONFIG_FILES`를 바꾼 PR 포함)은 main에 다음 커밋이 올 때까지 옛 동작으로 남는다. 처음 받는 동기화는 옛 `sync.sh`로 돌고, 자동 받기는 새 커밋이 있을 때만 돌기 때문이다. 바로 받으려면 `sync.sh`를 한 번 더 돌린다.
- 아래 칸의 키: 탭은 Tab(다음) · Shift+Tab(이전)으로만 바꾼다. → 들어가기(Enter), ← 나오기(Esc). 워크트리 · 지휘 대기 · 실수노트 탭에서 ↑ ↓ 줄 고르기 · → 고른 줄의 전체 글 펴기 · ← 접기 · Enter 펴기와 접기, 메모리 탭은 프로젝트 · 노트 · 문서 세 층이고 → 한 층 들어가기 · ← 한 층 나오기 · ↑ ↓ 프로젝트와 노트 층에서는 고르기, 문서 층에서는 내용을 한 줄씩 넘기기 · x 다음 y 노트와 문서 층에서 그 노트를 휴지통으로 보내기, 지휘 대기 탭에서 d 「남은 것」과 「끝난 것」 바꾸기, 트랙 · 사용량 탭에서 ↑ ↓ 한 줄씩 넘겨 보기, 숫자는 첫 탭에서 그 줄의 Inbox 스레드 열기, q 끝
- 탭은 상태판 · 트랙 · 워크트리 · 메모리 · 지휘 대기 · 실수노트 · 사용량 차례로 일곱이다.
- 트랙 탭은 모든 트랙을 접지 않고 보인다. 대기 트랙도 칸 줄까지 보인다. 탭 이름의 수는 칸 없는 트랙까지 센 것이고, 못 읽었으면 `?`다.
- 워크트리 탭은 지휘 설정의 레포마다 워크트리의 하는 일 · 뒤처짐 · 안 올림 · 환경 파일 · 서버를 한 표로 보인다. 눈여겨볼 칸만 노랗고 못 읽은 값은 「모름」이다. 줄을 펴면 원본과 다른 환경 파일의 이름이 나오고 값과 변수 이름은 안 나온다. 보기만 한다. 워크트리를 지우는 키는 없다.
- 메모리 탭은 Claude Code가 프로젝트마다 쌓은 메모리 노트와 고른 노트의 내용을 보인다. 노트 층이나 문서 층에서 `x`를 누르고 5초 안에 `y`를 누르면 그 노트가 휴지통으로 가고, 같은 폴더의 `MEMORY.md`에서 그 노트의 줄이 빠진다. 아래 칸이 파일을 바꾸는 것은 이것 하나다. 휴지통에서 되돌려도 `MEMORY.md`의 줄은 돌아오지 않는다.
- 실수노트 탭은 지휘 폴더의 `misses.md`에서 프로그램으로 아직 못 막은 실수를 묶음 셋으로 보인다. 탭 이름의 수 뒤에 `?`가 있으면 원장에 못 읽은 줄이 있다. 여기 있는 실수를 막는 부탁은 지휘 대기 탭에서 빠진다.
- 사용량 탭은 대화 기록에서 센 최근 7일과 그 전 7일을 견준다. 상태판이 뒤에서 5분마다 센다. 2배 넘게 나빠진 것이 있으면 탭 이름에 `!`가 붙고 「살펴볼 것」에 해 볼 것과 같이 보인다. 돈은 세지 않는다.

위 상태판은 위에서부터 막힌 것과 경고(있을 때만) → 일하는 트랙 → 진행 → 끝난 일 → 이 맥이다. 안 끝낸 부탁과 다시 확인하기로 한 것은 지휘 대기 탭에, 못 막은 실수는 실수노트 탭에 있다. 지휘 대기 탭에서 `d`를 누르면 최근 7일에 끝난 부탁과 약속이 늦게 끝난 것부터 보이고, 줄을 펴면 맡긴 글 · 끝난 시각 · 어떻게 끝났는지가 보인다. 탭 이름의 수는 남은 부탁만 센다.

지휘 대기 탭의 「남은 것」 맨 아래에는 「옮긴 것」이 있다. 다른 줄로 옮긴 부탁과 약속의 옮긴 날 · 제목 · 간 곳이다. 간 곳은 열린 부탁이나 약속의 제목, 도는 트랙의 이름이다. 못 찾으면 「장부 12번 줄」처럼 줄 번호로 보인다. 줄을 펴면 맡긴 글과 간 곳이 다 보인다.

### 트랙의 차례

「일하는 트랙」은 급한 트랙 → 도는 트랙 → 칸 없는 트랙 → 대기 트랙 차례다. 제목의 수는 대기를 따로 센다(「일하는 트랙 3 · 대기 1」). 트랙마다 이름 줄이 있고 그 아래에 칸 줄이 있다. 칸 없는 트랙과 대기 트랙은 한 줄이다.

급한 트랙은 아래 넷 가운데 하나라도 맞는 트랙이다. 급한 트랙을 한 줄로 접으면 급한 까닭이 상태말로 보인다. 여럿이면 표에서 위에 있는 것이 보인다.

| 상태말 | 언제 |
|---|---|
| 🔴 승인 창 | 칸에 승인 창이 떠 있다 |
| 막힘 | 막힌 step이 있거나, 지휘 장부의 「막힌 것」에 그 트랙이 있다. 시간은 안 붙는다 |
| 답 기다림 | 이어진 Inbox 스레드에 열린 질문이 있고, 일하는 칸이 없다 |
| 멈춤 | 시간 초과로 알린 칸이 아직 쉬고 있다. 대기 트랙에는 안 붙는다 |

### 칸 높이가 모자랄 때

다 들어갈 때까지만 아래 차례로 줄인다. 줄인 뒤 자리가 남으면 빈 줄을 되돌린다.

1. 빈 줄을 뺀다.
2. 「끝난 일」을 오래된 것부터 뺀다.
3. 「순서 밖 일」을 뺀다.
4. 도는 트랙을 아래부터 한 줄로 접는다.
5. 「이 맥」의 뒷줄, 볼트에 덜 적음, 못 읽은 줄을 뺀다.
6. 막힌 것과 날짜 지남의 둘째 줄부터 뺀다.
7. 「진행」을 아래부터 뺀다.
8. 한 줄인 트랙을 아래부터 뺀다. 뺀 수는 「트랙 2개 더」로 보인다.
9. 급한 트랙을 아래부터 한 줄로 접는다.

그래도 넘치면 위에서부터 보이고 「급한 트랙 1개 · 급한 줄 2개 더 있음」으로 남은 수를 적는다. 「이 맥」의 첫 줄은 늘 남는다. 3 · 5 · 6 · 7에서 뺀 것의 이름은 「높이 모자라 숨김」에 적는다. 접히거나 빠진 트랙은 보는 칸의 트랙 탭에 다 있다.

### 트랙을 대기로 두기

일부러 멈춘 트랙은 대기로 적는다. 대기 트랙은 오래 쉬어도 시간 초과로 알리거나 지휘를 깨우지 않는다. 승인 창 알림은 그대로 난다.

```
python3 ~/.config/herdr/seat/seat.py hold sample-list        # 대기로 적는다
python3 ~/.config/herdr/seat/seat.py hold sample-list --off  # 대기를 푼다
```

- 트랙 이름은 전체 이름, 레포 이름을 뗀 짧은 이름, 지휘 장부의 이름 가운데 하나로 쓴다.
- 떠 있는 트랙에서 못 찾거나 둘 이상이 맞으면 아무것도 적지 않고 종료 코드 2로 끝난다. 적었거나 이미 그 상태면 0이다.

대기를 푸는 길은 셋이다. 풀리면 그때부터 시간 초과를 다시 잰다.

1. `--off`를 부른다.
2. 그 트랙의 새 세션을 띄운다.
3. 대기로 적은 뒤 한 번 쉰 칸이 다시 2분 넘게 이어서 일한다. 적을 때 하고 있던 일은 세지 않는다.

### 지휘를 깨우는 때

상태판은 지휘가 쉬고 입력 줄이 비었을 때만 글을 넣는다. 아니면 미룬다. 한 번 화면을 그릴 때 하나만 넣고, 차례는 아래 표와 같다.

| 넣는 글 | 언제 |
|---|---|
| `[seat] timeout …` | 트랙이 정한 시간(`--timeout-min`) 넘게 쉰다 |
| `[seat] sync …` | 설정 자동 받기가 멈췄다 |
| `[seat] cleanup …` | 지울 폴더가 새로 생겼다 |

- 자동 받기는 새 커밋을 1시간 넘게 못 받은 것을 GitHub 조회 네 번이 이어서 볼 때 깨운다. 조회는 5분마다 한다. 받는 폴더의 커밋이 최근 100개에 없어 「모름」일 때도 네 번을 센다. 실패한 조회는 세지 않는다.
- 같은 멈춤으로는 상태판을 다시 켜도 또 깨우지 않는다. 받는 폴더의 커밋이 바뀐 뒤 다시 멈추면 깨운다.
- 지울 폴더는 PR이 머지된 임시 워크트리(폴더 이름에 `-tmp-`)와 phase 워크트리(브랜치에 `--`)만 센다. 역할 워크트리는 머지돼도 다음 일에 다시 써서 세지 않는다. 「이 맥」 줄의 「지울 폴더 1」도 이 수다.

### 진행과 끝난 일

「끝난 일」은 지휘 설정의 레포에서 최근에 머지된 PR 셋이다. 오늘 것은 시각, 앞의 것은 날짜가 붙는다. 없으면 이 묶음이 없다.

「진행」은 지휘 폴더의 `docs/order.md`를 읽는다. 파일이 없으면 이 묶음이 없고, 표를 못 읽으면 「순서 모름」과 이유가 보인다. 표는 이렇게 쓴다.

```
## 지금 하는 묶음 — 예시 묶음

| 순서 | 단계 | 짧은 이름 | 할 일 | 트랙 |
|---|---|---|---|---|
| 1 | | 준비 | [[예시 할 일]] | |
| 2a | 옮기기 | 목록 옮기기 | [[예시 옮기기]] | sample-list |
| 2b | | 그림 옮기기 | [[예시 옮기기]] | sample-image |
| 3 | | 정리 | [[예시 정리]] | |
```

「단계」와 「트랙」 칸은 없어도 된다. 칸은 머리 이름으로 찾아서 「순서」만 맨 앞이면 차례는 상관없다.

상태는 여기에 쓰지 않는다. 표식은 두 곳에서 온다.

- 「트랙」 칸이 빈 줄: 「할 일」 칸에 링크한 노트의 `status`(🔥 → 🟡 · ✅ → ✅ · 🧊 → ⬜ · 💤 → 💤). 링크가 없거나 노트를 못 읽으면 ❔다. 「지휘가 직접」처럼 트랙 이름이 아닌 글이 든 칸도 빈 칸으로 본다. PR이 머지돼도 노트의 `status`를 바꿀 때까지 🟡로 남는다.
- 「트랙」 칸이 찬 줄: 지휘 장부(`ledger.jsonl`)의 그 트랙. 열려 있으면 🟡, 닫혔으면 ✅, 장부에 없거나 그만둔 것뿐이면 ⬜다. 장부를 못 읽으면 ❔다. 장부에 깨진 줄이 있는데 그 이름을 못 찾아도 ❔다.
- 「트랙」 칸에는 한 번 쓴 트랙 이름을 다른 일에 다시 적지 않는다. 예전에 같은 이름으로 닫힌 트랙이 있으면 그 줄이 끝으로 보인다.

상태판은 큰 단계를 띠 한 줄로 보이고, 그 밑에 단계 이름을 적는다. 「목록 옮기기」가 끝났고 「그림 옮기기」를 하는 중이면 이렇게 보인다.

```
진행  예시 묶음                                                               1/3
  ▆▆▆▆▆▆▆▆▆▆▆▆▆▆▆▆▆▆▆▆▆▆ █████████████████████████████████ ▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂
  끝난 단계 1개          옮기기                                        다음: 정리
```

- 띠의 칸 하나가 단계 하나다. 끝난 단계는 흐린 `▆`, 지금 단계는 더 넓은 청록 `█`, 나머지는 흐린 `▂`다. 칸이 좁아 띠를 못 그리면 지금 단계의 이름만 보인다.
- 띠 밑에는 끝난 단계 수 · 지금 단계 · 「다음: 」과 다음 단계의 이름이 있다. 다음 단계의 상태를 모르면 이름 뒤에 「모름」이 붙는다. 자리가 모자라면 「다음: 」을 먼저 빼고, 그래도 지금 단계의 이름과 닿으면 다음 단계의 이름도 뺀다. 지금 단계가 여럿이면 첫 단계의 이름 뒤에 「외 n개」가 붙는다.
- 지금 단계는 🟡인 일이 있거나, 작은 일의 상태가 서로 다른(일부만 끝난 것 등) 단계다. 묶음에 그런 단계가 하나도 없으면, 안 끝난 첫 단계가 ❔일 때 그 단계를 지금 단계로 보인다.

| 「지금 하는 묶음」 표 | 상태판 |
|---|---|
| 「짧은 이름」 칸 | 단계나 작은 일의 이름. 없거나 `—` · `-`면 순서 칸 글자 |
| 순서 값이 같은 줄 | 같이 도는 일. 띠의 칸 하나이고, 이름을 「 · 」로 잇고 하나로 센다. 다 끝나야 끝난 단계다 |
| `2a` · `2b` | 단계 하나로 세고 띠의 칸도 하나다. 작은 일의 이름은 따로 안 보인다 |
| 「단계」 칸 | `2a` · `2b`를 묶은 단계의 이름. 그 줄들 가운데 처음 찬 값이고, 다 비었으면 첫 줄의 짧은 이름이다. 다른 줄에서는 쓰지 않는다 |
| 숫자로 시작하지 않는 순서(`D17`) | 「순서 밖 일」 줄. 하는 중이거나 모르는 것만 보인다. 전체 수에 안 넣는다 |
| `2+` | 띠에 보이지만 전체 수에 안 넣는다 |

막힌 것 · 날짜 지난 약속 · 볼트에 덜 적음 · 못 읽은 줄 · 칸 없는 트랙은 지휘 장부의 현황에서 온다.

- 깔린 하네스 플러그인의 `track_ledger.py state`가 계산한 값이다. 플러그인이 없으면 「장부 못 읽음」과 이유가 보인다.
- 장부 · `misses.md` · 할 일 노트 · 플러그인이 바뀌면 10초 남짓에 바뀐다. GitHub 쪽만 바뀌면 5분까지 걸린다.
- 칸이 떠 있는 트랙의 PR과 할 일 상태는 그 트랙의 이름 줄에 붙는다.
- 떠 있는 트랙과 장부의 트랙은 트랙 이름 → 워크트리 폴더 이름 → 브랜치 이름 차례로 글자가 같은 것을 찾아 잇는다. 하나로 정해질 때만 잇는다. 못 이으면 이름 줄에 「장부 이름 못 찾음」이 붙는다.

### CPU와 메모리

CPU와 메모리는 두 곳에 보인다. 못 읽은 값은 「모름」이다.

- 트랙 칸 줄과 「이 맥」 줄: 그 세션과 자식 프로세스가 쓰는 양이다. 트랙 칸 줄은 오른쪽 끝의 CPU · 메모리 열에, 「이 맥」 줄은 지휘와 트랙 세션의 메모리 합으로 보인다. 칸이 좁으면 메모리 → CPU → 단계 차례로 열이 빠진다.
- herdr 탭 줄 오른쪽: 맥 전체 값이다. 메모리는 앱 메모리(비울 수 있는 것은 뺌) + 고정 + 압축을 더한 값이고 파일 캐시는 넣지 않는다. 맥의 메모리가 모자랄 때만 맨 앞에 「메모리 모자람」이 붙는다. 탭 줄이 좁으면 메모리 · CPU · 「메모리 모자람」 순서로 빠진다.

## 셸 alias

자주 치는 명령을 줄인다. git alias는 두지 않는다(oh-my-zsh git 플러그인이 준다). 고칠 때는 `zsh/aliases.zsh`를 고치고 `./sync.sh`로 받는다.

| alias | 원래 명령 | 하는 일 |
|---|---|---|
| `c` | `claude` | Claude Code 새 세션을 연다 |
| `cr` | `claude --resume` | 지난 세션 목록에서 골라 이어서 연다 |
| `cc` | `claude -c` | 이 폴더의 가장 최근 세션을 바로 이어서 연다 |
| `sv` | `python3 ~/.config/herdr/seat/seat.py view` | herdr 지휘 자리의 보는 칸(탭: 상태판 · 트랙 · 워크트리 · 메모리 · 지휘 대기 · 실수노트 · 사용량)을 띄운다 |
| `sb` | `python3 ~/.config/herdr/seat/seat.py board --conductor conductor --timeout-min 15 --interval 2` | 지휘 세션용 상태판을 띄운다. 2초마다 갱신하고 15분 조용하면 알린다. 경고 · 막힌 것 · 날짜 지남이 있으면 맨 위에 보이고, 그 아래가 일하는 트랙 → 진행 → 끝난 일 → 이 맥이다 |
| `nu` | `nvm use` | 폴더의 `.nvmrc`에 적힌 Node 버전으로 바꾼다 |
| `pf` | `pnpm --filter` | 모노레포에서 패키지 하나만 골라 pnpm 명령을 돌린다 |

`cc`는 대화형 셸에서 시스템 C 컴파일러 `cc`를 가린다. 스크립트 · Makefile은 alias를 읽지 않아 영향이 없다. 셸에서 컴파일러를 부를 때는 `command cc`로 친다.

## 원칙·안전장치

- 비밀값(API 키·토큰 모양)이나 회사 식별자가 보이면 `sync.sh`가 멈춘다. 회사 식별자 목록은 공개 레포에 두지 않고 `~/.config/claude-harness/company-patterns`(한 줄에 정규식 하나, 빈 줄 · 주석 줄 · 줄 앞뒤 공백 · CRLF · BOM 없이)에 둔다. 파일이 비었거나 빈 줄 · 줄 앞뒤 공백 · CR · BOM이 있으면 멈추고, 파일을 읽을 수 없거나 정규식 문법이 틀리면(대부분의 문법 오류) grep 오류로 멈춘다. 이 파일이 없으면 회사 식별자 검사만 건너뛴다.
- `.gitignore` 허용 목록에 있는 것만 올라간다.
- 훅·권한·플러그인·상태줄·MCP가 바뀌면 diff를 보여 주고 [y/N] 확인 뒤에만 적용한다. 자동 받기(`--yes`)만 이 확인을 건너뛴다. 머지된 PR의 실행 설정이 사람 눈 없이 깔리는 대가를 받아들였다(`sync-auto-2026-12-18` 작업의 결정).
- 받기는 이 맥에 이미 있는 MCP 서버의 값을 바꾸지 않고 알리기만 한다. 레포의 값이 바뀌면 그 변경을 받은 뒤 맥마다 한 번 손으로 바꾼다. 안 바꾸면 다음 받기가 멈춘다. 그때 멈춤 안내대로 commit하면 레포가 옛 값으로 되돌아간다. context7은 `claude mcp remove --scope user context7` 다음에 `claude mcp add-json --scope user context7 '{"type":"http","url":"https://mcp.context7.com/mcp"}'`로 바꾼다.
- 적용 전 원래 파일을 `~/.claude/backups/dotfiles-날짜/`에 백업한다.
- 홈 경로는 `__HOME__`으로 저장해 사용자 이름이 다른 맥에서도 맞는다.

## 관리자용

- 첫 적용 뒤 Claude Code가 설정 형식을 바꿔(예: `opus` → `opus[1m]`) 다음 `./sync.sh`가 멈출 수 있다. 버릴 거면 `git checkout -- .`, 맞으면 commit·push 한다.
- 상태줄 스크립트를 추가하면 `sync.sh`의 `STATUS_SCRIPTS`에, 그 밖의 단일 파일은 `EXTRA_FILES`에 넣는다. 안 넣으면 export도 import도 안 된다.
- 하네스 스크립트를 부르는 파일은 그 스크립트가 하네스 레포 main에 머지되고 받기 clone이 받은 뒤에야 돈다. 하네스가 없으면 그 조각만 비고 오류는 내지 않는다.
- 테스트는 레포 최상위에서 `python3 -m unittest discover -s dotfiles/tests -p 'test_*.py'`로 돈다. sync.sh 테스트와 상태판 테스트(`test_seat.py`)다. 상태판이 바뀐 PR에서는 `scripts/local-verify.sh`도 상태판 테스트를 돌린다.
