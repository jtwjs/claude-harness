# Step 2: review-status-hook

## 읽어야 할 파일

- CLAUDE.md, docs/rvg-2026-12-06/{PRD,ARCHITECTURE,ADR}.md (ADR-044 결정 1~4), docs/rvg-2026-12-06/DESIGN-DOC.md 「10. 상세 설계」
- `plugins/claude-harness/hooks/hooks.json` — 등록 꼴
- `plugins/claude-harness/scripts/local_verify.py` — 커밋 상태를 올리는 gh 꼴(`gh api -X POST repos/{owner}/{repo}/statuses/<sha> -f state=… -f context=… -f description=…`, 폴더는 레포)
- `plugins/claude-harness/hooks/lib/pr_merge_ok.py` — gh 시간 상한을 환경 변수로 읽는 꼴
- 테스트(검증 세션이 이미 커밋): 하네스 레포 `hooks/tests/review-status.sh`

## 의도

- 채우는 수용 조건: AC-5 · AC-6 · AC-7 · AC-8 · AC-11 · AC-12 · AC-13 — `code-reviewer`가 끝나면 훅이 결과를 커밋 상태로 남긴다

## 작업

- 새 파일 `plugins/claude-harness/hooks/lib/review_status.py`(실행은 `python3 <경로>`, 인자 없음, 표준 입력 JSON 하나)
  - 입력 키: `agent_type` · `cwd` · `agent_transcript_path` · `last_assistant_message`(없을 수 있음)
  - `agent_type`이 `claude-harness:code-reviewer`가 아니면 아무것도 하지 않고 종료 0(gh 호출 0번)
  - 보고 글 찾기(순서): 기록 파일(JSONL)에서 `message.role == "assistant"`인 줄의 `content` 중 `type == "tool_use"` · `name == "SubagentHandback"`인 마지막 것의 `input.message` → 없으면 입력의 `last_assistant_message` → 없으면 기록 파일의 마지막 assistant `type == "text"` 글
  - 결과 줄: 보고 글에서 정규식 `^REVIEW-RESULT ([0-9a-f]{40}) resolved=(-|[0-9a-f]{7}-\d+(,[0-9a-f]{7}-\d+)*)\s*$`(여러 줄 모드)에 맞는 마지막 줄
  - 지적 번호 줄: `^- \[([0-9a-f]{7}-\d+)\] (🔴|🟡|⚠️)` 에 맞는 줄. 번호 → 등급(🔴 · 🟡 · ⚠️) · 줄 글 앞 200자
  - 장부: `git -C <cwd> rev-parse --git-path claude-review.json`(상대 경로면 cwd 기준). 꼴 `{"<브랜치>": {"open": {"<번호>": "<등급> <줄 글>"}, "reviews": [{"sha": …, "new": [...], "resolved": [...]}]}}`. 브랜치는 `git -C <cwd> rev-parse --abbrev-ref HEAD`. 파일이 없거나 JSON이 깨졌으면 빈 장부로 본다
  - 결과 줄이 없으면: 장부는 고치지 않는다. `git -C <cwd> rev-parse HEAD` 커밋에 `failure` · 설명 「결과 줄 없음 — 리뷰를 다시 부른다」
  - 결과 줄이 있으면: open = 앞 open에서 `resolved` 번호(장부에 있는 것만) 지움 + 이번 지적 번호 줄 더함. 장부의 그 브랜치에 open과 reviews 한 줄을 쓴다
  - 상태: open이 비면 `success` · 「남은 지적 없음」, 아니면 `failure` · 「남은 지적 🔴 a · 🟡 b · 확인 필요 c」(⚠️를 확인 필요로 센다). 설명에 지적 글 · 경로를 넣지 않는다
  - 올리기: `gh api -X POST repos/{owner}/{repo}/statuses/<결과 줄 커밋> -f state=<…> -f context=code-review -f description=<…>`, `cwd=<cwd>`, 시간 상한 `CLAUDE_REVIEW_STATUS_TIMEOUT` 초(기본 10)
  - 올리기가 실패(종료 코드 0 아님 · 시간 초과 · gh 없음)하면 종료 0, 표준 출력에 JSON `{"systemMessage": "리뷰 체크를 올리지 못했다 — push 뒤 리뷰를 다시 부른다"}` 한 줄. 장부는 이미 쓴 상태로 둔다
  - 그 밖 어떤 예외도 종료 0으로 끝낸다(훅이 세션을 막지 않는다). 성공하면 출력 없음
- `plugins/claude-harness/hooks/hooks.json`에 최상위 `"SubagentStop"` 항목 하나를 더한다(지휘 승인, 이 한 줄 묶음만):
  `{"matcher": "^claude-harness:code-reviewer$", "hooks": [{"type": "command", "command": "python3 \"${CLAUDE_PLUGIN_ROOT}/hooks/lib/review_status.py\"", "timeout": 30}]}`
- 가린 샘플(기록 파일 한 줄, 넘김 도구 꼴):
  `{"message": {"role": "assistant", "content": [{"type": "tool_use", "name": "SubagentHandback", "input": {"message": "요약\n- [abc1234-1] 🟡 a.py:3 — 경고\nREVIEW-RESULT abc1234def5678abc1234def5678abc1234def56 resolved=-"}}]}}`
- 가린 샘플(끝 훅 입력): `{"hook_event_name": "SubagentStop", "agent_type": "claude-harness:code-reviewer", "agent_id": "a1", "cwd": "/tmp/repo", "agent_transcript_path": "/tmp/t.jsonl"}`

## Acceptance Criteria

- `verify."$step".test` = `bash hooks/test.sh --since {since}` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: `지적 없음: success 한 번(결과 줄 커밋)` · `다른 에이전트: gh 0번`
  - 비정상 입력: `결과 줄 없음: HEAD 에 failure` · `넘김 도구 없음: 마지막 글에서 결과 줄`
  - 실패 경로: `🟡 하나: failure` · `확인 필요 하나: failure` · `올리기 실패: 종료 0 · systemMessage · 장부는 씀`
  - 상태 전이: `앞 🟡 안 고침: failure · 장부에 남음` · `앞 🟡 고침: success · 장부 비움`
  - 동시성: 해당 없음: 리뷰는 트랙 worktree에서 하나씩 끝난다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트를 돌리지 않는다. `python3 -m py_compile` · `python3 -m json.tool hooks.json`은 돌려도 된다.
2. 아키텍처 체크리스트 대조 — 플러그인 훅은 개발 쪽 파일을 불러오지 않는다(레포 `CLAUDE.md` 「구조」).
3. 결과는 검증 세션이 `phases/rvg/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지.
- `hooks.json`은 `SubagentStop` 항목 하나만 더한다. 다른 항목을 고치지 않는다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서는 예외다.
- 커밋 메시지 · 셸 명령에 머지 명령 글자를 쓰지 않는다.
