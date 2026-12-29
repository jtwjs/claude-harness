# Step 13: order-copies-terms

`tdd: false`(사유: 하네스 레포 ADR-072. 글만 고친다).

회고 단계의 규칙 감사가 찾은 것을 고치는 수정 step이다. 이 PR이 회고 글에 0절을 더하면서, 그 차례를 옮겨 적은 글 셋을 안 고쳤다. 이 PR이 더한 용어 둘은 코드와 다르게 말한다. 정한 쪽은 트랙이다(2026-12-29).

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/skills/sdd/references/reflect.md: 제목과 「0. 막힌 장면 판정」
- plugins/claude-harness/docs/terms.md: `훅 기록` · `장면 파일` 행
- plugins/claude-harness/hooks/lib/hook_fail.py: 머리 글

## 의도

- 채우는 수용 조건: 없음
- 차례를 옮겨 적은 글만 보고 도는 세션이 막힌 장면 판정을 건너뛰지 않게 한다
- 훅 기록에 줄이 없는 것을 훅이 안 돈 것으로 읽지 않게 한다

## 작업

아래 글자만 바꾼다. 왼쪽 글자는 파일마다 한 번만 나온다.

1. `plugins/claude-harness/skills/sdd/SKILL.md`: `④ REFLECT(회고 1장 →` → `④ REFLECT(막힌 장면 판정 → 회고 1장 →`
2. `plugins/claude-harness/skills/sdd/references/reflect.md` 제목: `# ④ REFLECT 절차 — 회고 1장 →` → `# ④ REFLECT 절차 — 막힌 장면 판정 → 회고 1장 →`
3. `plugins/claude-harness/skills/harness-gaps/SKILL.md`: `가 정본(회고 1장 →` → `가 정본(막힌 장면 판정 → 회고 1장 →`
4. `plugins/claude-harness/docs/terms.md`의 두 행을 바꾼다

   ```markdown
   | 훅 기록 | 훅이 끝날 때 한 줄씩 남는 탭 나눔 기록. 파이썬을 바로 부르는 기록 훅은 실패했을 때와 관측 줄을 쓴 뒤에만 남긴다. 규칙 기록과 다른 파일이다 |
   | 장면 파일 | 스크립트가 세션 기록에서 막힌 호출과 같이 낸 호출, 그 뒤의 호출을 추려 워크트리의 git 폴더 안에 잠깐 두는 파일. 관측 에이전트가 읽고 기록 훅이 지운다. 남아 있으면 스크립트가 다음에 돌 때 지우고, 하루가 넘은 것은 세션이 시작될 때 훅이 지운다 |
   ```

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과 — 검증 세션이 판정한다
- 바뀐 파일은 넷이고, `git diff --numstat`이 `terms.md`는 2 · 2, 나머지 셋은 1 · 1이다
- 바꾼 글자가 위 「작업」의 글자와 같다

## 검증 절차

1. 검증 세션이 위 AC를 확인한다.
2. 검증 세션이 push하고 글 리뷰 3회차를 부른다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · **테스트 파일 수정** 금지. 위에 적지 않은 줄을 고치지 않는다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `block-observer.md`는 고치지 않는다.
- `~/.claude` 아래를 읽지 않는다. 설치된 플러그인 사본은 고치지 않는다.
