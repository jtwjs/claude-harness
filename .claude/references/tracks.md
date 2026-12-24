# 트랙 운영

> 이 레포의 트랙 표와 이 레포에만 있는 사정만 둔다. 절차는 옮겨 적지 않고 정본을 가리킨다.

## 트랙 표

역할(표의 한 행) 하나가 역할 워크트리 하나다. 레포의 모든 경로는 역할 하나에만 든다.

| 트랙 | 소유 경로 | 라벨 | 세션 이름 |
|---|---|---|---|
| `plugin` | `plugins/**` · `scripts/**` · `evals/**` · `docs/**` · `.claude/**` · `.claude-plugin/**` · `.github/**` · 레포 최상위 파일. 아래 두 역할의 폴더를 뺀 나머지 전부 | `track:plugin` | `claude-harness-plugin` |
| `dotfiles` | `dotfiles/**` | `track:dotfiles` | `claude-harness-dotfiles` |
| `kits` | `kits/**` | `track:kits` | `claude-harness-kits` |

## 이 레포의 사정

- `shared` 역할은 없다. 공유 파일 목록(`.claude/harness.json`의 `worktree.sharedPaths`)도 없다. 목록이 생기면 그때 `shared` 행을 만든다
- 두 역할의 경로를 같이 고치는 PR은 한 역할이 맡는다. 다른 역할의 경로는 고치기 전에 지휘에 부탁하고, 지휘가 판정한다
- 라벨은 `track:<역할>` 꼴이다

## 절차의 정본

- 워크트리의 종류와 이름 · 여는 때 · 새 작업을 시작하는 절차 · 치우는 법: 하네스 플러그인의 `docs/worktrees.md`. 워크트리를 만들기 전에 통째로 읽는다
- 다른 역할의 경로를 부탁할 때 적을 것: 같은 글 「소유 경로 밖 부탁」
- 세션의 종류와 이름: 하네스 플러그인의 `skills/conductor/references/seat.md`
- 트랙 세션의 완료 조건 · 진행 방식 · 금지 · 보고: 하네스 플러그인의 `docs/track-common.md`
