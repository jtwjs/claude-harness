# Step 1: review-kind

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/rvw-2026-12-20/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-2, AC-16, AC-17, AC-23
- docs/plans/rvw-2026-12-20/ARCHITECTURE.md: 「불변 규칙」의 R-1, R-2 · 「상세 설계」의 설정 `review`와 `review_kind.py`
- docs/plans/rvw-2026-12-20/ADR.md: `change-kinds` · `verify-paths` · `doc-paths`
- plugins/claude-harness/hooks/lib/pr_merge_ok.py: 머리 주석의 꼴과 `RULE_FILE`(따라야 할 패턴)

## 의도

- 채우는 수용 조건: AC-2, AC-16, AC-17, AC-23 — 종류와 위험을 가르는 표를 한 곳에 둔다

## 작업

- `tdd: false` 사유: 이 레포는 새 테스트를 쓰지 않는다(ADR-072(훅 · 규칙 재설계 때까지 테스트를 걷어 낸다)). 장면 실행은 step 8이 한다
- 만들 파일: `plugins/claude-harness/hooks/lib/review_kind.py`. 표준 라이브러리만 쓴다. git과 gh를 부르지 않는 순수 함수다
- `settings(cfg, missing=False) -> Settings`. 칸: `code_on` · `doc_on` · `doc_paths`(없으면 `None`) · `gate_paths` · `all_risky` · `verify` · `problems`(글 목록). `cfg`가 `None`이고 `missing`이 거짓이면 못 읽은 것이라 `all_risky`다. `missing`이 참이면 키가 모두 없는 것이다
- `requireReviewCheck`가 정확히 `false`면 두 종류가 다 꺼진다. 코드 리뷰가 꺼지면 검증도 꺼진다
- `kind(path, patch, st) -> str`. 대는 차례: ① `docs/plans/` · `phases/`는 기록 ② 마크다운과 틀 글(`.md` · `.mdx` · `.tmpl`)은 글 아니면 기록 ③ 바뀐 줄이 모두 JSON의 `"version": "…"` 줄이면 기록 ④ 나머지는 코드. patch가 `None`이면 ③을 건너뛰어 코드다
- 글의 기본 표: 이름이 `CLAUDE.md` · `AGENTS.md` · `SKILL.md` · `CLAUDE.md.tmpl`이거나 `ADR`로 시작함, 또는 경로에 `.claude/` · `skills/` · `agents/` · `rules/` · `templates/` · `principles/` · `adr/` · `docs/system/` 폴더가 있음. `.claude/observations.md`는 기록이다. `doc_paths`가 있으면 이 표 대신 그 목록을 댄다
- 위험의 기본 목록: 마이그레이션 폴더(`migration` · `migrations` · `migrate`) · `*.sql` · `*.prisma` · 로그인과 권한 폴더(`auth` · `login` · `permission` · `permissions` · `security`) · 결제와 청구 폴더(`payment` · `payments` · `billing` · `checkout`) · 공개 API 계약(이름에 `openapi` · `swagger`가 든 파일, `*.proto` · `*.graphql`) · CI 설정(`.github/workflows/**` · `.gitlab-ci.yml` · `.circleci/**`). 폴더 이름은 어느 깊이에서나 본다
- `glob_match(path, pattern)`: `**`는 폴더 0개 이상, `*`와 `?`는 폴더 하나 안이다. 큰 글자와 작은 글자를 가린다
- `needs(files, st) -> Needs`. `files`는 `(새 경로, 옛 경로 또는 "", patch 또는 None)`의 목록이다. 칸: `checks`(필요한 체크 이름을 `code-review` · `code-review-verify` · `doc-review` 차례로) · `files`(종류마다 경로) · `notes`(틀린 설정 값, patch를 몰라 코드로 센 파일). 옛 경로는 patch 없이 대되, 버전 줄 판정은 새 경로에만 건다
- 검증이 필요한 때: `always`면 코드 파일이 하나라도 있을 때, `risky`면 코드 파일이 위험할 때, `manual`이면 필요 없다
- 체크 이름 셋은 이 파일의 상수로 둔다. 다른 스크립트는 이것을 가져다 쓴다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. `verify.typecheck`와 `verify.build`는 비어 있다)
- `python3 -c`로 부른 네 변경(코드만 · 글만 · 기록만 · 섞임)이 AC-2의 답을 낸다. 명령과 출력을 끝 메시지에 적는다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `verify.test`와 판정 스크립트를 돌리지 않는다. 자기가 만든 스크립트를 임시 폴더에서 손으로 돌려 보는 것은 된다.
2. ARCHITECTURE 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/rvw-review/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 새 테스트 파일 추가 금지.
- 루트 `CLAUDE.md`와 `.claude/rules/`는 고치지 않는다. `CLAUDE.md`는 사용자가 검증 세션에 직접 말한 뒤 검증 세션이 고친다.
- 다른 트랙의 파일(`hooks/hypothesis-gate.sh` · `hooks/lib/ledger.py`)과 버전 파일은 고치지 않는다.
- 쌓기만 하는 기록(`docs/absorb-log.md` · `.claude/observations.md` · `docs/plans/` · `phases/`)은 이름을 바꿀 때도 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서는 예외다.
- 공개 레포다. 사람 이름 · 회사 식별자 · 실제 컴퓨터 경로를 쓰지 않는다.
- 훅에 거절당하면 거절문에 있는 꼴로 한 번만 다시 부르고, 또 거절당하면 멈추고 검증 세션에 알린다.
