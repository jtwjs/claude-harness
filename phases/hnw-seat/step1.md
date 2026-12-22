# Step 1: harness-judged

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/hnw-2026-12-22/PRD.md: 「무엇을」 · 「수용 조건」의 AC-16
- docs/plans/hnw-2026-12-22/ARCHITECTURE.md: 「불변 규칙」의 R-7 · 「코드 지도」의 `bin/harness-judged` · `hooks/hypothesis-gate.sh` · 「상세 설계」의 「짧은 판정 명령」
- plugins/claude-harness/bin/claude-harness (따를 꼴: 자기 위치에서 플러그인 폴더를 얻는 법)
- plugins/claude-harness/hooks/lib/ledger.py: 머리 주석과 `append`(고치지 않는다)
- plugins/claude-harness/hooks/hypothesis-gate.sh (지시문 한 줄을 고친다)

## 의도

- 채우는 수용 조건: AC-16 — 지휘가 사람 프롬프트마다 붙이는 명령이 30자 안으로 준다
- `tdd: false` — 이 레포에는 테스트가 없다(하네스 레포 ADR-072). 장면의 실행 출력으로 확인한다.

## 작업

- 새 파일 `plugins/claude-harness/bin/harness-judged`(bash, 실행 권한)
  - 꼴: `harness-judged <h><r><a> [inbox]`. 세 글자는 차례로 hyp · rec · acc이고 `t`나 `f`만 받는다
  - 하는 일: 자기 실제 위치(`bin/`의 부모)에서 `hooks/lib/ledger.py`를 찾아 `append repo=<레포> hyp=<true|false> rec=… acc=… [src=inbox]`로 부른다. 종료 코드와 stderr는 `ledger.py`의 것을 그대로 낸다
  - 레포 이름: 지금 폴더의 git 최상위 폴더 이름. git 밖이면 지금 폴더 이름. `^[A-Za-z0-9._-]{1,100}$`에 안 맞으면 `unknown`(`hypothesis-gate.sh`가 지금 쓰는 규칙과 같다)
  - 인자 꼴이 틀리면 아무것도 쓰지 않고 종료 2와 stderr 한 줄(쓰는 법)
  - 링크를 푸는 법은 `bin/claude-harness`와 같게 한다(`readlink -f`를 쓰지 않는다). `$(...)` 안에서 `case`를 쓰지 않는다
- `plugins/claude-harness/hooks/hypothesis-gate.sh`: 지시문(`printf`)의 명령 자리만 바꾼다
  - 지금: `python3 "${HERE}/lib/ledger.py" append repo=${repo} hyp=<true|false> rec=<true|false> acc=<true|false>${_src}`
  - 새 글자: `harness-judged <t|f><t|f><t|f>${_inbox}` — `_inbox`는 질문함 답일 때 ` inbox`, 아니면 빈 글자다. 세 글자의 차례가 hyp · rec · acc라는 말을 지시문에 한 구절 넣는다
  - `hyp` · `rec` · `acc`의 뜻을 설명하는 뒷부분과 「원장 쓰기 실패를 미리 한 줄로」 검사는 그대로 둔다. 지시문은 지금보다 길어지지 않는다
- `ledger.py`와 원장 줄의 칸은 바꾸지 않는다(R-7). 옛 세션은 옛 명령을 계속 부른다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. 문법만 본다)
- 장면 AC-16 ①: 임시 git 레포(폴더 이름 `demo`)에서 `CLAUDE_HYPOTHESIS_LEDGER=$TMP/l.jsonl plugins/claude-harness/bin/harness-judged tff` → 종료 0, `$TMP/l.jsonl`의 마지막 줄 키가 `ts` · `repo` · `hyp` · `rec` · `acc`이고 값이 `demo` · true · false · false다
- 장면 AC-16 ②: `… harness-judged ftt inbox` → 줄에 `"src": "inbox"`가 있다
- 장면: `harness-judged tx` · `harness-judged` · `harness-judged ttt other`는 종료 2이고 원장 줄 수가 그대로다
- 장면: 링크로 불러도(`ln -s` 한 경로) 같은 줄이 붙는다
- 장면 AC-16 ③: 지휘 자리 꼴을 흉내 낸 입력으로 `hypothesis-gate.sh`를 돌린 출력의 명령(`harness-judged`부터 인자 끝까지)이 30자 안이다. 지휘 자리 판별은 검증 세션이 임시 설정으로 채운다
- `grep -c 'ledger.py\\" append' plugins/claude-harness/hooks/hypothesis-gate.sh` 가 0이다(주석의 `ledger.py append` 설명은 남아도 된다. 세는 것은 지시문의 따옴표 꼴이다)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. 문법 검사는 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/plans/hnw-2026-12-22/ARCHITECTURE.md`의 「불변 규칙」 · 「경계·의존 방향」, `docs/hook-authoring.md`의 기준 7줄.
3. 결과는 검증 세션이 `phases/hnw-seat/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 step의 「작업」에 없는 훅 파일은 고치지 않는다. 다른 트랙이 기존 훅을 고치고 있다. 고쳐야 하면 멈추고 검증 세션에 알린다.
- 공개 레포다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 개인 기록의 글을 코드 · 주석 · 커밋에 쓰지 않는다.
