# Step 2: skill-merge-lines

## 읽어야 할 파일

- docs/mrg-2026-12-06/DESIGN-DOC.md 「10. 상세 설계」 스킬 글 두 줄
- plugins/claude-harness/skills/pr-write/SKILL.md 4.6단계 마지막 불렛(`block-dangerous-bash`로 시작)
- plugins/claude-harness/templates/.claude/references/track-brief.md 머지 칸(「다섯 조건(…)을 모두 채우면 직접 머지하고」 줄과 다음 줄)

## 의도

- 채우는 수용 조건: AC-10 — 트랙이 머지 명령 꼴과 거절 문구에 따라 다시 부르는 법을 글에서 읽는다

## 작업

1. `pr-write` 4.6단계 머지 불렛: 지휘 자리 밖(트랙 쪽)에서는 확인 창 대신 거절한다는 것을 더한다. 꼴만 틀리면 거절 문구가 다시 부를 명령 전체를 주고 그대로 다시 부른다. 조건을 못 채우거나 PR을 못 읽으면 머지하지 않고 지휘에 보고한다. 바른 꼴은 squash 방식이다(하네스 레포 ADR-042(지휘 자리 밖 머지 가드는 확인 창 대신 거절한다))
2. `track-brief` 머지 칸 첫 줄: 명령 꼴을 더한다 — PR 번호 · `-R <owner>/<repo>` · `--squash` · `--match-head-commit <PR 머리 커밋 40자>`를 혼자 한 번의 Bash 호출로 부른다. 가드가 거절 문구로 명령을 주면 그 명령을 그대로 다시 부른다
3. 두 줄 말고 다른 줄은 고치지 않는다. 플러그인 글이라 하네스 레포 파일을 가리킬 때는 「하네스 레포」를 붙인다

## Acceptance Criteria

- `verify."$step".test` 통과(문서 묶음) — 검증 세션이 판정한다
- tdd: false 이유: 스킬 글 두 줄만 바뀐다. 「필요한 테스트」 (가)~(바)에 드는 동작이 없다

## 검증 절차

1. 검증 세션이 판정 스크립트 둘을 돌리고 두 줄을 읽어 AC-10을 대조한다
2. 결과는 검증 세션이 `phases/mrg/index.json` step 2에 적는다

## 금지사항

- 테스트 파일 수정 금지. 두 파일의 지정한 줄 밖 수정 금지
- 이 파일들은 Write/Edit로 고친다. 셸 heredoc · echo로 머지 명령 글자를 쓰지 않는다(가드가 글자로 맞춘다)
- 커밋 메시지에 머지 명령 글자를 쓰지 않는다
- `~/.claude` 아래를 읽지 않는다
