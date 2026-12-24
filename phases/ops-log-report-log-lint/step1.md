# Step 1: debugger-report-lines

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/ops-log-2026-12-24/PRD.md: 「무엇을」 · 「수용 조건」의 AC-5
- docs/plans/ops-log-2026-12-24/ARCHITECTURE.md: 「불변 규칙」의 R-8 · 「코드 지도」의 `agents/root-cause-debugger.md`
- plugins/claude-harness/agents/root-cause-debugger.md (통째로)

## 의도

- 채우는 수용 조건: AC-5 — 보고에 못 본 근거와 고칠 곳이 늘 적히게 하는 글이 이 파일이다
- tdd: false — 이 레포에는 테스트가 없고 새 테스트를 쓰지 않는다(하네스 레포 ADR-072)

## 작업

`plugins/claude-harness/agents/root-cause-debugger.md` 한 파일만 고친다. 새 절을 만들지 않는다. 있는 줄에 붙이거나 그 절에 줄을 더한다. 강조(굵게 · 🔴)를 새로 쓰지 않고 평범한 문장으로 쓴다. 아래 새 글자를 줄째로 쓴다. 문장은 다듬어도 되고 뜻은 바꾸지 않는다.

1. 「규율」 4단계의 `1. **원인 조사**` 줄 끝에 문장을 붙인다.
   - 새 글자: 오류로 걸러서 0건이면 거르지 않은 로그도 본다. 센 숫자에는 센 명령과 원래 로그의 자리를 붙인다. `fetch failed` 같은 겉 문장을 원인으로 적지 않는다. `cause`와 상태 코드로 어디서 막혔는지 가린다. 로그에 없으면 모른다고 적는다
2. 「우선 의심 순서」 절 끝의 함정 줄 뒤에 문장을 붙인다.
   - 지금 글자: 추가로 **레포 고유 함정**은 `non-obvious-patterns.md`에서 읽는다 — 증상이 맞으면 **그 위치를 근거로 인용**한다. 목록에 없으면 새 항목 후보다.
   - 새 글자(위 줄 뒤에 붙인다): 함정 목록과 위 표는 의심할 곳이다. 지금 증상에서 확인한 뒤에만 원인으로 적는다.
3. 「출력 형식」 2번 「근본 원인」의 `- **언제부터**` 줄 앞에 줄 하나를 더한다. 들여쓰기는 그 줄과 같다.
   - 새 글자: - **못 본 근거**: 보지 못한 DB · 로그 · 설정을 적는다. 원인이 확정됐어도 적는다. 없으면 「없음: 본 것 <목록>」이다
4. 「출력 형식」 3번 「수정안」 줄 아래에 줄 하나를 더한다. 들여쓰기는 2번의 하위 줄과 같다.
   - 새 글자: - **고칠 곳**: 코드 · 설정 · 바깥 서비스 가운데 어디인지 적는다. 다시 시도하면 풀리는지는 따로 한 줄로 적는다
5. 「출력 형식」 제목과 항목 번호는 건드리지 않는다. frontmatter(`description` · `model` · `tools`)도 건드리지 않는다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `grep -c '못 본 근거' plugins/claude-harness/agents/root-cause-debugger.md` 가 1 이상
- `grep -c '고칠 곳' plugins/claude-harness/agents/root-cause-debugger.md` 가 1 이상
- `grep -c '거르지 않은 로그' plugins/claude-harness/agents/root-cause-debugger.md` 가 1 이상
- `grep -c '겉 문장' plugins/claude-harness/agents/root-cause-debugger.md` 가 1 이상
- `grep -c '의심할 곳이다' plugins/claude-harness/agents/root-cause-debugger.md` 가 1
- `git diff --numstat <넘긴 sha>..HEAD` 에 이 파일 하나만 나오고 지운 줄(둘째 열)이 2 이하다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. 타입 검사 · 린트 · 빌드는 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/plans/ops-log-2026-12-24/ARCHITECTURE.md`의 경계 규칙.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/ops-log-report-log-lint/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 공개 레포다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 사례가 누구 것인지를 쓰지 않는다(R-8).
- 이 레포에는 새 테스트를 쓰지 않는다(레포 `CLAUDE.md` 「검증」).
