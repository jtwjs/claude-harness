# Step 7: clarify-writing-handoff

`tdd: false` 사유: ADR-072. 글 두 줄만 고친다. 올리기 전 글 시험(`test-reader`)에서 step 3이 바꾼 문장에 나온 빈칸을 채운다.

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/skills/why/SKILL.md
- plugins/claude-harness/skills/sdd/references/interview.md

## 의도

- 글 쓰는 스킬이 없는 컴퓨터에서도, 어디에 무엇을 낼지 추측하지 않게 한다.

## 작업

1. `why/SKILL.md` 「보낼 답·문서」 행의 둘째 칸을 아래 글로 바꾼다.
   `이 세션의 스킬 목록에 글 쓰는 스킬이 있으면 넘긴다. 없으면 ${CLAUDE_PLUGIN_ROOT}/docs/principles/write-for-readers.md를 읽고 초안을 화면에 낸다. 길이와 높임은 받는 사람에 맞추고, 받는 사람을 모르면 묻는다` (경로는 지금처럼 백틱으로 감싼다)
2. `interview.md`의 「사람도 모르고 다른 사람만 아는 빈칸이면」 줄에서 「보내는 글은 글 쓰는 스킬이 있으면 넘기고, 없으면 …를 읽고 쓴다.」 문장을 아래 글로 바꾼다. 뒤의 「사람 승인 뒤에 보낸다.」는 그대로 둔다.
   `보내는 글은 이 세션의 스킬 목록에 글 쓰는 스킬이 있으면 넘긴다. 없으면 ${CLAUDE_PLUGIN_ROOT}/docs/principles/write-for-readers.md를 읽고 초안을 화면에 낸다. 길이와 높임은 받는 사람에 맞추고, 받는 사람을 모르면 묻는다.` (경로는 백틱으로 감싼다)
3. 다른 줄은 고치지 않는다. 글 시험에서 나온 나머지 빈칸은 전부터 있던 것이라 PR 본문에 다음 후보로 적는다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `git diff --numstat <기준 sha>..HEAD`가 두 파일, 파일마다 더한 줄 1 · 지운 줄 1

## 검증 절차

1. 구현 세션은 `bash scripts/syntax-check.sh`만 돌린다. `dotfiles/tests/`와 판정 스크립트는 검증 세션이 돌린다.
2. 결과는 검증 세션이 `index.json`에 적고, 글 시험을 한 번 다시 부른다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일(`dotfiles/tests/**`) 수정 금지.
- 새 테스트를 쓰지 않는다(ADR-072). 버전 파일 셋은 고치지 않는다.
- 공개 레포다. 사람 이름 · 홈 절대 경로 · 지휘 자리의 내용을 쓰지 않는다.
