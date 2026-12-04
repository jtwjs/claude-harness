# Step 3: sdd-close-fallback

브랜치 `feature/herdr-seat`. 검증 세션과 같은 worktree를 차례로 쓴다. REVIEW 1회차 수정 step이다.

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `.claude/rules/non-obvious-patterns.md`
- `docs/herdr-seat-2026-12-05/ADR.md`(ADR-036 결정 4 · 5)
- `plugins/claude-harness/skills/sdd/SKILL.md` 「구현 세션 열기 (나눔 모드)」 절의 「닫기:」 줄(68줄 근처)
- `plugins/claude-harness/skills/conductor/references/session-end.md` 5번 항목(지휘가 남은 `-impl` 세션을 이름으로 찾아 닫는 안전망)

## 의도

- 채우는 수용 조건: AC-4(`sdd` 「구현 세션 열기」가 지휘 자리 환경 없이도 따라 할 수 있다)
- 이유: 리뷰 1회차 지적. 「닫기:」 줄은 검증 세션이 구현 세션을 닫으라고만 한다. 칸으로 연 세션을 닫는 방법은 지휘 자리 환경 몫이고 검증 세션은 지휘 자리 문서를 읽지 않는다. 지금 환경의 띄우기 스크립트에도 닫는 명령이 없다. 검증 세션이 이 줄을 따를 수 없다
- `tdd: false`인 이유: 스킬 글 변경이고 이 글을 읽는 테스트가 없다. 검증 세션이 읽기 대조로 확인한다

## 작업

1. `sdd/SKILL.md` 「닫기:」 줄 뒤에 이 뜻을 더한다: 닫는 방법이 지시문에 없으면 닫지 않고, 그 사실을 지휘에 한 줄 보고한다. 지휘가 세션 끝 정리에서 `<레포>-<트랙>-impl` 이름으로 찾아 닫는다. 앞 문장(「PR이 머지되면 검증 세션이 구현 세션을 닫고 지휘에 한 줄 보고한다」)은 그대로 둔다
2. 같은 절의 다른 줄은 고치지 않는다
3. 하네스 글 규칙: 강조어 대신 평이한 문장으로 쓴다. 세션 여는 도구의 이름과 명령을 쓰지 않는다
4. 커밋은 하나. 메시지는 파일로 써서 `git commit -F`로 쓴다. 커밋 전에 `bash hooks/test.sh --since HEAD`를 돌린다

## Acceptance Criteria

- `sdd/SKILL.md` 「닫기:」 줄에 「닫는 방법이 지시문에 없으면 닫지 않고 지휘에 한 줄 보고한다」는 뜻이 있다(검증 세션이 읽고 대조)
- `grep -rnE "claude --bg|claude (attach|logs|stop|rm|agents)|backgrounded" plugins/claude-harness` 가 0줄 그대로다
- `bash hooks/test.sh --since HEAD`(`verify.$step.test`) 통과
- `verify.typecheck` · `verify.build`는 설정에 없다

## 검증 절차

1. 검증 세션이 `tests_unchanged.py <step 시작 sha>`와 `tests_pass.py`를 차례로 돌린다
2. 검증 세션이 「닫기:」 줄을 읽고 위 AC와 대조한다. 바뀐 줄이 한 줄인지 diff로 본다
3. 결과는 검증 세션이 `phases/herdr-seat/index.json`에 적는다. 구현 세션은 적지 않는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정(`hooks/tests/**` · `hooks/test.sh` · `hooks/test-map.tsv`) 금지
- 이 step에서 바꿀 파일은 `sdd/SKILL.md` 하나다
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다. `docs/herdr-seat-2026-12-05/`도 구현 세션은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다
- 공개 레포이므로 커밋하기 전에 더한 줄에서 사람 이름 · 실제 경로 · 개인 키 설정 · 띄우기 스크립트 경로를 찾아서 뺀다
