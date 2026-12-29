# Step 1: record-contract-file

`tdd: false`(사유: 하네스 레포 ADR-072. 이 레포는 새 테스트 파일을 쓰지 않는다. 동작은 장면 모음으로 본다).

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-observe-2026-12-29/PRD.md: 「무엇을」 · 「상황별 동작」의 「정본」이 든 행 · 「수용 조건」의 AC-19 · AC-20 · AC-21 · AC-34 · AC-46
- docs/plans/plugin-observe-2026-12-29/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-11 · 「상세 설계」의 정본 파일 `records.json` · 관측 줄 · `rule_ver` · 받은 표시 · 훅 기록의 새 칸 · 받은 사실을 쓴 기록
- docs/plans/plugin-observe-2026-12-29/ADR.md: 기록 칸의 약속
- plugins/claude-harness/hooks/lib/hook-log.sh (통째로)
- plugins/claude-harness/hooks/lib/rule_log.py: `base()` · `judge()` · `observed_rows()` · `settle()` · `loaded()` · `after_compact` 갈래(「다시 실음」) · `deny_extra()` · `deny()` · `origin_column()` · `dir_column()` · `signal()`
- plugins/claude-harness/hooks/lib/handoff.py: `write_marks()`와 받은 표시의 키
- plugins/claude-harness/agents/block-observer.md 「판정」 (관측 줄의 낱말과 뜻의 글자)
- scripts/hook-scenes.py의 `# 기록 칸의 정본(records.json)` 절 (검증 세션이 썼다. 정본의 꼴을 여기서 읽는다)

## 의도

- 채우는 수용 조건: AC-19 · AC-20 · AC-21 · AC-34 · AC-46. 읽는 도구가 기대는 칸 · 종류 · 결과 낱말을 한 파일에 적고, 코드나 정본에서 빠지면 검사가 잡는다
- 뒤 step이 만들 칸(훅 기록의 `call` · `origin`, 게이트 이름, 받은 사실을 쓴 기록)도 지금 적는다. 이 step이 끝나면 지휘가 칸 이름과 묶음을 도구 트랙에 알린다

## 작업

- 새 파일 `plugins/claude-harness/records.json`. 꼴:

  ```json
  {
    "version": 1,
    "notes": ["…"],
    "groups": {"passed": "…", "blocked": "…", "asked": "…", "noticed": "…", "skipped": "…", "unseen": "…"},
    "records": {
      "hook-log": {
        "file": "~/.claude/harness-hook-log/<YYYY-MM>.tsv", "form": "tsv",
        "columns": [{"name": "t", "means": "…"}],
        "results": {"pass": {"group": "passed", "means": "…"}},
        "exceptions": [{"result": "skip", "detail": "error", "group": "unseen", "means": "…"}],
        "values": {"origin": {"": "…", "project": "…", "gate": "…"}, "hook": {"gate": "…"}}
      },
      "rule-log": {
        "file": "~/.config/claude-harness/rule-log/<YYYY-MM>.jsonl", "form": "jsonl",
        "kinds": [{"name": "관측", "at": ["관측"], "keys": {"t": "…"}, "values": {"result": {"도움": "…"}}}]
      },
      "handoff-taken": {"file": "~/.config/claude-harness/handoff-taken.jsonl", "form": "jsonl", "keys": {}},
      "fact-use": {"file": "~/.config/claude-harness/fact-use.jsonl", "form": "jsonl", "keys": {}}
    }
  }
  ```

