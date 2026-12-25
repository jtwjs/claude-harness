# Step 1: merge-conditions-doc

`P/`는 `plugins/claude-harness/`다.

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/doctor-2026-12-25/PRD.md: 「무엇을」 · 「수용 조건」의 AC-14 · AC-15
- docs/plans/doctor-2026-12-25/ARCHITECTURE.md: 「불변 규칙」의 R-2 · R-3 · R-11 · 「상세 설계」의 「머지 조건 글」
- docs/plans/doctor-2026-12-25/ADR.md: 머지 조건 글의 자리
- P/hooks/lib/pr_merge_ok.py의 머리 글(판정의 정본. 읽기만 한다)
- 고칠 자리 여섯: P/skills/conductor/SKILL.md 「사용자에게 올리는 현황」 · P/skills/conductor/references/decisions.md 「트랙이 머지」 · P/docs/track-common.md 「진행 방식」의 머지 두 줄 · P/skills/pr-write/SKILL.md 4.6단계 · P/hooks/block-dangerous-bash.sh 「PR 머지」 주석
- scripts/hook-scenes.py의 `MERGE_WORDS` · `MERGE_DOCS` · `check_merge` · `self_check`

## 의도

- 채우는 수용 조건: AC-14 · AC-15. 조건이 바뀔 때 글은 한 장만 고치게 한다
- `tdd: false`: 이 레포에는 새 테스트를 쓰지 않는다(ADR-072)

## 작업

### 1. 새 글 `P/docs/merge-conditions.md`

아래 글자를 그대로 쓴다.

