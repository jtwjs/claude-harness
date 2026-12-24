# Step 6: debugger-fix-place-wording

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/agents/root-cause-debugger.md 의 「출력 형식」 3번 「수정안」과 그 아래 「고칠 곳」 줄

## 의도

- 채우는 수용 조건: AC-5 — 올리기 전 글 시험(새 맥락 에이전트가 글만 따라 해 봄)이 「고칠 곳」 줄에서 추측한 곳 둘을 냈다. 못 가를 때의 꼴과 「다시 시도」의 뜻이다
- tdd: false — 이 레포에는 테스트가 없고 새 테스트를 쓰지 않는다(하네스 레포 ADR-072)

## 작업

`plugins/claude-harness/agents/root-cause-debugger.md` 한 파일의 「고칠 곳」 줄 하나만 고친다. 다른 줄은 건드리지 않는다.

- 지금 글자: - **고칠 곳**: 코드 · 설정 · 바깥 서비스 가운데 어디인지 적는다. 다시 시도하면 풀리는지는 따로 한 줄로 적는다
- 새 글자: - **고칠 곳**: 코드 · 설정 · 바깥 서비스 가운데 어디인지 적는다. 하나로 못 가르면 후보와, 가르는 데 필요한 정보를 적는다. 같은 일을 다시 돌리면 풀리는지는 따로 한 줄로 적는다. 모르면 모른다고 적는다

들여쓰기는 지금 줄 그대로 둔다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `grep -c '하나로 못 가르면' plugins/claude-harness/agents/root-cause-debugger.md` 가 1
- `grep -c '같은 일을 다시 돌리면' plugins/claude-harness/agents/root-cause-debugger.md` 가 1
- `git diff --numstat <넘긴 sha>..HEAD` 에 이 파일 하나만 나오고 더한 줄 1 · 지운 줄 1이다

## 검증 절차

1. 검증 세션이 위 AC 명령과 판정 스크립트 둘을 실행한다. 구현 세션은 테스트와 판정 스크립트를 돌리지 않는다.
2. 결과는 검증 세션이 `phases/ops-log-report-log-lint/index.json`의 해당 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(`docs/`의 지난 설계 · `phases/*/`)은 고치지 않는다.
- 공개 레포다. 사람 이름 · 개인 컴퓨터의 실제 경로를 쓰지 않는다.
