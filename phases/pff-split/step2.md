# Step 2: reread-list

## 읽어야 할 파일

- CLAUDE.md
- .claude/rules/non-obvious-patterns.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/hook-authoring.md
- docs/plans/plugin-five-fix-2026-12-27/PRD.md: 「무엇을」 · 「수용 조건」의 AC-15
- plugins/claude-harness/hooks/lib/stage_reread.py
- scripts/hook-scenes.py: `srr_block` · `acn_doc` · `srr(` 장면 · `acn(` 장면 · `s_reread` · `s_impl_reread`

## 의도

- 채우는 수용 조건: AC-15의 「압축 뒤 다시 읽을 목록에 새 파일이 있다」. 옮긴 글을 압축 뒤에 놓치지 않게 한다

## 작업

`plugins/claude-harness/hooks/lib/stage_reread.py`

- `STAGE_DOCS`의 두 줄을 바꾼다. 다른 단계는 그대로 둔다. 계획은 옮기기 전에도 `plan.md`만 요구했다
  - `"구현": ["implement.md", "split-mode.md"]`
  - `"리뷰": ["review.md", "rule-judgment.md", "doc-trial.md"]`
- 그 줄의 주석 「단계 이름 → 그 단계에 들어갈 때 읽는 글」을 「단계 이름 → 압축 뒤 그 단계에서 다시 읽을 글. 나눔 모드나 글을 바꾼 PR에서만 쓰는 글도 넣는다. 훅은 그 조건을 모른다」로 바꾼다
- 다른 코드는 바꾸지 않는다

`scripts/hook-scenes.py`. 새 장면은 더하지 않는다. 목록이 길어져 기대가 바뀐 장면만 맞춘다

- 기록 `s_reread`: `review.md` 뒤에 `rule-judgment.md` · `doc-trial.md`를 읽은 줄을 더한다
- 기록 `s_impl_reread`: `implement.md` 뒤에 `split-mode.md`를 읽은 줄을 더한다
- `acn_doc("review.md") + ACN_TAIL`이나 `acn_doc("implement.md") + ACN_TAIL`을 기대하는 `acn` 장면: 글 이름을 여럿 받아 ` · `로 잇게 해, 그 단계의 글이 차례대로 다 있는지 본다
- 읽은 뒤 지나가는 장면(`srr-pass-*-reread` · `srr-pass-heredoc-in-sub-reread` · `srr-pass-impl-reread`)과 막는 장면의 기대(종료 코드 · 기록)는 바꾸지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `python3 scripts/hook-scenes.py`의 어긋남 0. 이 명령은 검증 세션이 지휘에 알린 뒤 돌린다. 구현 세션은 돌리지 않는다
- 테스트를 쓰지 않는다. `tdd: false`(사유: ADR-072(플러그인에 테스트를 두지 않는다))

## 검증 절차

1. 검증 세션이 `srr` · `acn` 장면을 돌리고, 훅을 직접 불러 리뷰 단계에서 옛 글만 읽었을 때 막히고 셋을 다 읽었을 때 지나가는지 본다
2. 결과는 검증 세션이 `phases/pff-split/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- 쌓기만 하는 기록(`docs/plans/` · `docs/absorb-log.md` · ADR)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다
- 규칙 파일(`CLAUDE.md` · `.claude/rules/**` · `templates/.claude/rules/**` · `CLAUDE.md.tmpl`)은 고치지 않는다