```markdown
# 머지 조건

확인 없이 머지해도 되는 조건은 이 글에만 풀어 적는다. 다른 글은 이 글을 가리킨다. 판정의 정본은 `${CLAUDE_PLUGIN_ROOT}/hooks/lib/pr_merge_ok.py`다. 조건을 바꾸면 코드와 이 글을 같은 PR에서 고친다.

## 조건

머지 가드가 여섯을 본다. 모두 채워야 확인 창 없이 머지된다.

1. **규칙 파일 변경 0**: 규칙 파일은 `CLAUDE.md` · `.claude/rules/**` · 하네스 템플릿의 스택 규칙 · 장부 틀 · `CLAUDE.md.tmpl`이다. 이름을 바꾼 파일은 옛 경로도 본다
2. **Risk 30 이하**: PR 본문의 Risk Score다
3. **「사람이 볼 것」에 남은 항목 없음**: 남은 항목은 PR 본문의 그 절에서 체크칸이 `[x]`가 아니고 줄 끝에 「건너뜀」도 없는 항목이다(하네스 레포 ADR-077 D6)
4. **CI 체크 전부 통과**: 리뷰 체크는 빼고 센다. PR CI가 없는 레포는 `pr-write` 2.5단계가 올린 `local-test` 상태가 그 체크다
5. **리뷰 체크 성공**: PR 머리 커밋에서 변경 종류에 맞는 체크가 성공이어야 한다(하네스 레포 ADR-044)
   - 코드는 `code-review`, 글은 `doc-review`다. 기록만 바뀌었으면 없다
   - 검증 `code-review-verify`는 설정 `review.verify`대로다. 기본은 위험한 코드다
   - 체크는 새 세션 리뷰가 끝날 때 끝 훅이 올린다. 그 종류의 새 세션 리뷰를 돌렸고 남은 지적(🔴 · 🟡 · 확인 필요)이 없을 때만 성공이다
6. **리뷰 기록이 이 컴퓨터에 있음**: 필요한 리뷰 체크마다 본다. 리뷰 장부에 PR 머리 커밋을 리뷰하고 체크를 올린 줄이 있고, 남은 지적이 없어야 한다. 다른 컴퓨터에서 리뷰한 PR은 기록이 없어 저절로 머지되지 않는다(하네스 레포 ADR-112)

## 예외

- 리뷰 체크를 끈 레포: 기준 브랜치의 `.claude/harness.json`에 `review.requireReviewCheck: false`가 있으면 5와 6을 빼고 센다(하네스 레포 ADR-072). 새 세션 리뷰를 돌렸고 🟡 이상(확인 필요 포함)이 남았으면 아래 「체크리스트의 지적」과 똑같이 한다
- 체크리스트의 지적: 가드는 새 세션 리뷰의 지적만 본다. 리뷰 체크리스트의 결과 표에 🟡 이상(확인 필요 포함)이 남았으면, 위 조건을 다 채웠어도 트랙은 머지하지 않고 보고한다. 지휘는 채팅의 머지 질문 줄에 사용자 답을 먼저 받은 뒤 머지 명령을 부른다. 다른 조건이 다 채워졌으면 확인 창 없이 머지되기 때문이다

## PR 본문의 「자동 머지 조건」

PR 본문에는 PR을 쓸 때 알 수 있는 셋만 적는다: Risk 30 이하 · 리뷰 심각도 🟢 제안만 또는 없음 · 「사람이 볼 것」에 남은 항목 없음. 여기의 「충족」만으로는 위 여섯을 다 채운 것이 아니다.

## 못 채웠을 때

- 트랙은 머지하지 않고 머지 질문 재료를 지휘에 보고한다. 트랙 쪽에서는 가드가 거절한다
- 지휘 자리에서는 가드가 확인 창을 띄우고, 사용자가 한 번 정한다
- 조건은 다 채웠고 명령의 꼴만 틀리면, 트랙 쪽 가드가 다시 부를 명령 전체를 준다. 그 명령을 그대로 다시 부른다
```

### 2. 여섯 자리를 가리키는 줄로 바꾼다

자리마다 조건을 풀어 적은 글만 빼고, 그 자리에만 있는 할 일은 남긴다. 아래에 적지 않은 문장은 글자 그대로 둔다.

1. `P/skills/conductor/SKILL.md` 「사용자에게 올리는 현황」의 「자동 머지 조건을 채운 PR은」 문단
   - 「머지 가드(`hooks/lib/pr_merge_ok.py`)는 이 조건을 기계로 본다: …」부터 「… 새 세션 리뷰 실행도 가드가 본다.」까지 → 「조건과 예외는 `${CLAUDE_PLUGIN_ROOT}/docs/merge-conditions.md`에 있다. 조건은 머지 가드가 기계로 본다.」
   - 「예외: 가드는 새 세션 리뷰의 지적만 본다. …」부터 「… 확인 창 없이 머지되기 때문이다.」까지 → 「리뷰 체크리스트나 새 세션 리뷰에 지적이 남았으면 머지 명령을 부르기 전에 `${CLAUDE_PLUGIN_ROOT}/docs/merge-conditions.md` 「예외」를 따른다.」 아래에서 「예외 문장」이라고 하면 이 문장이다
   - 「규칙 파일(`CLAUDE.md` · … · `CLAUDE.md.tmpl`)이 바뀐 PR이면」 → 「규칙 파일(범위는 `${CLAUDE_PLUGIN_ROOT}/docs/merge-conditions.md` 「조건」 1번)이 바뀐 PR이면」
2. `P/skills/conductor/references/decisions.md` 「트랙이 머지」
   - 첫머리의 「Risk 0~30 · … 리뷰 기록이 있음을 모두 채우면」 → 「`${CLAUDE_PLUGIN_ROOT}/docs/merge-conditions.md`의 조건을 모두 채우고 그 글의 「체크리스트의 지적」에도 걸리지 않으면」
   - 「머지 가드는 규칙 파일 변경 0 · …」부터 「…(리뷰 지적은 새 세션 리뷰 것만).」까지를 뺀다
   - 「남은 항목은 PR 본문 「사람이 볼 것」 절에서 …(하네스 레포 ADR-077 D6).」 한 문장을 뺀다
   - 「예외: …」 → 예외 문장
   - 「하나라도 못 채우면」이 잇달아 두 번 나오게 되니 둘을 한 문장으로 잇는다: 「하나라도 못 채우면 트랙은 머지하지 않고 머지 질문 재료를 지휘에 보낸다. 그러면 지휘가 채팅에 머지 질문 줄을 쓰고 머지 명령을 불러, 확인 창에서 사용자가 한 번 정한다.」
   - 같은 파일 「트랙이 정함」의 규칙 파일 괄호는 머지 조건이 아니라 지휘를 거칠 일의 범위다. 그대로 둔다
3. `P/docs/track-common.md` 「진행 방식」: 「`conductor` §1 「트랙이 머지」의 조건(…)을 모두 채우면」 → 「`${CLAUDE_PLUGIN_ROOT}/docs/merge-conditions.md`의 조건을 모두 채우고 그 글의 「체크리스트의 지적」에도 걸리지 않으면」
4. 같은 파일의 바로 다음 줄: 「머지 가드는 규칙 파일 변경 0 · …」부터 「… 조건을 빼고 센다(하네스 레포 ADR-072).」까지 → 「조건과 예외는 위 글에만 있다(`${CLAUDE_PLUGIN_ROOT}/docs/merge-conditions.md`).」 「예외: …」 → 예외 문장
5. `P/skills/pr-write/SKILL.md` 4.6단계
   - 「누가 머지하나」 줄의 첫 문장 → 「지휘 아래 트랙 세션은 `${CLAUDE_PLUGIN_ROOT}/docs/merge-conditions.md`의 조건을 모두 채우고 그 글의 「체크리스트의 지적」에도 걸리지 않을 때만 직접 머지한다(하네스 레포 ADR-026 D2).」 뒤 문장들은 둔다
   - 「`gh pr merge`는 `block-dangerous-bash`가 …」부터 「… 사람 확인(ask)으로 돌린다(하네스 레포 ADR-026 D5).」까지 → 「`gh pr merge`는 `block-dangerous-bash`가 그 PR을 읽어 `${CLAUDE_PLUGIN_ROOT}/docs/merge-conditions.md`의 조건을 다 채웠을 때만 확인 없이 통과시키고, 아니면 사람 확인(ask)으로 돌린다(하네스 레포 ADR-026 D5).」 `--auto` 문장부터는 둔다
   - 「자동 머지 조건 충족」 줄과 심각도 줄은 PR 본문을 채우는 법이라 둔다
6. `P/hooks/block-dangerous-bash.sh`의 「PR 머지」 주석: 첫 두 줄을 아래 둘로 바꾼다. 코드 줄과 알림 글은 한 글자도 바꾸지 않는다(R-2 · R-3)

   ```bash
   # PR 머지 — 훅이 그 PR 을 한 번 읽어 머지 조건을 모두 채우면 확인 없이 통과(ADR-026 D5 · ADR-044 · ADR-072 · ADR-077 D6 · ADR-112).
   # 조건과 예외는 docs/merge-conditions.md 에 있다.
   ```

### 3. `scripts/hook-scenes.py`의 글 대조

- `MERGE_DOC = "plugins/claude-harness/docs/merge-conditions.md"`를 새로 둔다. 이 글의 「## 조건」 절에서 번호 줄(`<n>. **…**`)마다 `MERGE_WORDS`의 같은 번호 낱말이 굵은 글자 안에 있는지 본다. 번호나 낱말이 없으면 `✗ 머지 조건: <파일>에 조건 <n>(<낱말>)이 없다`를 낸다. 절을 못 찾으면 그것도 어긋남이다
- `MERGE_WORDS`는 새 글의 굵은 글자에 맞춘다: 5는 「리뷰 체크 성공」이다. 나머지는 그대로다
- 코드의 조건 번호와 대응표를 견주는 첫 검사는 남긴다. 알림 글의 「글 다섯」은 「머지 조건 글」로 바꾼다
- `MERGE_DOCS`는 가리키는 자리의 파일 다섯과 닻 일곱이다. `track-common.md`와 `pr-write`(「누가 머지하나」 · 「`gh pr merge`는」)는 두 줄이라 닻도 둘씩이다. `conductor/SKILL.md`의 닻은 「자동 머지 조건을 채운 PR은 트랙이 머지하고」로 바꾼다. 닻이 있는 자리에 `docs/merge-conditions.md`가 있는지만 본다. 없으면 `✗ 머지 조건: <파일>의 <닻> 자리가 docs/merge-conditions.md를 안 가리킨다`를 낸다. 닻을 못 찾으면 지금처럼 어긋남이다
- 닻이 목록 줄(`- `로 시작)이면 그 줄 하나만 본다. 옆 목록 줄의 경로로 통과하지 않게 하려는 것이다. 닻이 주석이나 문단이면 지금의 `paragraph`대로 본다
- `self_check`의 변이 3은 새 글의 조건 6 줄에서 낱말을 뺀 사본으로 바꾼다. 머리 글의 「틀린 사본 셋」은 「넷」으로 고친다. 변이 4를 더한다: `track-common.md`의 두 자리 가운데 하나에서만 경로를 뺀 사본을 잡는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0 (`verify.test`)
- `python3 scripts/hook-scenes.py` 어긋남 0, 자기 검사의 변이 넷이 모두 「잡음」
- `git diff -U0 origin/main -- plugins/claude-harness/hooks/block-dangerous-bash.sh`에서 더하고 뺀 줄이 모두 `#` 주석이다
- `git diff --quiet origin/main -- plugins/claude-harness/hooks/lib/pr_merge_ok.py` 종료 0
- 옛 여섯 자리에 있던 조건 · 예외가 새 글에 빠짐없이 있다

## 검증 절차

1. 검증 세션이 위 명령을 돌린다. 옛 글 여섯(`git show origin/main:<파일>`)과 새 글을 조건마다 견준 표를 만든다. 이 표는 PR 본문에 싣는다
2. 결과는 검증 세션이 `phases/doctor-rules/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 새 테스트 파일 금지
- 머지 가드의 조건과 통과 범위를 바꾸지 않는다. 가드를 비켜 가는 꼴을 글과 커밋에 쓰지 않는다
- 규칙 파일(`CLAUDE.md` · `.claude/rules/**` · 틀의 규칙)은 이 step에서 고치지 않는다. 머지 조건 글을 말하는 규칙 줄은 사용자 허락을 받은 뒤 다른 step에서 고친다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다
