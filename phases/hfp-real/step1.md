# Step 1: real-env

## 읽어야 할 파일

- docs/hfp-2026-12-18/DESIGN-DOC.md 「맥락」 재현 표 · 「테스트 계획」
- 두 phase가 합쳐진 트랙 브랜치의 `plugins/claude-harness/hooks/identifier-check.sh` · `block-dangerous-bash.sh` · `scripts/catalog_card.py`

## 의도

- 채우는 수용 조건: AC-1 · AC-3 · AC-4 · AC-7 · AC-8 · AC-9를 실제 세션 입력 꼴로 다시 본다 — 테스트 밖의 실제 꼴에서 깨지는 것을 리뷰 전에 찾는다. 이 step은 `kind: "measure"`, `tdd: false`(바꿀 파일이 없다)

## 작업

- 검증 세션이 돈다. 구현 세션에 넘기지 않는다
- 트랙 worktree의 훅 파일(설치본과 같은 상대 경로)에 재현 입력 다섯의 실제 꼴(가린 샘플: 스크래치 레포 · 가짜 낱말 목록)을 훅 입력 JSON으로 흘려 종료 코드와 stderr 첫 줄을 본다
  - 재현 1 · 3: `git push -u origin HEAD 2>&1 | tail -3`, 커밋 heredoc 다음 줄 push
  - 재현 2: `B=<스크래치 경로> && … gh pr create … --body-file $B`
  - 재현 4: `cat > <스크래치>/n.md <<'EOF'` 본문 `` `cat .env` ``
  - 진짜 위험: `cat .env` · 낱말 든 커밋 push + `2>&1`
- 재현 5: 가짜 지휘 설정(`CLAUDE_CONDUCTOR_CONFIG`, `skipRepos: ["<owner>/claude-dotfiles"]`)으로 claude-dotfiles `repo` 카드에 `catalog_card.py to <카드>`
- 실행한 명령과 결과를 `summary`에 남긴다. 깨지는 꼴을 찾으면 수정 step을 만든다

## Acceptance Criteria

- 재현 1 · 2 · 4 종료 0, 재현 3 종료 2 · 「나눠 부른다」, 재현 5 종료 1 · 「모으지 않는 레포」, 진짜 위험 둘 종료 2

## 검증 절차

1. 검증 세션이 실행하고 `phases/hfp-real/index.json`에 적는다.

## 금지사항

- 실제 push · PR 만들기를 하지 않는다(훅에 명령 글자만 넣는다)
- 실제 `~/.claude/conductor.json`을 고치지 않는다
