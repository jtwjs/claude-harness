# Step 5: merge-condition-docs

`tdd: false`(사유: 글만 고친다. 이 레포는 테스트를 두지 않는다, ADR-072).

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/hkf-guard-fixes-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-10
- docs/plans/hkf-guard-fixes-2026-12-23/ARCHITECTURE.md: 「코드 지도」의 글 넷
- .claude/rules/non-obvious-patterns.md: 「머지 조건을 바꾸면 조건을 따로 적은 글도 같은 PR에서 고친다」 줄
- 고칠 글의 그 문단만: 아래 「작업」의 닻 글자를 grep으로 찾아 연다

## 의도

- 채우는 수용 조건: AC-10. 머지 조건을 따로 적은 글이 리뷰 기록 조건을 같이 적는다

## 작업

판정 대상의 뜻: 「리뷰 기록 조건을 적었다」는 그 문단에 아래 「넣을 구절」이 글자 그대로 있는 것이다. 지켰나 · 어겼나는 그 글자가 문단에 있는지로 가른다.

넣을 구절(세 곳 모두 같은 글자):

```
 · 그 리뷰 체크마다 이 컴퓨터의 리뷰 기록이 있음(리뷰 장부에 PR 머리 커밋을 리뷰하고 체크를 올린 줄이 있고 남은 지적이 없다. 다른 컴퓨터에서 리뷰한 PR은 기록이 없어 저절로 머지되지 않는다, 하네스 레포 ADR-112)
```

넣을 자리: 세 곳 모두 조건 목록의 마지막 항목인 `PR 머리 커밋에서 변경 종류에 맞는 리뷰 체크 성공(…기록만 바뀌었으면 없음)`의 닫는 괄호 바로 뒤다. 그 뒤에 오는 글(「. 리뷰 체크는 …」 · 「을 모두 채울 때만 …」 · 「을 기계로 본다」)은 그대로 둔다.

| 파일 | 문단을 찾는 닻 글자 |
|---|---|
| `plugins/claude-harness/skills/conductor/SKILL.md` | 머지 가드(`hooks/lib/pr_merge_ok.py`)는 이 조건을 기계로 본다 |
| `plugins/claude-harness/skills/conductor/references/decisions.md` | - **트랙이 머지** |
| `plugins/claude-harness/docs/track-common.md` | - 위 조건을 하나라도 못 채운 PR은 트랙이 머지하지 않는다 |

네 번째 글 `plugins/claude-harness/skills/sdd/references/review.md`는 한 줄의 두 문장만 바꾼다.

- 지금 글자: `손으로 올리지 않는다. 가드가 막는다.`
- 새 글자: `손으로 올리지 않는다. 손으로 올린 체크는 머지 가드가 리뷰 기록으로 거른다(하네스 레포 ADR-112(머지 가드가 리뷰 장부도 본다)).`

그 줄의 다른 글자는 바꾸지 않는다.

- 위 넷 밖의 글은 고치지 않는다. 다른 줄을 다듬지 않는다
- 위험 명령 훅의 주석은 step 3에서 고쳤다. 판정기의 docstring은 step 2에서 고쳤다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `grep -c '그 리뷰 체크마다 이 컴퓨터의 리뷰 기록이 있음' plugins/claude-harness/skills/conductor/SKILL.md plugins/claude-harness/skills/conductor/references/decisions.md plugins/claude-harness/docs/track-common.md`가 파일마다 1이다
- `grep -c '가드가 막는다' plugins/claude-harness/skills/sdd/references/review.md`가 0이다
- `git diff --numstat <넘김 sha>`가 네 파일뿐이고, 파일마다 더한 줄 1 · 지운 줄 1이다
- `python3 scripts/hook-scenes.py`의 머지 조건 사본 검사가 어긋남을 내지 않는다. 검증 세션이 돌린다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다.
2. `grep -rnE '규칙 파일 변경 0|규칙 diff 없음|CI 통과' plugins/`로 조건을 적은 줄을 다시 찾아, 줄마다 새 조건이 있는지 본다.
3. 결과는 검증 세션이 `phases/hkf-guard-fixes/index.json`의 이 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 규칙 파일(`CLAUDE.md` · `.claude/rules/**`)은 고치지 않는다.
