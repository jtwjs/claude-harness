# Step 4: template-ops-owner-key

`tdd: false` — 사유: 이 레포에는 테스트가 없다(ADR-072). 고칠 시험 파일도 없다.

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/ops-log-2026-12-24/PRD.md: 「무엇을」 · 「수용 조건」의 AC-4
- docs/plans/ops-log-2026-12-24/ARCHITECTURE.md: 「상태 관리 규약」 · 「상세 설계」의 설정 키 줄
- docs/plans/ops-log-2026-12-24/ADR.md: 「누가 맡는지의 답을 적는 자리」(값 셋은 여기서 읽는다)
- plugins/claude-harness/templates/.claude/harness.json (고칠 파일. `docs` 블록의 꼴을 따른다)
- plugins/claude-harness/templates/stacks/README.md: 「장부」 절

## 의도

- 채우는 수용 조건: AC-4의 받침 — 설치가 답을 적을 키가 설정 틀에 있어야 한다
- 같이 하는 것: 스택 안내 글 「장부」 절의 운영 줄이 「모든 레포에 깐다」고 적혀 있어, 새 갈림과 어긋난다

## 작업

1. `plugins/claude-harness/templates/.claude/harness.json`: `docs` 블록과 `hooks` 블록 사이에 `ops` 블록을 더한다. 꼴은 `docs` 블록과 같다(`$comment` 한 줄과 빈 값). 값 셋의 이름은 ADR 「누가 맡는지의 답을 적는 자리」의 것이다.

   ```json
   "ops": {
     "$comment": "owner: 배포와 서버를 누가 맡나. \"other\"(다른 사람이 맡는다) · \"frontend\"(화면 배포만 한다) · \"full\"(서버와 DB까지 맡는다). harness-init 이 물어서 채운다. 키가 없거나 비었거나 셋 밖의 값이면 모르는 것으로 보고 다음 설치 · 업그레이드가 묻는다. 맡는 사람이 바뀌면 사람이 이 값을 고친다.",
     "owner": ""
   },
   ```

   다른 키와 주석은 바꾸지 않는다. 파일이 JSON으로 읽혀야 한다.

2. `plugins/claude-harness/templates/stacks/README.md` 「장부」 절의 운영 줄을 바꾼다.

   - 지금: ``- 운영: 레포 `.claude/rules/operations.md`. 틀은 `ops/ledger/operations.md`, 채점 기준은 `ops/ledger/checkpoints.md`다. 팩과 상관없이 모든 레포에 깐다. 배포 흔적이 없으면 결정 칸이 「미정: 배포 전」이다(하네스 레포 ADR-055 D1 · D6)``
   - 새 글자: ``- 운영: 레포 `.claude/rules/operations.md`. 틀은 `ops/ledger/operations.md`, 채점 기준은 `ops/ledger/checkpoints.md`다. 팩과 상관없이 본다. 배포와 서버를 누가 맡는지(`.claude/harness.json`의 `ops.owner`)에 따라 갈린다. 다른 사람이 맡으면 깔지 않고, 화면 배포만 하면 `harness-init`의 남기는 줄만 깔고, 서버까지 맡으면 틀 전체를 깐다(하네스 레포 ADR-120). 배포 흔적이 없으면 결정 칸이 「미정: 배포 전」이다(하네스 레포 ADR-055 D1 · D6)``

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0 (`verify.test`는 비어 있다: 이 레포에는 테스트가 없다)
- `python3 -c 'import json;d=json.load(open("plugins/claude-harness/templates/.claude/harness.json"));print(d["ops"]["owner"]=="", list(d).index("ops")==list(d).index("docs")+1)'`가 `True True`를 낸다
- `grep -c '팩과 상관없이 모든 레포에 깐다' plugins/claude-harness/templates/stacks/README.md`가 0이다
- `grep -cF 'ops.owner' plugins/claude-harness/templates/stacks/README.md`가 1이다

## 검증 절차

1. 검증 세션이 위 AC 명령과 판정 스크립트 둘을 돌린다.
2. 설정 틀의 다른 키가 그대로인지 diff로 본다.
3. 결과는 검증 세션이 `phases/ops-owner-questions/index.json`의 이 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 레포 자신의 `.claude/harness.json`은 이 step에서 고치지 않는다(버전은 step 8).
