# Step 4: hook-scenes

`tdd: false`(사유: 이 레포는 테스트를 두지 않는다, ADR-072. 이 step이 고치는 파일이 그 대신 쓰는 장면 검사다).

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/hkf-guard-fixes-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1 ~ AC-14 전부
- docs/plans/hkf-guard-fixes-2026-12-23/ARCHITECTURE.md: 「불변 규칙」의 R-10 · 「코드 지도」의 `scripts/hook-scenes.py` · 「테스트 전략」 · 「상세 설계」의 「이유 글」 · 「시간 상한」 · 「훅 기록의 까닭 코드」
- .claude/rules/non-obvious-patterns.md: 「훅 테스트에서 전체 마감을 호출 하나의 제한보다 짧게 주면」 줄 · 「`GIT_TERMINAL_PROMPT=0` · 빈 전역 설정만으로는」 줄 · 「막거나 세는 규칙에 예외를 더하면」 줄
- scripts/hook-scenes.py (고칠 파일. 통째로 읽는다. 따를 패턴: `bdb` · `setup_*` · `SETUPS` · `isolated_env` · `run_scene` · `MERGE_WORDS` · `check_merge` · `self_check`)
- plugins/claude-harness/hooks/lib/pr_merge_ok.py (읽기만. 판정기가 gh를 어떤 인자로 부르고 응답의 어느 칸을 읽는지)
- plugins/claude-harness/hooks/lib/review_status.py (읽기만. `FIRST` · `VERIFY` · `carries`가 부르는 git)

## 의도

- 채우는 수용 조건: AC-1 ~ AC-14. 조건마다 장면이 하나 이상 있다

## 작업

- 바꿀 파일은 `scripts/hook-scenes.py` 하나다
- 장면의 `ac` 칸에 수용 조건 번호를 적는다. 한 조건이 여러 경우를 말하면(AC-4의 일곱, AC-8의 여섯) 경우마다 장면을 따로 둔다
- 준비 함수를 더한다: 스크래치 레포(origin 주소 · 브랜치 · 커밋), 장부 파일, 가짜 gh(임시 폴더의 실행 파일, PATH 맨 앞), 지휘 설정 파일(임시 홈의 `.claude/conductor.json`)을 만든다. 가짜 gh는 받은 인자에 따라 정해 둔 응답을 표준 출력으로 낸다. 판정기가 부르는 호출(PR 보기 · 바뀐 파일 목록 · 기준 브랜치의 설정 파일 · 커밋 상태 설명 · 기본 브랜치)마다 응답을 둔다. 판정기를 고치지 않고 맞춘다
- 가짜 gh와 장부는 이 파일 안에서 만든다. 레포에 따로 파일을 두지 않는다
- 판정기를 바로 부르는 장면(`argv`가 `python3 <훅 폴더>/lib/pr_merge_ok.py <명령>`)과 위험 명령 훅을 거치는 장면(AC-1 · AC-2 · AC-4의 훅 기록)을 가른다
- 리뷰 기록 때문에 종료 1을 기대하는 장면은 표준 출력에 `report`와 「리뷰 기록」이 있는지 단언한다. AC-12는 거꾸로다: 「리뷰 기록」이 없고 고치기 전과 같은 이유 낱말이 있는지 단언한다
- 기대값에 훅 기록의 상세 칸을 견주는 키를 하나 더한다(지금은 결과 칸만 본다). AC-4의 훅 장면이 `pr-merge-record`(지휘 설정 없음 · 확인 창)를 단언한다. AC-2는 상세가 `review-status-direct`인지 단언한다
- AC-14: 가짜 git을 PATH 앞에 두어 이어 적기 판정의 git diff가 오래 걸리게 한다. 장부 확인 상한(`CLAUDE_PR_MERGE_LEDGER_TIMEOUT`)은 2초로 준다. gh 호출 제한(`CLAUDE_PR_MERGE_TIMEOUT`)은 건드리지 않는다. 이유가 「리뷰 기록을 시간 안에 보지 못했다」인지와 걸린 시간이 8초 안인지를 단언한다. 걸린 시간을 견주는 기대값 키가 없으면 하나 더한다
- 조건 낱말 표 `MERGE_WORDS`에 `6: "리뷰 기록"`을 더한다
- 장면의 명령 글에서 리뷰 체크 이름과 상태 주소 낱말은 이 파일의 지금 방식대로 문자열을 나눠 적는다(예: 지금 있는 `PUSH_WORD = "pu" + "sh"`). 막는 장치를 비켜 가는 꼴은 적지 않는다(R-10). AC-1의 네 명령은 평범한 꼴 넷이다: 커밋 상태를 읽는 gh 호출 · 그 읽기와 PR 본문 고치기를 이은 줄 · 낱말 셋이 든 커밋 메시지 · 커밋 상태를 올리는 gh 호출
- 격리: 장면이 진짜 gh · 진짜 지휘 설정 · 진짜 장부를 읽지 않게 한다. 임시 홈과 PATH로 막는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `python3 scripts/hook-scenes.py`가 종료 0이다. 검증 세션이 돌린다(구현 세션은 돌리지 않는다)
- `git diff --name-only <넘김 sha>`가 `scripts/hook-scenes.py` 하나다
- 장면의 `ac` 칸에 AC-1 ~ AC-14가 모두 있다: `grep -o 'AC-[0-9]*' scripts/hook-scenes.py | sort -u`

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다.
2. 검증 세션이 변이를 본다: step 2 · 3의 고침을 임시로 되돌린 파일로 장면을 돌려, 새 장면이 어긋남을 내는지 확인한다.
3. 결과는 검증 세션이 `phases/hkf-guard-fixes/index.json`의 이 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 금지. 지금 있는 장면의 기대값은 바꾸지 않는다. 바꿔야 한다고 보면 이유를 검증 세션에 알리고 멈춘다.
- 플러그인 파일(`plugins/`)은 이 step에서 고치지 않는다. 장면이 판정기와 어긋나면 고치지 않고 검증 세션에 알린다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 실제 장부 파일도 읽지 않는다. 꼴은 `phases/hkf-guard-fixes/step2.md`의 가린 샘플을 쓴다.
- 훅이 이 step의 시험 명령을 막으면 다른 명령으로 돌려 하지 않는다. 그래도 막히면 검증 세션에 알리고 멈춘다.

## 가린 샘플: 판정기가 읽는 gh 응답의 꼴

값은 지어낸 것이다. 칸 이름은 판정기 코드에서 확인한다.

```json
{"headRefOid": "2222222222222222222222222222222222222222", "baseRefName": "main", "headRefName": "feature/sample", "body": "## ⚠️ Risk Score: 10/100\n", "changedFiles": 1, "url": "https://github.com/sample-owner/sample-repo/pull/7",
 "statusCheckRollup": [
  {"__typename": "CheckRun", "name": "build", "conclusion": "SUCCESS"},
  {"__typename": "StatusContext", "context": "<리뷰 체크 이름>", "state": "SUCCESS"}
 ]}
```

바뀐 파일 목록은 파일마다 한 줄이다.

```json
{"filename": "src/sample.py", "previous_filename": null, "patch": "@@ -1 +1 @@\n-a\n+b"}
```