- 훅 기록의 칸은 차례대로 아홉이다: `t` · `repo` · `hook` · `result` · `ms` · `detail` · `session` · `call` · `origin`. 앞의 일곱은 옛 줄에도 있다. 뒤의 둘은 1.18.0부터다. 옛 줄에는 칸이 없고, 읽는 쪽은 빈 값으로 읽는다
- 칸의 뜻에 꼭 적을 것
  - `repo`: 폴더 이름이다. 규칙 기록의 `dir`과 같은 법이고 규칙 기록의 `repo`(본 클론의 이름)와 다르다. 홈 폴더는 `~`다
  - `session`: 시험으로 돈 셸 명령이면 `test`다
  - `ms`: 못 쟀으면 빈 칸이다
  - `call`: 도구 호출의 번호(`tool_use_id`)다. 입력의 앞 4,000자에서 찾고, 없으면 끝 1,000자에서 찾는다. 도구 호출이 아닌 때와 게이트 줄은 빈다. 입력의 앞부분만 읽고 끝나는 길(워크트리 훅 셋이 `notworktree`로 끝나는 길)에서는 긴 호출의 번호가 빈다. 빈 칸은 「도구 호출이 아니었다」가 아니라 「모름」이다
  - `origin`: 빈 값은 하네스 훅이거나 칸이 생기기 전의 줄이다. `project`는 플러그인 밖의 훅이 하네스의 기록 함수를 부른 것과, 부른 훅 파일의 자리를 모르는 것이다. `gate`는 훅이 아니라 게이트 스크립트다
- 게이트의 이름(`hook` 칸의 값) 넷: `gate`(구현 시작 관문) · `tests-pass`(테스트 통과 판정) · `tests-unchanged`(테스트가 안 바뀌었는지 보는 판정) · `local-verify`(검증 명령). `origin`이 `gate`인 줄에만 나온다. 결과는 `pass` · `blocked` · `error` · `skip`만 쓴다. `hook` 칸의 `gate`와 `origin` 칸의 `gate`는 글자가 같다. 뜻에 「앞은 구현 시작 관문 하나, 뒤는 게이트 넷 모두」라고 적는다
- 결과 낱말의 묶음(지휘가 정함. 바꾸지 않는다)

  | 묶음 | 낱말 |
  |---|---|
  | `passed` | `pass` · `clean` · `formatted` · `paired` |
  | `blocked` | `blocked` |
  | `asked` | `ask` |
  | `noticed` | `warn` · `notice` · `shown` · `injected` · `drift` |
  | `skipped` | `skip` · `excluded` · `ignore` · `off` · `nocfg` · `nofile` · `nogit` · `noinput` · `nolist` · `norepo` · `noseat` · `notool` · `notworktree` · `noword` |
  | `unseen` | `error` · `unknown` · `badinput` · `nofmt` · `nopython` · `noyaml` |

  - 예외는 하나다: 결과가 `skip`이고 상세가 `error`이면 `unseen`이다
  - 낱말의 뜻은 그 낱말을 쓰는 훅의 코드를 읽고 한 줄로 쓴다. 꼭 적을 것: `norepo`는 git 레포 밖이거나 git이 없거나 실패했거나 레포 폴더로 옮기지 못한 것이다. `notworktree`는 워크트리가 아니거나 git이 실패한 것이다. `nocfg`는 git 레포인데 `.claude/harness.json`이 없는 것이고, git이 실패한 때는 여기가 아니라 `norepo`로 남는다. `noword`는 볼 글자가 입력에 없어 본체를 부르지 않은 것이고, 글자를 찾는 명령이 실패한 때에도 쓰인다. `nolist`는 목록 파일이 없어 검사하지 않은 것이다. `error`는 막은 줄에도 나온다. 식별자 훅이 검사를 못 해서 막은 때이고, 그때 거절 줄은 없다
  - 쓰는 곳을 못 찾은 낱말이 있으면 지우지 않고 `blocked`로 알린다
