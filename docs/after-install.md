# 설치하면 생기는 것

플러그인을 설치하고 `/harness-init`을 돌린 뒤의 일을 적는다.

- 무엇이 어디에 남나
- 어떤 훅이 어디서 도나
- 어떻게 올리고 끄나

훅마다 무엇을 막는지는 여기 적지 않는다.

- 설명: [`plugins/claude-harness/hooks/`](../plugins/claude-harness/hooks/)의 파일 머리 주석
- 등록: [`hooks.json`](../plugins/claude-harness/hooks/hooks.json)

## 플러그인만 따로 깔 때

새 컴퓨터 절차(`dotfiles/sync.sh`)를 돌리면 플러그인은 다음 첫 세션에서 저절로 받는다.

그 절차 없이 플러그인만 깔 때는 아래 명령을 쓴다.

- 필요한 것: git · python3
- 있으면 좋은 것: gh

```bash
/plugin marketplace add jtwjs/claude-harness
/plugin install claude-harness@jtwjs-plugins
```

## 대상 레포에 남는 것

`/harness-init`이 깔거나, 그 뒤 작업하면서 대상 레포에 생기는 것이다.

템플릿은 [`plugins/claude-harness/templates/`](../plugins/claude-harness/templates/)에 있다.

| 자리 | 담는 것 |
|---|---|
| `CLAUDE.md` | 항상 읽히는 짧은 지침. 절대 금기 · 검증 명령 · 링크 |
| `.claude/harness.json` | 정본 설정. 검증 명령 · TDD 범위 · 기준 브랜치 · 릴리스 도구 |
| `.claude/settings.json` | 훅이 꺼진 환경에서도 막히는 `permissions.deny`와 배포 · 공개 명령을 사람에게 확인받는 `permissions.ask`(이미 있으면 빠진 줄만 승인 뒤 합침) |
| `.claude/rules/` · `.claude/references/` | 경로에 걸릴 때 읽히는 판정 규칙(`non-obvious-patterns.md` · `every-change.md`는 늘 읽힌다) / 필요할 때 여는 고치는 법 |
| `.claude/rules/frontend.md` | 프론트 팩 레포만. 사용 통계와 언어처럼 화면마다 조용히 달라지는 결정을 적는 장부 |
| `.claude/rules/backend.md` · `backend-data.md` · `backend-ops.md` | 백엔드 팩 레포만. 백엔드 구현 방법을 정해 둔 장부 세 장 |
| `.claude/rules/design.md` | 화면이 있는 레포만. 화면을 넘는 디자인 결정을 정해 둔 장부 |
| `.claude/rules/operations.md` | 배포와 서버를 다른 사람이 맡는 레포는 빼고. 배포 · 운영 결정을 정해 둔 장부. 화면 배포만 맡으면 그 행만 담는다 |
| `.claude/README.md` · `.claude/observations.md` | 상황별로 무엇을 부를지 / 반복을 세는 계수기(설치 때는 없고 반복이나 규칙 후보를 처음 적을 때 생긴다) |
| `.github/` | CI 워크플로 · PR 템플릿 · Dependabot(레포에 없을 때만) |
| `docs/system/` | 관심사마다 지금 모습과 이유를 적은 시스템 문서와 용어집 |
| `docs/plans/<기능-날짜>/` | 작업 하나의 설계서 · PRD · ARCHITECTURE · ADR |
| `phases/{task}/` | 작업 하나의 step 계획과 기록 |

오래 두는 것과 작업하는 동안만 있는 것:

- 장부는 계속 둔다. 장마다 머리의 `paths:`에 걸리는 파일을 만질 때 실린다
  - `frontend.md`: 프론트 코드
  - `backend.md`: API · 보안 · 서비스
  - `backend-data.md`: 마이그레이션 · 저장소
  - `backend-ops.md`: 설정 · 워커 · 테스트
  - `design.md`: 화면 · 스타일 파일과 `.claude/design/`
  - `operations.md`: Dockerfile · CI 워크플로 · 인프라 같은 배포 파일
- `docs/system/`은 계속 둔다
  - 코드를 바꿔 틀려지면 같은 PR에서 고친다
- `docs/plans/`와 `phases/`는 작업하는 동안만 있다
  - `phases/`는 마무리 PR 전에 지운다
  - 설계 세트는 PR에 남았는지 확인한 뒤 지운다
  - 회고는 마무리 보고에 나오고, 지식 저장소가 있으면 그 저장소의 프로젝트 허브에 쌓인다. PR 본문에는 없다
  - 설계한 뒤에 정한 것의 이유는 커밋 메시지에 남는다

## 레포 밖 설정

있을 때만 읽는다.

