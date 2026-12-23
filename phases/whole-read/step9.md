# Step 9: doctor-read-whole

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/skills/harness-doctor/SKILL.md 의 「설계 명확성」 행(표의 한 줄)

## 의도

- 수정 step이다(step 5에서 나옴). step 5는 점검 스킬의 「머리와 첫 절을 읽는다」 줄이 이미 없다고 적었는데 남아 있다(검증 세션이 잘린 grep 출력으로 판단한 실수다). 이 줄대로 읽기 도구에 limit을 주면 새 훅이 참조 글에서 막는다. 설계서 「10. 상세 설계」의 셋째는 이 줄을 통째로 읽게 고치라고 적는다
- `tdd: false` — 이 레포는 테스트를 두지 않는다(하네스 레포 ADR-072)

## 작업

- `plugins/claude-harness/skills/harness-doctor/SKILL.md`의 「설계 명확성」 행에서 「rules · references는 머리와 첫 절을 읽는다」를 「references는 통째로 읽고, rules는 머리와 첫 절을 읽는다」로 바꾼다. 그 행의 다른 글자와 다른 행은 건드리지 않는다
- 규칙 파일(rules)은 훅의 기본 자리가 아니라 그대로 둔다

## Acceptance Criteria

- `git diff --numstat` 이 그 파일에 `1 1`이다
- `grep -c 'references는 통째로 읽고' plugins/claude-harness/skills/harness-doctor/SKILL.md` 가 1이다
- `bash scripts/syntax-check.sh` 종료 0

## 검증 절차

1. 검증 세션이 위 명령을 다시 돌린다.
2. 결과는 검증 세션이 `phases/whole-read/index.json`의 해당 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 금지.
- 훅 판정 파일(`hooks/lib/whole_read.py` · `hooks/whole-read.sh` · `hooks.json`)은 건드리지 않는다. 지휘가 재는 중이다.
