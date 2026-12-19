# Step 1: retro-and-records

## 읽어야 할 파일

- `CLAUDE.md`, `.claude/rules/non-obvious-patterns.md`
- `docs/plans/flw-2026-12-19/ADR.md`의 D1 · D2 · D3, `ARCHITECTURE.md`의 불변 규칙
- `docs/plans/flw-2026-12-19/DESIGN-DOC.md`의 「회고는 PR 전에 하고, 본문에 쓴다」와 「회고에서 채점과 보정을 빼면 같이 고칠 글」

## 의도

- 채우는 수용 조건: AC-1, AC-2, AC-3. 늘 비거나 아무도 읽지 않는 기록을 흐름에서 뺀다.
- tdd가 false인 이유: ADR-072(이 레포에는 테스트를 두지 않는다).

## 작업

경로는 `plugins/claude-harness/` 아래다.

1. `skills/sdd/references/reflect.md`
   - 제목의 「가설 원장 →」, 「0. 회고 앞 두 단계」 절 전체, 나눔 모드 설명의 「적중 판정」과 「게이트 보정」을 뺀다.
   - 「1. 회고 1장 새 파일」을 고친다. 초안은 `phases/<묶음>/retro.md`에 쓰고 커밋한다. 칸 이름(숫자 · 막힌 지점 · 원인 축 · 남긴 자산 · 다음 후보)은 그대로 둔다. PR을 만들 때 본문 「회고」 절로 옮기고, PR 뒤의 일은 그 절에 고쳐 쓴다.
   - 묶음이 여럿이면 초안은 첫 묶음 폴더에 하나만 쓴다. 묶음이 없는 작은 작업은 초안 파일 없이 본문에 바로 쓴다.
   - 예외: 원격이나 PR이 없으면 설계 세트의 `RETRO.md`에 쓴다. 이 예외는 이 파일에만 적는다.
   - 한 파일에 쌓지 않는 이유를 적은 옛 설명은 새 자리에서 필요 없는 부분을 뺀다.
   - 출구 조건 ①의 「회고 1장」을 초안이 있는 자리로 맞춘다.
2. `skills/sdd/references/ship.md`
   - 「`phases/` 복사 · 지우는 커밋」에서 복사(1번)를 뺀다. 지우기 전에 회고 초안과 `reviews`를 본문 글로 옮긴다는 순서를 넣는다. 지우는 커밋 · `git revert` · PR마다 묶음을 따로 두는 줄은 남긴다.
   - 「REFLECT 산출물」 줄의 「회고 요약」을 회고 절 전체로 고친다.
   - 「설계 세트를 남기고 지우기」의 설명과 1번에서 회고 파일을 뺀다.
3. `skills/sdd/scripts/phases_archive.py`를 지운다.
4. 같은 사실을 말하는 글을 맞춘다: `skills/sdd/SKILL.md`(한 줄 흐름 · ④ · ⑤ 칸), `skills/harness-gaps/SKILL.md`의 회고 순서, `skills/sdd/references/design.md`의 설계 세트 목록, `templates/CLAUDE.md.tmpl`의 설계 세트 줄, `templates/.claude/references/track-brief.md`의 소유 경로 줄.
5. PR이 여러 개인 작업의 설계 세트(`ship.md` 「설계 세트를 남기고 지우기」). 지금 글의 「4~6은 마지막 PR에서 한다」를 바꾼다. 기준 브랜치에는 세트를 두지 않는다.
   - PR마다 세트를 커밋하고, 원격 PR에서 확인한 뒤 지우고 머지한다. 다음 PR은 새 브랜치에서 앞 PR의 세트를 되살려 시작한다.
   - 되살리는 법을 글에 적는다. 머지 뒤 브랜치가 지워져도 되게 PR 번호로 받는다: `git fetch -q origin refs/pull/<앞 PR 번호>/head` 다음 `git checkout <세트 sha> -- docs/plans/<기능-날짜>/`.
   - PR 번호와 세트 sha는 PR 본문 「결정 기록」의 설계 세트 줄에 남긴다. 앞 PR에서 되살린 PR이면 어느 PR의 어느 커밋에서 가져왔는지도 같은 줄에 적는다.
   - PR이 하나인 작업의 순서는 지금과 같다. 달라지는 것이 없게 쓴다.
6. 레포 루트 `scripts/local-verify.sh`: `phases/`가 남았을 때의 안내에서 「복사하고」를 뺀다. 동작은 바꾸지 않는다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `grep -rnE 'pending-hits|pending-gates|gate-fix|적중 판정|게이트 보정|가설 원장' plugins/claude-harness/skills plugins/claude-harness/templates` 결과 0줄
- `grep -rn 'RETRO.md' plugins/claude-harness` 결과는 `reflect.md`의 예외와, 그 예외를 가리키는 `ship.md`의 줄뿐이다
- `grep -rnE 'phases_archive|harness-data/phases|복사 · 지우' plugins/claude-harness` 결과 0줄

## 검증 절차

1. 검증 세션이 위 명령을 돌리고 바뀐 글을 처음부터 끝까지 읽는다.
2. 결과는 검증 세션이 `phases/flw-retro-pr/index.json`에 적는다.

## 금지사항

- `hooks/lib/ledger.py`와 훅은 고치지 않는다. 5단계 몫이다.
- 규칙 파일(`.claude/rules/`, `templates/.claude/rules/`)을 고치지 않는다.
- 「쓴 원칙」 줄을 고치지 않는다.
- 소유 경로 밖을 고치지 않는다. 예외는 `scripts/local-verify.sh`의 안내 글뿐이다(지휘 허락, 2026-12-19). `README.md`는 step 3에서 고친다.
- hook 우회, 요청 범위 밖 수정 금지. `~/.claude` 아래를 읽지 않는다.
