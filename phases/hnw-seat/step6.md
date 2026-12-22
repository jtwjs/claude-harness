# Step 6: fix-review-round2

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/bin/harness-judged: 지휘 자리를 얻는 `python3 -c` 줄
- plugins/claude-harness/agents/test-reader.md: 「절차」 5번 줄
- plugins/claude-harness/skills/sdd/references/review.md: 「올리기 전 글 시험」 절(읽기만 한다)

## 의도

- 채우는 수용 조건: AC-16 · AC-19 — 새 맥락 코드 리뷰 2회차의 🟡 [458dd93-1]과 글 리뷰 2회차의 🟡 [458dd93-1]을 고친다
- `tdd: false` — 이 레포에는 테스트가 없다(하네스 레포 ADR-072).

## 작업

- `plugins/claude-harness/bin/harness-judged` — 코드 [458dd93-1]
  - 지금: `python3 -c`는 지금 폴더를 모듈 찾는 길에 넣는다. 지금 폴더에 `json.py` 같은 파일이 있으면 그 파일이 실행되고 레포 칸도 틀린다
  - 고칠 것: 그 호출을 `python3 -I -c`로 바꾼다. 다른 글자는 그대로다
- `plugins/claude-harness/agents/test-reader.md` — 글 [458dd93-1](소유 경로 밖, 지휘 승인 2026-12-22)
  - 지금 줄: `5. \`TARGET\` 밖의 파일(대화 · 다른 폴더)과 \`TARGET\` 안의 설계 세트(\`docs/plans/\` · \`phases/\`)는 열지 않는다. 경로 없이 찾기(Glob · Grep)를 할 때도 늘 \`TARGET\`을 경로로 준다.`
  - 새 글자: `5. \`TARGET\` 밖의 파일(대화 · 다른 폴더)은 열지 않는다. \`TARGET\` 안의 설계 세트(\`docs/plans/\` · \`phases/\`)는 \`PROCEDURE\`가 그 단계에서 읽으라고 한 파일만 연다. 경로 없이 찾기(Glob · Grep)를 할 때도 늘 \`TARGET\`을 경로로 준다.`
  - 이 줄 밖의 글자는 고치지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 장면 코드 [458dd93-1]: `json.py`(표식 파일을 쓰고 종료 1)를 둔 임시 git 폴더에서, 지휘 자리를 `seat`로 두고 `harness-judged fft`를 부르면 표식 파일이 안 생기고 임시 원장 줄이 `"repo": "seat"`이다
- 장면: phase 3 step 5의 장면 9개가 그대로 통과한다
- `grep -c 'PROCEDURE.가 그 단계에서 읽으라고 한 파일만' plugins/claude-harness/agents/test-reader.md` 가 1이다
- `git diff --numstat` 이 harness-judged 1 1 · test-reader.md 1 1이다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 금지. 이 step의 「작업」에 없는 파일은 고치지 않는다.
- `~/.claude` 아래를 읽지 않는다.
- 공개 레포다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 개인 기록의 글을 코드 · 주석 · 커밋에 쓰지 않는다.
