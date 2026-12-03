# Step 2: hypothesis-template

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/absorb-2026-12-03/{DESIGN-DOC,PRD}.md` (설계서 「10. 상세 설계」 step 2 행 · PRD 「결정」 절 `hypothesis-format`이 정본이다)
- `plugins/claude-harness/skills/sdd/references/design.md` 98~125줄 (고칠 「설계서 틀」 블록)
- `plugins/claude-harness/skills/sdd/scripts/design_doc_check.py` 1~20줄 (틀 블록을 읽는 법. 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-7
- 이유: 설계서 「가설」 칸을 가설형 작성 원칙(X 하면 Y가 Z될 것이다)에 맞춰 한 문장짜리 세 줄로 고정한다. 다음 설계서부터 같은 모양으로 쓰게 틀의 설명을 바꾼다.
- `tdd: false` 이유: 칸 순서 검사가 읽는 제목(`## 가설`)은 그대로이고 「←」 뒤 설명 글자만 바뀐다. 새 테스트가 잡을 동작이 없다. 기존 `hooks/tests/design-doc-check.sh`가 틀이 깨지지 않았는지 본다.

## 작업

`plugins/claude-harness/skills/sdd/references/design.md`의 「설계서 틀」 블록 안 `## 가설` 줄(106줄) 하나만 고친다. step 1과 다른 커밋으로 한다.

- 지금 줄: `## 가설                     ← 이걸 하면 무엇이 어떻게 바뀌나 한 줄 · 확인 방법(지표, 없으면 미측정: 방법 / 기한) · 틀렸다고 볼 신호`
- 바꿀 뜻: 「←」 뒤 설명을 「한 문장짜리 세 줄: 「가설:」 X 하면 Y가 Z만큼(얼마인지 모르면 만큼은 비운다) · 「재는 법:」 못 재면 미측정: 방법 / 기한 · 「틀린 신호:」. 파일 경로 · 결정 번호는 넣지 않는다」로 바꾼다.
- `## 가설` 글자와 「←」 앞 정렬 공백은 그대로 둔다(칸 순서 검사가 읽는 계약).
- 점수 칸(영향 · 확신 · 쉬움 같은)을 금지하는 문장은 넣지 않는다. 세 줄 고정 모양이 이미 막는다(write-for-agents 2, 지휘 동의).
- 같은 파일의 다른 줄(65줄 「초안」, 102줄 칸 규칙, PRD · Readiness 절)은 고치지 않는다.

## Acceptance Criteria

- `bash hooks/test.sh --since bb80a69` 통과(`design-doc-check` 포함). 이 레포에는 typecheck · build가 없다
- `python3 plugins/claude-harness/skills/sdd/scripts/design_doc_check.py docs/absorb-2026-12-03/DESIGN-DOC.md` → `칸 순서 통과: 19칸`
- `grep -n '^## 가설' plugins/claude-harness/skills/sdd/references/design.md` → 한 줄이고, 그 줄에 「가설:」 · 「재는 법:」 · 「틀린 신호:」 · 「파일 경로 · 결정 번호는 넣지 않는다」가 있다
- `git diff <넘겨받은 sha> -- plugins/claude-harness/skills/sdd/references/design.md`가 한 줄 바뀜뿐이다

## 검증 절차

1. 위 AC 명령을 실제 실행한다.
2. 이 커밋에 `skills/absorb/` · `README.md`가 섞이지 않았는지 본다.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/absorb/index.json`에 적는다. 구현 세션은 적지 않는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지. `design_doc_check.py`도 고치지 않는다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다.
- 레포에 사람 이름 · 실제 홈 경로 · 지휘 자리나 세컨드브레인 내용을 쓰지 않는다.
- 멈춤 조건: 문서에 없는 설계 결정이 필요하면 추측하지 말고 멈추고 이유를 검증 세션에 보낸다.
