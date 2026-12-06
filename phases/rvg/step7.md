# Step 7: review-and-realenv-fixes

수정 step — 실제 환경 step 6과 새 맥락 `code-reviewer` 1회차(리뷰한 커밋 8828918)에서 찾은 것을 고친다. 모두 「리뷰 체크가 거짓으로 성공하거나 아예 안 올라가는」 실패라 손실 · 실제 환경 실패에 든다.

## 읽어야 할 파일

- CLAUDE.md, docs/rvg-2026-12-06/{PRD,ARCHITECTURE,ADR}.md (ADR-044 결정 3 · 5)
- `plugins/claude-harness/hooks/lib/review_status.py` — 끝 훅
- `plugins/claude-harness/hooks/lib/pr_merge_ok.py` — 리뷰 체크 찾는 줄(`reviews = [...]`)
- 테스트(검증 세션이 이미 커밋): 하네스 레포 `hooks/tests/review-status.sh` · `hooks/test.sh` 머지 절의 「리뷰 체크」 케이스

## 의도

- 채우는 수용 조건: AC-5 · AC-6 · AC-11 · AC-12 · AC-1(다시) — 실제 GitHub에 상태가 올라가고, 지적 줄 꼴이 조금 달라도 성공으로 새지 않는다

## 작업

1. 상태 설명에서 4바이트 글자를 뺀다(실제 환경에서 찾음: GitHub가 「Description doesn't accept 4-byte Unicode」로 거절해 상태가 안 올라갔다)
   - 실패 설명: `남은 지적 크리티컬 <a> · 경고 <b> · 확인 필요 <c>`. 성공 설명 `남은 지적 없음`, 결과 줄 없음 설명은 그대로
   - 장부 안 글(등급 이모지 포함)은 그대로 둔다. GitHub로 가는 설명만 바꾼다
2. 지적 줄 읽기를 느슨하게, 모르면 막는 쪽으로(리뷰 [8828918-1])
   - 지적 번호 `\[([0-9a-f]{7}-\d+)\]`가 줄 어디에 있든 그 줄을 지적 후보로 본다(앞 공백 · `-` · `*` · `**` 상관없음)
   - 그 줄에서 번호 뒤에 처음 나오는 등급 기호를 쓴다: `🔴` · `🟡` · `⚠`(뒤 U+FE0F는 있어도 없어도 됨) → 장부 등급 `🔴` · `🟡` · `⚠️`
   - 같은 번호가 여러 줄에 나오면 등급이 있는 첫 줄을 쓴다(인계 줄처럼 번호만 다시 나오는 줄은 등급을 덮지 않는다). 어느 줄에도 등급이 없으면 `⚠️`(확인 필요)로 센다
   - 결과 줄(`REVIEW-RESULT …`)은 지적 후보에서 뺀다
3. 장부를 worktree 공용 자리로(리뷰 [8828918-2])
   - `git rev-parse --git-common-dir`(상대 경로면 cwd 기준) 아래 `claude-review.json`, 키는 지금처럼 브랜치 이름. worktree를 지우고 새 worktree에서 같은 브랜치로 다시 리뷰해도 앞 지적이 남는다
4. 판정기의 리뷰 체크를 상태(StatusContext)로만(리뷰 [8828918-3])
   - `pr_merge_ok.py`: `__typename == "StatusContext"`이고 `context == "code-review"`인 항목만 리뷰 체크다. 이름이 `code-review`인 체크 런(CI 잡)은 리뷰 체크가 아니고, 보통 CI 체크로 센다

## Acceptance Criteria

- `verify."$step".test` = `bash hooks/test.sh --since {since}` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: `번호만 있고 등급이 없으면 확인 필요로 센다` · `번호가 다시 나와도 처음 등급을 쓴다`
  - 비정상 입력: `들여쓴 지적 줄도 센다` · `굵은 등급 · VS16 없는 ⚠ 도 센다` · `리뷰 체크: 이름이 code-review 인 CI 잡은 리뷰 체크가 아니다`
  - 실패 경로: `🟡 하나: 설명은 GitHub 이 받는 글자(4바이트 없음)`
  - 상태 전이: `장부는 worktree 가 달라도 브랜치로 이어진다`
  - 동시성: 해당 없음

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트를 돌리지 않는다. `py_compile`은 돌려도 된다.
2. 결과는 검증 세션이 `phases/rvg/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서는 예외다.
- 끝 훅 파일을 셸 명령으로 실행하지 않는다(가드가 막는다). 커밋은 경로를 셸에 쓰지 않는 꼴(`git add -u` 등)로 한다.
