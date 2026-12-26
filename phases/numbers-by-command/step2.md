# Step 2: find-next-adr

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/plugin-tmp-docs-slim-2026-12-26/PRD.md: 「수용 조건」의 AC-13
- docs/plans/plugin-tmp-docs-slim-2026-12-26/ARCHITECTURE.md: 「상세 설계」의 「이름과 번호」
- plugins/claude-harness/skills/conductor/references/decisions.md
- plugins/claude-harness/skills/conductor/scripts/track_ledger.py: 파일 머리의 칸 설명 · `_parse`
- plugins/claude-harness/skills/conductor/scripts/merge_checks.py: `run` · `git` · `repo_folder`(명령을 부르는 꼴과 origin 주소를 읽는 법)
- plugins/claude-harness/hooks/lib/conductor.py: `seat` · `repos`

## 의도

- 채우는 수용 조건: AC-13(ADR 번호). 지휘가 명령 여럿을 손으로 돌려 가장 큰 번호를 고르던 일을 명령 하나로 바꾼다

## 작업

`tdd: false`. 사유: 플러그인에 테스트를 두지 않는다(하네스 레포 ADR-072).

### 자리 1: 새 `plugins/claude-harness/skills/conductor/scripts/next_adr.py`

```text
next_adr.py --repo <레포 폴더> --base <기준 브랜치> --hub <허브의 그 레포 목록 파일>
stdout  ADR-NNN 한 줄(가장 큰 번호 + 1, 세 자리로 채움)
stderr  곳마다 가장 큰 번호 한 줄. 장부면 그 줄의 번호(#N)도. 없으면 「없음」
Exit    0 냄 · 1 못 읽은 곳이 있거나 하나도 못 찾음(stdout은 비어 있다) · 2 사용법 오류
```

네 곳을 모두 본 뒤에 판정한다. 못 읽은 곳이 여럿이면 다 알린다.

1. 허브: `--hub` 파일의 글에서 `ADR-` 뒤 숫자 세 자리 이상. 파일이 없거나 UTF-8로 못 읽으면 못 읽은 것이다
2. 기준 브랜치: 원격에서 받아 `origin/<base>`의 `docs/`에서 찾는다. `git grep`은 못 찾으면 종료 1, 오류면 2 이상이다. 둘을 가른다
3. 열린 PR: `gh pr list -R <slug> --state open --limit 1000 --json number,body,headRefOid`. slug는 `git remote get-url origin`에서 얻고, 못 얻으면 `git config --get remote.origin.url`을 본다. 1000개가 오면 더 있을 수 있어 못 읽은 것으로 본다
   - 본문에서 찾는다
   - PR 머리(`refs/pull/<번호>/head`)를 받아, 기준 브랜치와 갈라진 곳부터 더한 줄에서 찾는다. `gh pr diff`는 큰 PR에서 거절될 수 있어 쓰지 않는다. 받은 뒤 `headRefOid`가 로컬에 없으면 못 읽은 것이다
   - 🔴 로컬 브랜치 · 워크트리 · `FETCH_HEAD`를 바꾸지 않는다(`--no-write-fetch-head` · `--no-tags`, 받는 쪽 이름을 주지 않는다). `origin/<base>`를 새로 받는 것은 된다
4. 장부: `conductor.seat()`의 `ledger.jsonl`을 읽기만 한다. `track_ledger._parse`로 모든 줄을 읽는다. 지휘 설정 파일이 없거나 `seat` 칸이 없거나, 장부 파일이 아직 없으면 「없음」이고 못 읽은 것이 아니다. 설정 파일은 있는데 못 읽거나 깨졌거나, `seat`가 빈 값이거나 문자열이 아니거나, 지휘 자리 폴더가 없으면 못 읽은 것이다. `conductor.seat()`는 이 둘을 가르지 않으니 `next_adr.py`에서 가린다(`conductor.py`는 고치지 않는다). 못 읽은 줄이 하나라도 있으면 못 읽은 것이다. 그 줄에 더 큰 번호가 있을 수 있다

장부 줄에서 번호를 찾는 법:

- 새 꼴은 `<레포> ADR-<번호>`, 한 줄에 번호 하나다. `<레포>`는 slug의 뒤쪽 이름이다
- 옛 줄은 꼴이 섞여 있다. 아래 가짜 예에서 오른쪽 번호가 나와야 한다

| 장부 줄(가짜) | 찾을 번호 |
|---|---|
| `shop ADR-205: 주문 저장소` | 205 |
| `ADR-201 · ADR-202 발급(최대 200)` | 201 · 202 |
| `ADR-203 · 204 발급. 버전 0.137.0` | 203 · 204 |
| `ADR 206(목록을 싣는 때) · 207(사실의 쓰임)은 #951과 같이` | 206 · 207 |
| `ADR 208~210` | 208 · 210(가장 큰 것이 맞으면 된다) |
| `ADR 211(지휘) · PR #373 · 374 · 375` | 211 |
| `ADR 212 · 600건을 옮김` | 212 |

