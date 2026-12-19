# Step 3: say-understanding-first

## 읽어야 할 파일

- `CLAUDE.md`, `.claude/rules/non-obvious-patterns.md`
- `docs/plans/flw-2026-12-19/ARCHITECTURE.md`의 「불변 규칙」과 「코드 지도: 묶음 5」
- `docs/plans/flw-2026-12-19/DESIGN-DOC.md`의 맨 앞 「강의에서 더하는 넷」
- 고칠 파일(`plugins/claude-harness/` 아래): `skills/sdd/references/implement.md`, `skills/conductor/references/doorbell.md` · `session-end.md`, `skills/sdd-plan/SKILL.md`, `skills/sdd/SKILL.md`(계획 승인 칸)

## 의도

- 채우는 수용 조건: AC-12. 구현 세션이 코드를 쓰기 전에 잘못 안 것을 바로잡는다.
- tdd가 false인 이유: ADR-072.

## 작업

1. `implement.md` 「② IMPLEMENT」: 첫 넘김을 받은 구현 세션은 코드를 쓰기 전에 세 줄을 검증 세션에 보내고 답을 기다린다. phase마다 한 번이고 step마다 하지 않는다
   - 꼴: `이해한 것: …` / `범위 밖으로 본 것: …` / `확인할 점: … 또는 없음`
   - 검증 세션은 `이해 맞음` 또는 고칠 점을 답한다. 틀린 까닭이 첫 테스트나 step 글이면 그것을 고쳐 다시 넘긴다. 설계 결정만 지휘로 올린다
   - 구현 세션은 `이해 맞음`을 받은 뒤에 시작한다
2. `doorbell.md` 연락 표에 두 줄을 더한다(구현 → 검증, 검증 → 구현)
3. 혼자 도는 sdd: `sdd-plan` §5와 `sdd/SKILL.md`의 계획 승인에서 같은 세 줄을 함께 보인다. 멈춤은 세 곳 그대로다
4. `session-end.md` 「작업의 끝」: PR이 여러 개인 작업이면 올릴 것을 받을 때마다 지휘 자리의 진행 기록 파일에 적고, 마지막에 대기 줄 하나로 옮긴다. 파일 이름은 지휘 자리 문서가 정한다. 지금의 「지휘가 모아 뒀다가」 문장을 이것으로 바꾼다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 세 줄의 꼴이 `implement.md` 한 곳에 있고 다른 글은 가리킨다
- 혼자일 때의 멈춤이 세 곳 그대로다

## 검증 절차

1. 검증 세션이 위 명령과 글 대조를 한다. 구현 세션은 문법 검사만 돌린다.
2. 결과는 검증 세션이 `phases/flw-fresh-eyes/index.json`에 적는다.

## 금지사항

- 묶음 6(카탈로그)과 5단계(`harness-doctor` · 「남은 지적 파일」 이름 · 리뷰어 재설계)의 몫을 고치지 않는다.
- 새 훅과 테스트를 만들지 않는다. 규칙 파일, `docs/plans/`, `phases/`, 소유 경로 밖을 고치지 않는다. hook 우회 금지. `~/.claude` 아래를 읽지 않는다.
