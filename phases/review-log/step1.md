# Step 1: trace-columns

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/review-log-2026-12-25/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1 · AC-2 · AC-3 · AC-4 · AC-5 · AC-13
- docs/plans/review-log-2026-12-25/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-3 · R-4 · R-6 · R-9 · 「코드 지도」의 `review_trace.py` · `review_status.py` · 「상세 설계」의 칸 표(`harness` · `model` · `agent` · `tokens` · `tools` · `read`)와 「세는 법」
- docs/plans/review-log-2026-12-25/ADR.md: ADR-121의 「읽은 범위의 꼴」 · 「비용 칸의 꼴」
- docs/hook-authoring.md
- plugins/claude-harness/hooks/lib/review_status.py (통째로. `main()`의 `extra`를 만드는 자리와 `transcript()`가 따라야 할 패턴이다)
- scripts/hook-scenes.py: `rvt-`로 시작하는 장면과 그 준비 함수(검증 세션이 쓴 기대 값이다. 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-3 · AC-4 · AC-5 · AC-13. 끝 훅이 대화 기록에서 읽은 범위 · 모델 · 토큰 · 도구 수 · 서브에이전트 번호를 세고 하네스 버전을 읽어 리뷰 줄에 더한다

## 작업

- 새 파일 `plugins/claude-harness/hooks/lib/review_trace.py`를 만든다. 표준 라이브러리만 쓴다. `review_status.py`를 불러오지 않는다. `sys.dont_write_bytecode = True`를 둔다
  - `columns(data, body, root=None) -> dict`: 훅 입력 사전과 보고 글을 받아 리뷰 줄에 더할 칸을 낸다. 칸마다 따로 `try`로 감싸, 한 칸이 예외를 내면 그 칸만 빠진다(R-1). 이 step에서 내는 칸은 `harness` · `model` · `agent` · `tokens` · `tools` · `read`다. 차례도 이 차례다
  - 대화 기록 읽기: `data["agent_transcript_path"]`의 줄을 JSON으로 읽고 깨진 줄은 건너뛴다. 파일을 못 열면 대화 기록에서 나오는 다섯 칸을 모두 뺀다
  - 마지막 글 견주기와 다시 읽기, 대화 줄 · 받은 글 · 센 범위 · 준 파일 · 갈래 · `diff`의 뜻은 ARCHITECTURE 「상세 설계」의 「세는 법」을 글자 그대로 따른다. 거기 없는 경우를 만나면 짐작해 정하지 않고 멈춰 검증 세션에 알린다
  - 못 잰 값은 0으로 쓰지 않는다(R-2). 셸 명령은 풀어 읽지 않는다(R-6)
  - 경로는 레포 기준 상대 경로만 낸다. 홈 폴더 경로를 장부에 남기지 않는다(R-4)
- `plugins/claude-harness/hooks/lib/review_status.py`의 `main()`: `closed` 칸을 만든 뒤, 따로 감싼 `try` 안에서 `review_trace.columns(data, body)`를 불러 `extra`에 더한다. 새 칸은 지금 칸들 뒤에 온다. 머리 주석(파일 맨 위 문서 글)에 새 칸 여섯을 「리뷰 줄에 … 남긴다」 꼴의 묶음 하나로 적는다. 지금 있는 묶음의 글투를 따른다
- 장부를 읽는 `pr_merge_ok.py` · `review_call.py`와 `rule_log.py` · `hooks.json`은 고치지 않는다(R-3)
- 가린 샘플: 리뷰어 대화 기록의 줄 꼴(값 · 이름 · 경로는 가짜다)

  ```json
  {"type": "user", "agentId": "a0000000000000001", "isSidechain": true, "message": {"role": "user", "content": "ROLE: 첫 리뷰\nCOMMIT: aaaa…\nROOT: /tmp/repo\nDIFF: /tmp/x/review.diff\nFILES:\n- /tmp/repo/src/a.py\n- /tmp/repo/src/gone.py (지움)\nCRITERIA: /tmp/x/criteria.md"}}
  {"type": "attachment", "agentId": "a0000000000000001"}
  {"type": "api-request-blob", "message": {"role": "assistant", "content": [{"type": "tool_use", "id": "toolu_01", "name": "Read", "input": {"file_path": "/tmp/repo/src/a.py"}}]}}
  {"type": "assistant", "agentId": "a0000000000000001", "message": {"role": "assistant", "id": "msg_01", "model": "sample-model-1", "content": [{"type": "tool_use", "id": "toolu_01", "name": "Read", "input": {"file_path": "/tmp/repo/src/a.py"}}], "usage": {"input_tokens": 2, "cache_creation_input_tokens": 100, "cache_read_input_tokens": 0, "output_tokens": 40}}}
  {"type": "user", "agentId": "a0000000000000001", "message": {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "toolu_01", "content": "…"}]}}
  {"type": "assistant", "agentId": "a0000000000000001", "message": {"role": "assistant", "id": "msg_01", "model": "sample-model-1", "content": [{"type": "tool_use", "id": "toolu_02", "name": "Bash", "input": {"command": "sed -n 1,20p /tmp/repo/src/b.py"}}], "usage": {"input_tokens": 2, "cache_creation_input_tokens": 100, "cache_read_input_tokens": 0, "output_tokens": 40}}}
  {"type": "assistant", "agentId": "a0000000000000001", "message": {"role": "assistant", "id": "msg_02", "model": "sample-model-1", "content": [{"type": "text", "text": "보고 글 … REVIEW-RESULT aaaa… resolved=-"}], "usage": {"input_tokens": 2, "cache_creation_input_tokens": 10, "cache_read_input_tokens": 100, "output_tokens": 90}}}
  ```

  - 같은 메시지 번호(`msg_01`)가 두 줄에 나온다. 사용량은 한 번만 센다
  - 요청 사본 줄(`api-request-blob`)에 같은 도구 호출이 한 번 더 나온다. 세지 않는다
  - 실패한 도구 결과에는 `"is_error": true`가 붙는다
  - 훅 입력 꼴: `{"agent_type": "claude-harness:code-reviewer", "cwd": "/tmp/repo", "agent_transcript_path": "/tmp/x/agent-a0000000000000001.jsonl", "last_assistant_message": "보고 글 … REVIEW-RESULT aaaa… resolved=-"}`

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. 이 레포의 `verify`에는 이것뿐이다)
- `python3 scripts/hook-scenes.py`가 어긋남 0 — 검증 세션이 돌린다. `rvt-`로 시작하는 장면이 이 step의 수용 조건이다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 장면 검사와 판정 스크립트를 돌리지 않는다. 문법 검사는 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/plans/review-log-2026-12-25/ARCHITECTURE.md`의 「경계 · 의존 방향」과 불변 규칙.
3. 결과는 검증 세션이 `phases/review-log/index.json`의 이 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · `scripts/hook-scenes.py` 수정 · 버전 파일 셋(`plugins/claude-harness/.claude-plugin/plugin.json` · `.claude-plugin/marketplace.json` · `.claude/harness.json`) 수정 금지. 버전은 검증 세션이 이미 올렸다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 대화 기록의 꼴은 위 가린 샘플로만 본다.
- 끝 훅 스크립트를 셸에서 직접 부르지 않는다. 직접 부르면 가드가 막는다. 돌려 봐야 하면 `review_trace.py`의 함수를 불러 본다.
- tdd: false — 이 레포는 테스트 파일을 두지 않는다(하네스 레포 ADR-072). 장면은 검증 세션이 먼저 써서 넘긴다.
