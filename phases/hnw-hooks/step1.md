# Step 1: after-compact-reload

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/hnw-2026-12-22/PRD.md: 「무엇을」 · 「수용 조건」의 AC-5 · AC-6 · AC-7
- docs/plans/hnw-2026-12-22/ARCHITECTURE.md: 「불변 규칙」의 R-4 · R-7 · R-8 · 「코드 지도」의 `hooks/lib/rule_log.py` · 「상세 설계」의 「압축 뒤 다시 싣기」 · 「규칙 기록」의 `at: "다시 실음"` 줄
- plugins/claude-harness/hooks/lib/rule_log.py (고칠 파일. `after_compact`)
- plugins/claude-harness/hooks/lib/review_status.py: `transcript`(대화 기록 읽기. 불러 쓴다)

## 의도

- 채우는 수용 조건: AC-5 · AC-6 · AC-7 — 압축 뒤에 규칙이 이름이 아니라 본문으로 다시 보인다
- `tdd: false` — 이 레포에는 테스트가 없다(하네스 레포 ADR-072). 장면의 실행 출력으로 확인한다.

## 작업

- `plugins/claude-harness/hooks/lib/rule_log.py`의 `after_compact`만 고친다
- 낼 글의 차례와 칸마다의 조건은 ARCHITECTURE 「상세 설계」의 「압축 뒤 다시 싣기」 그대로다
  - 머리 줄: `[압축 뒤 다시 싣기] 표식 <6자>`. 표식은 낼 때마다 `secrets.token_hex(3)`으로 새로 만든다
  - 지금 단계: 훅 입력 `transcript_path`의 assistant 글에서 마지막 `단계 시작: ` 줄. 없으면 칸을 안 낸다
  - 쓰는 스킬: 대화 기록의 Skill 도구 호출 이름(입력의 `skill`). 겹치면 하나로, 뒤의 다섯까지
  - 규칙 판정 지침: 단계 줄이 있을 때만 한 줄
  - 규칙 본문: 지금 고르는 파일(그 세션에서 경로 조건으로 실린 것) 가운데 파일 이름이 `code-smells.md`인 것을 뺀다. 실린 차례대로 보고, 넣으면 합이 8,000자를 넘는 파일은 이름만 낸다. 뒤의 파일은 들어가면 싣는다. 8,000자에는 앞의 칸들도 든다
  - 지워졌거나 못 읽는 파일은 뺀다. 레포 밖을 가리키는 경로는 읽지 않는다(`Repo.relative`로 얻은 경로만 레포 최상위에 붙여 읽는다. 링크는 따라가지 않는다)
- 실을 것이 하나도 없으면(단계 줄 · 스킬 · 규칙 파일 모두 없음) 아무것도 내지 않고 줄도 쓰지 않는다
- 낸 뒤 규칙 기록에 `at: "다시 실음"` 줄 하나를 쓴다. 칸: `mark` · `chars` · `files` · `names`. 못 써도 낸 글은 그대로다
- 상한 8,000은 파일 위에 상수로 둔다. 대화 기록은 줄 단위로 읽고, 통째로 메모리에 올려 파싱하지 않는다(큰 기록에서 timeout 10초 안에 끝나야 한다)
- 가린 샘플(대화 기록 줄): `{"message":{"role":"assistant","content":[{"type":"text","text":"단계 시작: 구현 · demo"},{"type":"tool_use","name":"Skill","input":{"skill":"claude-harness:sdd"}}]}}`
- 가린 샘플(규칙 기록의 실림 줄): `{"t":"2026-12-22T10:00:00+09:00","repo":"demo","session":"s-0003","at":"실림","file":".claude/rules/a.md","reason":"path_glob_match","trigger":"src/x.ts"}`

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. 문법만 본다)
- 장면 AC-5: 임시 레포(`.claude/harness.json`과 `.claude/rules/a.md` · `b.md`가 있다)와 임시 규칙 기록(위 실림 줄 둘)을 만들고 `CLAUDE_HARNESS_RULE_LOG=$TMP/r`로 `python3 plugins/claude-harness/hooks/lib/rule_log.py after-compact`에 `{"session_id":"s-0003","cwd":"<임시 레포>","transcript_path":"<임시 기록>"}`를 넣는다. 출력에 두 파일의 본문과 `표식` 줄이 있고, `$TMP/r`의 달 파일에 같은 표식의 `다시 실음` 줄이 있다
- 장면 AC-6: `b.md`를 9,000자로 만들면 출력이 8,000자 안이고 `b.md`는 이름 줄로만 있다. `a.md`의 본문은 있다
- 장면 AC-7: 대화 기록에 가린 샘플 줄이 있으면 출력에 `단계 시작: 구현 · demo` · `claude-harness:sdd` · `rule-judge`가 있다
- 장면: 실림 줄의 파일이 `code-smells.md`면 본문도 이름도 안 나온다
- 장면: 실림 줄 · 단계 줄 · 스킬이 모두 없으면 출력이 비고 `다시 실음` 줄이 늘지 않는다
- 장면: 같은 입력으로 두 번 부르면 표식이 서로 다르다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. 문법 검사는 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/plans/hnw-2026-12-22/ARCHITECTURE.md`의 「불변 규칙」 · 「경계·의존 방향」, `docs/hook-authoring.md`의 기준 7줄.
3. 결과는 검증 세션이 `phases/hnw-hooks/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 step의 「작업」에 없는 훅 파일은 고치지 않는다. 다른 트랙이 기존 훅을 고치고 있다. 고쳐야 하면 멈추고 검증 세션에 알린다.
- 공개 레포다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 개인 기록의 글을 코드 · 주석 · 커밋에 쓰지 않는다.
