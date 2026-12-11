# Step 5: review-fix-2 (REVIEW 2회차 수정)

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/rdl-2026-12-11/DESIGN-DOC.md` 「12」 검토 에이전트 부르는 글
- 고칠 파일: `plugins/claude-harness/skills/ledger-audit/SKILL.md` 「검토」 절
- 참고(고치지 않는다): `plugins/claude-harness/agents/ledger-reviewer.md`(「그 일이 레포에 없으면 해당 없음」 판정)

## 의도

- 새 맥락 리뷰 1회차의 확인 필요 f05e87c-3을 닫는다. 검토 에이전트에 넘기는 값에 대상 레포 경로가 없어, 사람이 다른 폴더에서 `/ledger-audit <경로>`로 부르면 에이전트가 「해당 없음」을 판정할 때 작업 폴더의 레포를 볼 수 있다. 2회차 리뷰가 이 지적을 열린 채로 둬서 머리 커밋 코드 리뷰 체크가 실패로 남았다. 에이전트 글은 이번 비목표라 스킬 쪽에서 한 줄로 막는다(ADR-056 D6과 같은 자리). 채우는 수용 조건: AC-5

## 작업

- SKILL.md 「검토」 절, 「그리고 이 한 줄을 그대로 넣는다: 「LEDGER는 …」」 줄 바로 앞에 한 줄을 더한다: 대상 레포 절대 경로도 「대상 레포: <절대 경로>. 결과 문서의 근거 경로는 이 레포 기준이다」로 넣는다.
- 다른 줄 · 절 · frontmatter는 고치지 않는다. 결과 문서에는 지금처럼 절대 경로를 쓰지 않는다(이 줄은 에이전트를 부르는 글에만 들어간다).

### 검증 세션이 맡는 것(구현 세션은 고치지 않는다)

- 테스트 `hooks/tests/ledger-audit-path.sh`의 `_la_run` env에 `GIT_CEILING_DIRECTORIES="$_la_d"`를 더한다. 임시 폴더가 git 작업 폴더 안에 있는 환경에서 git 최상위 판정이 그 위 레포를 잡아 4건이 실패하는 것을 막는다(2회차 리뷰 제안, 재현함)
- DESIGN-DOC 「10」 종료 1 설명 · 「12」 부르는 글에 이 줄

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다
- AC-8: `python3 scripts/always-on.py plugins/claude-harness` 합계 1964 그대로
- SKILL.md 글 대조(검증 세션): 위 한 줄이 「검토」 절에 들어갔고 다른 곳은 diff 0
- 엣지 5축: 해당 없음: 글 한 줄이라 테스트로 잴 동작이 없다(에이전트 판정은 실행마다 흔들려 단언할 수 없다). 다음 실사용에서 「해당 없음」 근거가 대상 레포 파일을 가리키는지 사람이 본다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 결과는 검증 세션이 판정 스크립트 뒤 `phases/rdl/index.json`의 이 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지. 에이전트 글을 고치지 않는다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
