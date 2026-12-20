# Step 2: sync-same-changes

## 읽어야 할 파일

- dotfiles/sync.sh: `clean_main` · 잠금 · 2절 export · 3절 변경 검사 · 4절 pull
- dotfiles/launchd/sync-auto.sh
- dotfiles/tests/test_sync_yes.py · test_sync_auto.py: 지금 동작(고치지 않는다)

## 의도

- 완료 조건 6의 뒷부분: 받는 폴더의 안 올린 변경이 원격 main과 똑같으면 되돌리고 이어서 받는다. 하나라도 다르면 멈추고 아무것도 되돌리지 않는다
- 왜: 승인된 설정을 이 맥에 먼저 깔면 내보내기가 원격 main과 같은 변경을 만들고, 그 변경 때문에 받기가 멈춰 사람이 풀 때까지 이어졌다

## 작업

`sync.sh`에 견주고 되돌리는 함수 하나를 두고 두 곳에서 부른다. 이름은 구현 세션이 정한다

1. 받을 커밋을 한 번 정한다
   - 처음 부를 때 `git -C "$TOP" fetch --quiet origin main`을 하고 `origin/main`의 커밋 sha를 변수(아래 `TARGET`)에 담는다. 두 번째 부를 때는 다시 받지 않고 그 sha를 쓴다
   - 4절은 `TARGET`이 정해졌으면 `pull` 대신 `git merge --ff-only --quiet "$TARGET"`으로 받는다. 견준 커밋과 받는 커밋이 늘 같다. `TARGET`이 없으면 지금의 `pull` 그대로다
2. 견준다. 아래 중 하나라도 걸리면 「다름」이고 아무것도 바꾸지 않는다
   - fetch나 sha 읽기 실패
   - `HEAD`가 `TARGET`의 조상이 아님
   - 스테이징된 것이 있음(`git diff --cached --quiet`가 0이 아님)
   - 임시 index(`GIT_INDEX_FILE=<임시 폴더>/index`)에 `git read-tree HEAD` 뒤 최상위에서 `git add -A`를 하고, `git diff-index --cached --no-renames --name-only -z HEAD`로 바뀐 경로를 모은다. 경로가 0개이면 다름으로 본다
   - 같은 임시 index에서 그 경로들만 `git diff-index --cached --quiet "$TARGET" -- <경로들>`로 견줘 0이 아님. 내용 · 실행 권한 · 새 파일 · 지운 파일이 모두 여기서 갈린다
   - 위 명령 가운데 하나라도 실패
3. 모두 같을 때만 되돌린다
   - 새로 생긴 파일(`--diff-filter=A`)을 먼저 지우고, 나머지를 `git checkout HEAD -- <경로들>`로 되돌린다. 실제 index를 쓴다
   - 되돌린 뒤 `git status --porcelain`이 비었는지 본다. 비지 않았으면 `die`
   - 한 줄로 알린다: `ℹ️  안 올린 변경 <n>개가 원격 main과 똑같아 되돌리고 이어서 받습니다`와 파일 이름(20줄까지)
4. 부르는 곳
   - 시작 검사: 받기 clone이 맞는지 확인하고 잠금을 잡은 뒤, 내보내기 전. 지금 두 번째 `clean_main`은 잠금 앞에 있다. 잠금 뒤로 옮긴다. 다른 `sync.sh`가 내보내는 도중의 변경을 되돌리지 않게 하려는 것이다
   - `machine.json`을 적기 전의 첫 `clean_main`은 지금처럼 멈추기만 한다. 개발 checkout에서 잘못 부른 때라 아무것도 되돌리지 않는다
   - 3절 변경 검사: 내보내기가 만든 변경이 있을 때. 되돌렸으면 4절로 이어 가고, 아니면 지금 문구 그대로 멈춘다
5. 멈출 때는 까닭 한 줄을 같이 보인다(예: `원격 main과 다른 파일: <경로>` · `스테이징된 변경이 있음` · `원격을 받지 못함`). 지금의 ✋ 문구 앞부분은 그대로 둔다. `sync-auto.sh`가 그 글로 가른다

`sync-auto.sh`

- `dirty` 검사 두 줄을 뺀다. 견주기는 `sync.sh` 한 곳에만 있다. main이 아닌 브랜치 검사는 둔다
- 실패 글 갈래(`case`)에 「안 올린 변경」을 더한다: `label="안 올린 변경(원격 main과 다름)"`
- 파일 머리 설명을 새 동작에 맞춘다

지킬 것

- macOS `/bin/bash` 3.2에서 돈다. `$(...)` 안에 `case`를 쓰지 않는다. 빈 배열을 `"${a[@]}"`로 펴면 `set -u`에서 죽는다
- 경로는 `-z`로 받아 `while IFS= read -r -d ''`로 읽는다. 한글 · 공백 · `*`가 든 이름이 있다. 경로를 git에 넘길 때는 `GIT_LITERAL_PATHSPECS=1`
- 함수를 `if`나 `||`에 걸어 부르면 그 안에서는 `set -e`가 꺼진다. 줄마다 실패를 직접 돌려준다
- 임시 index 폴더는 성공하든 실패하든 지운다. 잠금을 푸는 `trap`을 덮지 않는다
- 추적하지 않는 파일만 지운다. 무시되는 파일(`.pending` · `.sync.lock`)은 건드리지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 실패 0 · `bash -n` 통과
- 바꾼 파일은 `dotfiles/sync.sh` · `dotfiles/launchd/sync-auto.sh` 둘이다
- 검증 세션이 있는 `dotfiles/tests`를 돌린다. `test_sync_auto.py`의 한 케이스는 검증 세션이 새 동작에 맞춰 먼저 고쳐 두었다

## 금지사항

- step 1과 같다. `dotfiles/tests/`를 고치지 않는다
- 파일이 일부만 같을 때 같은 것만 골라 되돌리지 않는다
- 이 맥의 실제 받기 폴더에서 `sync.sh`나 `sync-auto.sh`를 돌리지 않는다. 개발 checkout에서도 돌리지 않는다
