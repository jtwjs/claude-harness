# Step 8: live-recheck

## 읽어야 할 파일

- CLAUDE.md, docs/par-2026-12-06/{PRD,ARCHITECTURE,ADR}.md
- `plugins/claude-harness/skills/conductor/scripts/tracks_status.py`

## 의도

- 채우는 수용 조건: AC-3 실제 환경 재확인 — step 6이 찾은 실패(트랙 표 없는 레포의 같은 트랙 겹침)를 step 7 뒤 같은 방법으로 다시 돌린다 — 테스트 픽스처가 아닌 이 레포의 진짜 worktree로 지휘 현황을 한 번 돌린다

## 작업

검증 세션이 돈다(구현 세션에 넘기지 않는다). 실행한 명령과 출력을 `summary`에 남긴다.

1. 트랙 worktree에서 진짜 phase worktree 하나를 만든다: `git worktree add ../<이 worktree 폴더 이름>-live -b feature/par-live HEAD` (트랙 브랜치 `feature/par` + `-live`, 새 phase 브랜치 꼴)
2. 두 worktree에 같은 이름의 안 올린 파일을 하나씩 만든다(예: `live-probe.txt`)
3. 주 레포 폴더에서 `python3 <이 worktree>/plugins/claude-harness/skills/conductor/scripts/tracks_status.py --no-gh`를 돌려, `live-probe.txt`가 겹침에 나오지 않는지 본다(같은 트랙 `par`)
4. 만든 파일 · worktree · 브랜치를 지운다(`git worktree remove` · `git branch -D feature/par-live`)
5. grep 두 개의 출력을 남긴다: `grep -rn "같은 worktree" plugins/claude-harness/skills/conductor plugins/claude-harness/skills/sdd/SKILL.md` · `grep -rn "용어집 파일은 두지 않는다\|용어집 파일을 두지 않는다" plugins/claude-harness`

## Acceptance Criteria

- 3의 출력에 `live-probe.txt` 겹침 줄이 없다
- 5의 첫 grep에 병렬 갈래와 어긋나는 줄이 없고, 둘째 grep은 0건이다

## 검증 절차

1. 검증 세션이 위 작업을 돌린다.
2. 결과는 `phases/par/index.json`에 `summary`(명령 · 출력 요지)로 적는다.

## 금지사항

- 다른 트랙의 worktree · 브랜치를 건드리지 않는다. 1에서 만든 것만 지운다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다.