- 규칙 기록의 종류: 판정(`at`이 `계획` · `구현` · `null`) · 실림 · 다시 실음 · 거절 · 신호 · 관측. 종류마다 코드가 쓰는 키를 모두 적고, 늘 있지는 않은 키는 뜻에 「있을 때만」을 적는다
  - 판정의 `result` 낱말: `어김` · `모름` · `지킴` · `해당없음` · `답 없음` · `모르는 id` · `판정 없음`
  - 판정의 `call`은 판정 에이전트의 번호다. 도구 호출의 번호가 아니라서 거절 줄 · 관측 줄의 `call`과 잇지 않는다
  - 거절의 `origin`은 `project`이거나 키가 없다. 키가 없으면 하네스 훅의 거절이거나 칸이 생기기 전의 줄이다. `dir`도 없으면 뒤의 것이다
  - 관측: `result` · `after` · `why`의 낱말과 뜻, 낱말과 판정의 짝, `after`를 고르는 차례, 두 낱말이 겹칠 때의 뜻, 장면에 없는 사실을 다루는 법, 쌍은 그 장면만 보고 가른다는 것, 묶인 호출은 규칙이 막은 부분만 본다는 것을 `block-observer.md` 「판정」과 같은 글자로 옮긴다. `끝내 막힘`은 어느 규칙에 막혔든 같다. 줄의 단위는 호출과 규칙의 쌍이고, 거절 줄과 `call` · `rule`로 잇는다. 같은 쌍의 줄이 둘이면 나중 줄을 쓴다. `issue` · `pr`은 숫자이고 모르면 키가 없다
- `rule_ver`의 두 뜻을 따로 적는다: 관측 줄에서는 막힌 때 돌던 하네스 판이고 하네스 훅의 거절일 때만 있다. 넘길 줄에서는 도구가 적은 내용의 지문이고 하네스는 견주지 않는다
- 넘길 줄의 꼴은 싣지 않는다. 정본은 도구 레포의 결정 기록 「지휘에게 넘길 줄」이라고만 적는다. 넘길 줄의 `rule`과 수의 단위가 다를 수 있다는 것(`판정 틀림`의 수는 그 훅 전체를 센 값)도 한 줄 적는다
- 받은 표시의 키: `t` · `id` · `sum` · `bad` · `session` · `harness` · `file`. `sum`은 그 줄의 바이트에서 끝의 줄바꿈 한 글자만 뺀 것의 SHA-256이고 16진수 소문자 64자다
- 받은 사실을 쓴 기록의 키: `t` · `repo` · `branch` · `session` · `got` · `unused` · `wrong` · `harness`. `got`은 코드가 지시문에서 센 값이고, `unused` · `wrong`은 일한 세션이 스스로 가른 값이라고 적는다. 같은 레포와 브랜치의 줄이 둘이면 나중 줄을 쓴다
- `notes`에 적을 것: 칸은 더하기만 한다. 칸이나 낱말을 더하면 `version`을 올린다. 지금 코드에는 없고 옛 훅 기록에만 있는 낱말(`nonhuman` · `scoring`)이 있다
- 파일의 자리는 `paths.json`과 `hook-log.sh`에서 읽어 맞춘다. 위 예와 다르면 코드를 따른다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `python3 scripts/hook-scenes.py --records`가 낱말 · 묶음 · 칸의 차례를 견줘, 어긋남이 뒤 step의 것뿐이다: 훅 기록의 `call` · `origin`과 `fact_use.py`가 없다는 줄. 검증 세션이 이름 목록으로 견준다
- `python3 scripts/hook-scenes.py --self-check` 종료 0. 변이 5 ~ 12가 AC-19 · AC-20 · AC-34 · AC-46이다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `scripts/hook-scenes.py`를 돌리지 않는다(`--records`도 같다).
2. 단언이 수용 조건의 Then 문장을 그대로 보는지 읽고, `docs/plans/plugin-observe-2026-12-29/ARCHITECTURE.md`의 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/record-contract/index.json`의 이 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정**(`dotfiles/tests/` · `kits/`) 금지. 새 테스트 파일을 만들지 않는다. `scripts/hook-scenes.py`는 검증 세션이 쓴다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)와 `~/.config/claude-harness`(실제 기록)를 읽거나 쓰지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 설치된 플러그인 사본은 고치지 않는다. 손으로 돌려 볼 때는 `CLAUDE_HARNESS_HOOK_LOG`를 임시 폴더의 파일로 준다.
- 이미 있는 칸과 키를 빼거나 뜻을 바꾸지 않는다(R-1). 그래야 풀리면 `blocked`로 알린다.
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 경로 · 지휘 자리의 내용을 쓰지 않는다.
- 묶음 · 칸 이름 · 게이트 이름을 바꾸지 않는다. 다른 레포가 읽는 약속이다. 맞지 않으면 `blocked`로 알린다.
