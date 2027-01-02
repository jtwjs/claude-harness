# Step 3: describe-hooks-in-records

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/plugin-log-2027-01-02/PRD.md: 「무엇을」 · 「수용 조건」의 AC-2, AC-3
- docs/plans/plugin-log-2027-01-02/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-4 · 「코드 지도」의 `records.json` · 「상세 설계」
- .claude/rules/non-obvious-patterns.md: local-git-no-private-lines. 첫 파일을 쓰기 전에 읽는다
- docs/plans/plugin-log-2027-01-02/ADR.md: ADR-144 훅의 하는 일을 두는 자리

## 의도

- 채우는 수용 조건: AC-2 · AC-3. 관측 도구가 훅 이름 옆에 하는 일을 보이고, 실패할 때만 기록하는 훅을 안 도는 훅으로 잘못 읽지 않는다
- `tdd: false`. 까닭: 플러그인에는 테스트를 두지 않는다(ADR-072)

## 작업

- `plugins/claude-harness/records.json`만 고친다. 하는 일의 글은 사용자가 승인한 글자다. 바꿔야 할 것이 보이면 고치지 않고 옛 글과 새 글을 검증 세션에 보내고 기다린다

`plugins/claude-harness/records.json`

지금

````text
"version": 7,
````

새 글자

````text
"version": 8,
````

`plugins/claude-harness/records.json`

지금

````text
빼거나 뜻을 바꾸지 않는다. 더하거나
````

새 글자

````text
빼거나 뜻을 바꾸지 않는다. hooks의 훅 이름만 예외다. 훅을 지우면 이름도 뺀다. 더하거나
````

- 최상위 `  "records": {` 줄 바로 앞에 아래를 글자 그대로 넣는다

````json
  "hooks": {
    "means": "훅마다 하는 일(means)과 훅 기록에 줄을 남기는 때(logs)다. names의 이름은 훅 기록의 hook 칸에 적히는 이름이다. 지금 있는 훅만 둔다. 게이트의 이름은 훅 기록의 values에 있다. logs가 every면 돌 때마다, some이면 하네스가 켜진 레포에서만, error면 실패할 때만 줄을 남긴다. error인 훅은 줄이 없어도 안 돈 것이 아니다",
    "names": {
      "block-dangerous-bash": {"means": "위험한 셸 명령을 막는다. 되돌리기 어려운 삭제, 운영 DB를 바꾸는 명령, 조건을 못 채운 PR 머지가 든다", "logs": "every"},
      "identifier-check": {"means": "올리려는 글에 개인 정보로 적어 둔 낱말이 있으면 git push 명령을 막는다", "logs": "every"},
      "identifier-pre-push": {"means": "git이 커밋을 내보내기 직전에 개인 정보로 적어 둔 낱말이 있으면 멈춘다", "logs": "every"},
      "identifier-session": {"means": "세션이 시작될 때 내보내기 직전의 개인 정보 검사를 켠다", "logs": "every"},
      "worktree-guard": {"means": "작업 폴더를 따로 쓰는 세션이 그 폴더 밖의 파일을 고치지 못하게 막는다", "logs": "every"},
      "commit-sweep": {"means": "작업 폴더를 따로 쓰는 세션이 바뀐 파일을 한꺼번에 커밋에 담지 못하게 막는다. 다른 세션의 변경이 섞이지 않게 한다", "logs": "every"},
      "shared-commit": {"means": "여러 작업이 같이 쓰는 파일을 정해진 작업 폴더 밖에서 커밋하지 못하게 막는다", "logs": "every"},
      "worktree-read-first": {"means": "작업 폴더를 새로 만들기 전에 그 규칙 글을 읽지 않았으면 막는다", "logs": "every"},
      "stage-reread": {"means": "대화가 요약된 뒤 지금 단계의 안내 글을 다시 읽지 않고 파일을 고치거나 커밋하면 막는다", "logs": "every"},
      "tdd-guard": {"means": "짝이 되는 테스트가 없는 구현 파일을 쓰지 못하게 막는다", "logs": "every"},
      "var-hangul": {"means": "셸 변수 바로 뒤에 한글이 붙어 값이 비게 되는 명령을 알린다", "logs": "every"},
      "auto-format": {"means": "파일을 고치면 코드 모양을 자동으로 다듬는다", "logs": "every"},
      "stage-follow": {"means": "커밋이나 PR처럼 단계가 넘어가는 일을 하면 적어 둔 작업 단계를 맞춰 고친다", "logs": "every"},
      "cadence-reminder": {"means": "세션이 시작될 때 프로젝트에 깔린 하네스가 설치본과 다른 버전이면 알린다", "logs": "every"},
      "prod-db-check": {"means": "세션이 시작될 때 운영 DB 보호를 켰는데 DB 주소를 못 읽으면 알린다", "logs": "every"},
      "conductor-context": {"means": "여러 작업을 이끄는 세션이 시작될 때 작업들의 현황을 보여 준다", "logs": "every"},
      "handoff-take": {"means": "관측 도구에서 넘긴 일을 여러 작업을 이끄는 세션에 전한다", "logs": "every"},
      "rule-log-shell-rules": {"means": "셸 명령이 끝나면 그 명령이 만진 파일에 걸리는 규칙을 보여 준다", "logs": "some"},
      "rule-log-observe": {"means": "막은 일이 도움이었는지 방해였는지 가린 결과를 기록에 적는다", "logs": "every"},
      "rule-log-judge": {"means": "규칙을 지켰는지 판정한 결과를 기록에 적는다", "logs": "error"},
      "rule-log-loaded": {"means": "어떤 규칙 글이 세션에 실렸는지 기록에 적는다", "logs": "error"},
      "rule-log-after-compact": {"means": "대화가 요약되면 지금 단계와 규칙 글을 다시 실어 준다", "logs": "error"},
      "rule-log-signal": {"means": "사용자의 말에 같은 잘못이 되풀이된다는 표현이 있으면 기록에 적는다", "logs": "error"},
      "rule-log-sweep": {"means": "세션이 시작될 때 하루가 지난 임시 기록 파일을 지운다", "logs": "error"},
      "review-status": {"means": "코드나 글의 리뷰가 끝나면 그 결과를 GitHub 커밋에 표시한다", "logs": "error"},
      "plugin-root": {"means": "세션이 시작될 때 플러그인이 깔린 자리를 적어 둔다. 프로젝트의 훅이 그 자리를 읽는다", "logs": "error"}
    }
  },
````

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0 (`verify.test`. typecheck와 build는 이 레포에 없다)
- `python3 scripts/hook-scenes.py --records`가 `어긋남 0`. 검증 세션이 견주는 코드를 넘기기 전에 커밋한다. 고치기 전에는 훅 이름 26개가 없다고 실패한다
- 이름을 빼거나 더하거나 때를 바꾼 사본을 검사가 잡는다(`self_check_records`의 변이 다섯)

## 검증 절차

1. 검증 세션이 위 명령을 돌린다. 구현 세션은 `hook-scenes.py`와 판정 스크립트를 돌리지 않는다
2. `docs/plans/plugin-log-2027-01-02/ARCHITECTURE.md` 「불변 규칙」과 바뀐 줄을 견준다
3. 결과는 검증 세션이 `phases/plugin-log/index.json`의 이 step에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지. `scripts/hook-scenes.py`는 검증 세션만 고친다
- `dotfiles/**`와 `track_ledger.py`를 고치지 않는다
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외이고, 거기서도 고치지 않는다
- 적힌 새 글자를 다듬지 않는다. 「지금」의 글자가 그 파일에 정확히 한 번 나오지 않으면 멈추고 알린다
