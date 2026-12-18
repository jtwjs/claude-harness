# Step 2: merge-guard-repo-key

## 읽어야 할 파일

- CLAUDE.md, docs/tsw-2026-12-19/{PRD,ARCHITECTURE,ADR}.md (ADR-072 결정 4 · 5), DESIGN-DOC.md 「10. 상세 설계」
- `plugins/claude-harness/hooks/lib/pr_merge_ok.py` — 고칠 파일. 조건 설명 1-24줄, `gh()` 117-122줄, `main()` 125-185줄(PR 읽기 137-140 · 리뷰 체크 165-172)
- `plugins/claude-harness/skills/harness-doctor/SKILL.md` §8 — 지운 테스트 파일을 부르는 곳
- 머지 조건을 따로 적은 글: `plugins/claude-harness/skills/conductor/SKILL.md:47` · `plugins/claude-harness/skills/conductor/references/decisions.md:15` · `plugins/claude-harness/templates/.claude/references/track-brief.md:42-43` · `plugins/claude-harness/hooks/block-dangerous-bash.sh:143`
- `plugins/claude-harness/templates/.claude/harness.json` `review` 칸
- `docs/changes/0.86.0.md` — 변경 기록 꼴

## 의도

- 채우는 수용 조건: AC-8 · AC-9 · AC-10 — 이 레포만 레포 설정으로 리뷰 체크 조건을 빼고, 다른 레포 · 못 읽음은 지금처럼 본다(ADR-072 결정 5)

## 작업

- `pr_merge_ok.py`
  - `gh pr view`의 `--json`에 `baseRefName`을 더한다
  - 새 함수 `review_check_off(repo, base) -> bool`: `gh(["api", f"repos/{repo or '{owner}/{repo}'}/contents/.claude/harness.json?ref={base}", "--jq", ".content"])`의 출력을 base64로 풀어 JSON으로 읽고, `review.requireReviewCheck is False`일 때만 `True`. `subprocess.TimeoutExpired` · `ValueError` · `OSError` · 디코드 · JSON 오류 · `base` 빔 · 키 없음 · dict가 아님은 전부 `False`(리뷰 체크를 본다). 작업 폴더의 파일은 읽지 않는다
  - 리뷰 체크 두 줄(「리뷰 체크 없음」 · 「리뷰 체크 🟡 남음」)은 `review_check_off(...)`가 `False`일 때만 본다. `reviews`를 CI 체크에서 빼는 줄은 그대로 둔다
  - 모듈 설명 조건 4에 「기준 브랜치의 `.claude/harness.json` `review.requireReviewCheck`가 `false`인 레포는 이 조건을 보지 않는다(ADR-072). 못 읽으면 본다」 한 줄. 「조건은 사용자가 고른 이 넷뿐이다」 줄은 그대로 두고 ADR-072를 근거에 더한다
- 머지 조건 글 넷에 같은 뜻 한 구절씩: 「레포 기준 브랜치의 `.claude/harness.json`에 `review.requireReviewCheck: false`가 있으면 `code-review` 체크 · 새 맥락 `code-reviewer` 실행 조건을 빼고 센다(하네스 레포 ADR-072)」. `block-dangerous-bash.sh:143`은 주석이라 짧게. 고친 뒤 `grep -rn '네 조건\|다섯 조건' plugins/`로 남은 곳을 보고 보고에 적는다
- 템플릿 `harness.json` `review.$comment` 끝에 `requireReviewCheck` 설명 한 문장(기본은 키 없음 = 리뷰 체크를 본다. `false`면 머지 가드가 기준 브랜치의 이 값을 읽고 리뷰 체크 조건을 뺀다. 하네스 레포 ADR-072). 템플릿에 키 자체는 넣지 않는다
- `plugins/claude-harness/skills/harness-doctor/SKILL.md` §8(86-97줄): 지운 `hooks/tests/readme-index.sh`를 source한다. 그 검사 묶음을 「하네스 레포에는 테스트가 없다(하네스 레포 ADR-072). 이 검사는 「해당 없음: 테스트 없음, 재설계 때 다시」로 적는다」 한 단락으로 바꾼다(구현 세션 제안 · 검증 세션 수용). 지운 파일을 되살리지 않는다
- 버전 0.86.0 → 0.87.0: `plugins/claude-harness/.claude-plugin/plugin.json` · `.claude-plugin/marketplace.json`의 플러그인 항목 · `docs/changes/0.87.0.md`(테스트 삭제는 개발 쪽이라 한 줄, 머지 가드 키 · 글 넷 · 템플릿 설명). `.claude/harness.json`의 `harness.version`은 검증 세션이 맞춘다
- CRITICAL(`.claude/rules/non-obvious-patterns.md` 인용): 「머지 조건을 바꾸면 조건을 따로 적은 글도 같은 PR에서 고친다. 판정 정본은 `plugins/claude-harness/hooks/lib/pr_merge_ok.py`인데, `conductor` SKILL · `conductor/references/decisions.md` · `conductor/references/seat.md` · 템플릿 `track-brief.md` · `block-dangerous-bash.sh` 주석이 조건 개수와 이름을 따로 적는다.」

## Acceptance Criteria

- `verify.test`(문법 검사) 통과 — 검증 세션이 판정한다
- AC-8 ~ 10은 step 3에서 검증 세션이 가짜 `gh`로 돌린다
- 이 step은 `tdd: false`다. 사유: 이 레포는 테스트를 두지 않는다(ADR-072)

## 검증 절차

1. 검증 세션이 판정 둘을 돈다
2. ARCHITECTURE 「불변 규칙」 대조(못 읽으면 본다 · 리뷰 체크는 CI로 안 셈 · 나머지 세 조건 그대로)
3. 결과는 검증 세션이 적는다

## 금지사항

- `.claude/` · `CLAUDE.md` · `docs/`(변경 기록 `docs/changes/0.87.0.md`만 예외) · `phases/`를 고치지 않는다
- 머지 가드의 다른 세 조건 · `fix`/`report` 꼴을 바꾸지 않는다
- hook 우회 · 요청 범위 밖 수정 금지