- 뒤에 이어 적은 숫자는 앞 번호보다 크고 차이가 10 안일 때만 번호로 본다. PR 번호나 건수를 ADR 번호로 세지 않으려는 것이다
- 어느 레포의 줄인지: 번호 바로 앞 낱말이 다른 레포 이름이면 세지 않는다. 그 밖에 줄 어디든 자기 레포 이름이 있거나, 그 줄의 트랙을 연 줄의 `링크`(`owner/repo`)에 자기 레포가 있으면 센다. 링크가 다른 레포만 가리키면 세지 않는다. 자기 이름은 slug의 뒤쪽과 `--repo`의 원래 클론 폴더 이름이다. 다른 레포 이름은 장부의 링크와 `conductor.repos()`의 폴더 이름으로 알고, origin이 자기와 같은 폴더는 뺀다. 가릴 수 없으면 센다. 번호가 겹치는 것이 하나 비는 것보다 나쁘다

그 밖:

- git과 gh는 시간 제한을 두고, 자격 증명을 묻지 않게 부른다(`GIT_TERMINAL_PROMPT=0`). gh는 `CLAUDE_CONDUCTOR_GH`로 바꿔 끼울 수 있다(`track_ledger.py`와 같다)
- git이 낸 주소에는 토큰이 있을 수 있다. 오류 글에 origin 주소나 git의 표준 오류를 옮기지 않고, 못 읽은 곳의 이름만 적는다
- PR을 읽고 머리를 받는 함수는 step 3의 버전 명령이 불러 쓴다. 부를 수 있게 함수로 나눈다(예: `slug_of(folder)` · `open_prs(slug, fields)` · `fetch(folder, base, prs)`). 이름은 정해도 된다

### 자리 2: `plugins/claude-harness/skills/conductor/references/decisions.md`

「1. **ADR 번호**」의 `"hub"` 줄부터 「하나도 못 찾으면 …」 문단까지(명령 묶음을 품는다)를 아래로 바꾼다. 앞의 `"pr"` 줄과 뒤의 2 · 3은 그대로다.

````text
   - `"hub"`: 🔴 **ADR 번호는 여기서만 발급한다.** 아래 명령이 네 곳(허브의 그 레포 목록 · 원격 기준 브랜치의 `docs/` · 열린 PR · 장부)에서 가장 큰 번호를 찾아 그다음 번호를 낸다. 번호를 내주면 바로 장부에 적는다. 한 줄에 번호 하나씩 `add 판정 "<레포> ADR-<번호>: <주제>"`이고, `<레포>`는 `owner/repo`의 뒤쪽 이름이다. PR이 열리기 전에는 다른 세 곳에 없어서, 안 적으면 같은 번호가 두 번 나간다

   ```bash
   # 허브 목록의 자리는 지휘 연결 목록의 hubs 칸에서 읽는다. 다른 레포의 목록은 주지 않는다
   python3 "$(claude-harness root)/skills/conductor/scripts/next_adr.py" --repo <레포 폴더> --base <기준 브랜치> --hub "<허브의 그 레포 목록>"
   ```

   번호가 여럿 필요하면 나온 번호부터 이어서 쓴다. 종료 1이면 번호를 내지 않고, 표준 오류에 나온 까닭과 함께 사용자에게 묻는다. 네 곳 중 읽지 못한 곳이 있거나 번호를 하나도 못 찾은 때다. 못 찾음과 첫 번호를 가를 수 없다. 끝난 설계 세트는 레포에서 지워져서, 그 번호는 허브에만 있을 수 있다
````

### 자리 3: `plugins/claude-harness/skills/sdd/references/implement.md`

step 1의 알림이 구현 세션을 열 때도 나온다. 그때는 트랙이 이미 열려 있어 이름을 바꾸면 지휘가 세션을 찾지 못한다. 「구현 세션 열기」의 아래 문장 바로 뒤에 한 문장을 잇는다.

지금

```text
지시문 본문을 고쳐 쓰거나 새 파일을 만들지 않는다(하네스 레포 ADR-043 결정 7).
```

바꾼 뒤

```text
지시문 본문을 고쳐 쓰거나 새 파일을 만들지 않는다(하네스 레포 ADR-043 결정 7). 트랙 이름이 한도보다 길다는 알림이 나와도 이름을 바꾸지 않고 그대로 연다. 이미 열린 트랙의 이름이라, 바꾸면 지휘가 이 세션을 찾지 못한다.
```

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 실패 0
- 위 가짜 예의 번호가 나온다. 네 곳을 하나씩 못 읽게 하면 저마다 종료 1이고 stdout이 비어 있다
- 부르기 앞뒤로 `git for-each-ref refs/heads` · `git status --porcelain` · `FETCH_HEAD` · 장부 파일이 같다

## 검증 절차

1. 검증 세션이 가짜 설정 · 가짜 gh · 가짜 장부 · 임시 git 레포로 직접 돌려 출력과 종료 코드를 본다
2. 결과를 `phases/numbers-by-command/index.json`에 적는다(구현 세션은 적지 않는다)

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정과 추가 금지
- 실제 지휘 장부와 `~/.claude` 아래의 설정을 읽거나 쓰지 않는다. 돌려 볼 때는 `CLAUDE_CONDUCTOR_CONFIG`로 가짜 설정을 준다. 안 주면 실제 장부를 읽는다
- 세 자리 예시 번호를 코드와 주석에 적지 않는다. 열린 PR의 더한 줄로 세어진다
- 장부의 실제 줄과 개인 경로를 코드 · 주석 · 커밋에 적지 않는다
