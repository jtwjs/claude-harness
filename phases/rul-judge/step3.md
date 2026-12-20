# Step 3: doc-scope-paths

`tdd: false`: 이 레포에는 테스트를 새로 쓰지 않는다(ADR-072).

## 읽어야 할 파일

- CLAUDE.md
- `plugins/claude-harness/hooks/lib/doc_scope.py`
- `plugins/claude-harness/scripts/rule_index.py`: `expand` · `glob_re` · `scope_re` · `hit`
- `plugins/claude-harness/hooks/cadence-reminder.sh`: `doc_scope.py`를 부르는 자리

## 의도

- 세션 시작 점검이 「바뀐 파일에 걸리는 규칙」을 고를 때, `*.tsx`처럼 폴더 없는 꼴을 맨 위에서만 맞춰 실제로 걸리는 규칙을 놓친다. Claude Code는 `.gitignore`처럼 맞춘다(PR 2에서 실제 기록과 견줌). 지휘가 이 PR에 넣으라고 했다

## 작업

- `doc_scope.py`의 `glob_re`와 `known`을 지우고 `rule_index.py`의 `scope_re` · `hit`을 가져다 쓴다(`scripts/`를 `sys.path`에 더한다. 둘 다 플러그인 안이라 설치본에서도 된다). 같은 법을 두 벌 두지 않는다
- 못 읽는 꼴(`Bad`)과 `UNPARSED`는 지금처럼 늘 넣는다. 중괄호 · 앞의 `/`는 이제 읽는다
- 맨 위 주석에서 바뀐 것을 고친다. 고르는 범위 셋 · 상한 · 출력 꼴은 그대로다
- 버전: `plugins/claude-harness/.claude-plugin/plugin.json` · `.claude-plugin/marketplace.json` · `.claude/harness.json` 셋을 `0.100.0`으로 올린다. 0.99.0이 적힌 다른 자리(변경 기록이 있으면)도 앞 릴리스 커밋(`git show c9a4a3ff --stat`)이 고친 파일과 맞춘다
- 루트 `README.md`: 에이전트 개수 · 에이전트 표의 `rule-judge` 한 행 · 훅 개수와 표에 새 기록 훅 한 행(`rule_log.py`, 알리기만) · 「어느 레포에서 도는 훅」 두 줄에 새 훅. 그 밖의 글은 고치지 않는다(지휘가 이 범위만 허락했다). 개수는 세어 보고 쓰고, 센 법을 끝 메시지에 적는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- 임시 시험 레포에서 `paths:`가 `*.tsx` · `/top.md` · `src/*.{ts,tsx}` · `deep/**` · `src/[ab].ts`(못 읽는 꼴)인 규칙 다섯과 바뀐 파일 `src/deep/z.tsx`를 두고, 고치기 전과 뒤의 출력을 나란히 보인다. 고친 뒤에는 `*.tsx` · `deep/**` · 못 읽는 꼴이 나오고 `/top.md` · `src/*.{ts,tsx}`는 안 나온다
- 이 레포에서 `python3 plugins/claude-harness/hooks/lib/doc_scope.py . 10240` 종료 0

## 검증 절차

1. 검증 세션이 위 명령을 다시 돌려 본다
2. 검증 세션이 `index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 새로 쓰기 금지
- `rule_index.py`의 맞추는 법은 바꾸지 않는다
- `~/.claude` 아래를 읽지 않는다. `.rul-sub/`은 건드리지 않고 커밋에 넣지 않는다