| 파일 | 하는 일 |
|---|---|
| `~/.claude/gh-accounts.txt` | `owner 계정` 한 줄. 그 owner 레포에 이슈 · PR · 릴리스를 쓰는 gh 명령은 그 계정일 때만 통과 |
| `~/.claude/conductor.json` | 지휘 자리 · 대상 레포 목록 · 세컨드브레인 경로 |
| `~/.config/claude-harness/company-patterns` | 목록 파일. 밖으로 내보내면 안 되는 낱말을 한 줄에 정규식 하나로 적는다 |

- `conductor.json`을 읽는 것: `conductor` · `conductor-context` · `handoff-take` · `harness-init` · `harness-doctor`
- 목록 파일이 있을 때만 식별자 검사가 켜진다

## 훅이 도는 곳

모든 레포에서 도는 훅:

- `block-dangerous-bash`(운영 DB 가드만 `harness.json`이 있을 때)
- `identifier-check` · `identifier-session` · `identifier-pre-push`(셋 다 목록 파일이 있을 때만)
- `worktree-guard` · `commit-sweep` · `shared-commit`(셋 다 워크트리 세션에서만)
- `worktree-read-first`(어느 세션에서든, 명령에 `worktree`라는 글자가 있을 때만)
- `conductor-context`(지휘 자리일 때만 출력)
- `handoff-take`(지휘 자리일 때만. 관측 도구가 넘긴 줄을 차례가 시작될 때 한 번 싣는다)
- `var-hangul`(명령의 변수 바로 뒤에 한글이 붙었을 때 알리기만 한다. 막지 않는다)
- `rule_log`(거절 기록 · 관측 에이전트가 끝날 때의 관측 줄 · 세션이 시작될 때 하루 넘은 장면 파일 치우기)
- `plugin_root`(세션이 시작될 때 플러그인 폴더의 경로를 하네스 폴더의 `plugin-root`에 적는다. 프로젝트 훅이 읽는다. 쓰는 법은 [프로젝트 훅의 글](../plugins/claude-harness/docs/project-hooks.md))

`.claude/harness.json`이 있는 레포에서만 도는 훅:

- `tdd-guard` · `auto-format` · `cadence-reminder` · `prod-db-check`
- `rule_log`(판정 · 실림 기록과 압축 뒤 알림)
- `stage-reread`(파일 수정 도구는 늘, 셸은 명령에 `commit`이라는 글자가 있을 때만)
- `stage-follow`(파일 수정 도구와 `git` · `gh` 명령이 성공한 뒤에만. 단계가 적힌 작업 폴더의 단계 파일을 고친다. 막지 않는다)
- `whole-read`(설치된 이 플러그인의 글을 읽을 때는 어느 폴더에서나)
- `stop-gate`(`harness.json`의 `hooks.stopGate`가 `true`일 때만)

`review_status`는 리뷰어 에이전트(`code-reviewer` · `design-reviewer`)가 끝날 때만 돈다.

## python3이 없을 때

- 훅은 python3으로 판정한다
- python3이 없으면 판정이 꺼진다
- 꺼졌다고 경고를 내는 훅은 아래뿐이다
- 나머지는 조용히 지나간다

경고를 내는 훅:

- `block-dangerous-bash`
- `identifier-check`: 목록 파일이 없어도 경고를 낼 수 있다
- `identifier-pre-push`: push할 때만 낸다
- `worktree-guard` · `commit-sweep` · `shared-commit`: 워크트리 세션에서만 낸다. `shared-commit`은 명령에 `commit`이라는 글자가 있을 때만 낸다
- `worktree-read-first`: 명령에 `worktree`라는 글자가 있을 때만 낸다
- `stage-reread`: 파일 수정 도구는 늘 내고, 셸은 명령에 `commit`이라는 글자가 있을 때만 낸다

## 목록 파일을 두면 알아 둘 것

- Claude 세션의 환경에 git 설정이 들어간다
  - 사용자의 git 전역 설정과 레포의 설정 · 훅 파일은 고치지 않는다
- 식별자가 아닌데 push가 막히면, Claude 밖에서 새로 연 터미널에서 push한다
- 레포의 git 설정에서 pre-push 이벤트를 꺼 두었어도, 그 레포가 git 설정으로 건 pre-push 훅이 Claude 세션에서는 다시 돈다

## 업데이트 · 끄기

업데이트한다.

- 그 뒤 대상 레포에서 `/harness-init`을 돌린다(업그레이드 모드)

```bash
claude plugin marketplace update jtwjs-plugins && claude plugin update claude-harness@jtwjs-plugins
```

플러그인 전체를 끈다.

```bash
claude plugin disable claude-harness@jtwjs-plugins
```

한 레포에서만 끈다.

- 그 레포의 `.claude/harness.json`을 치운다
- 위 「`.claude/harness.json`이 있는 레포에서만 도는 훅」이 멈춘다
