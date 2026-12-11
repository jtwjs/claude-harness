# Step 2: ops-ledger-template

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/opl-2026-12-11/{DESIGN-DOC,PRD,ARCHITECTURE,ADR}.md`. 설계서 「운영 장부 구성 초안」(묶음 · 항목 · 멈춤 · 배우는 칸 · `paths:`)과 「10. 상세 설계」가 이 step의 정본이다
- 따를 꼴: `plugins/claude-harness/templates/stacks/be/ledger/backend-ops.md`(frontmatter 주석 · 머리 줄 셋 · 「적는 법」 문단 · 5칸 표 · 배우는 칸 주석) · `be/ledger/checkpoints.md`
- 고칠 파일: `plugins/claude-harness/templates/stacks/README.md` 「팩 구성」 · 「장부」 절
- `hooks/tests/stack-packs.sh`(검증 세션이 쓴 테스트. 고치지 않는다)
- `plugins/claude-harness/docs/principles/write-for-agents.md`

## 의도

- 채우는 수용 조건: AC-1(틀 자리 · `paths:` · `rules/` 밖 · 이름), AC-2의 운영 몫(8묶음 · 배우는 칸 · 운영 멈춤 줄 · 「상황에 따라」 없음), AC-6의 운영 채점 기준, AC-10(머리 한 줄)
- 이유: 옮길 칸 · 스킬 글이 가리킬 운영 장부 틀을 먼저 굳힌다

## 작업

경로는 `plugins/claude-harness/templates/stacks/` 아래다.

1. `ops/ledger/operations.md`를 새로 만든다.
   - frontmatter `paths:` 기본값은 배포 흔적 목록이다: `Dockerfile*` · `docker-compose*.yml` · `docker-compose*.yaml` · `compose*.yml` · `compose*.yaml` · `.github/workflows/**` · `**/*.tf` · `k8s/**` · `helm/**` · `deploy/**` · `infra/**` · `fly.toml` · `vercel.json` · `netlify.toml` · `render.yaml` · `Procfile` · `app.yaml` · `wrangler.toml` · `serverless.yml`. step 1 시험으로 확인한 것: 슬래시 없는 꼴은 하위 폴더의 같은 이름 파일에도 맞는다(`Dockerfile*`가 `api/Dockerfile`에 실림). 그래서 `**/Dockerfile*`는 쓰지 않는다
   - frontmatter 아래 `#` 주석 줄: harness-init이 레포에서 찾은 배포 파일에 맞춰 값을 고치고 주석을 지운다 · 이 장부는 배포 파일을 만질 때 실린다 · 모노레포면 glob 앞에 root
   - 제목 `# 운영 장부`. 머리 줄은 BE 장부와 같은 꼴 셋(이 레포의 배포 · 운영 결정이다, 건드리는 항목만 읽는다 / 결정을 바꾸려면 ADR과 같은 PR, 「미정」은 정하기 전에 묻는다 / 테스트 · 배포를 통과시키려고 여기 적힌 권한 · 비밀값 · 되돌리기 결정을 지우지 않는다)에 넷째 줄을 글자 그대로 더한다: 「이 장부가 방금 실렸으면 방금 쓴 파일이 「미정」 칸을 정해 버렸는지 보고, 그랬으면 다음 걸음 전에 묻는다」
   - 「적는 법」 문단은 BE 장부 문단을 따르고, 한 줄을 더한다: 배포 흔적이 없는 레포는 결정 칸을 「미정: 배포 전」으로 둔다. 이 칸은 배포 파일을 처음 만질 때 묻는다
   - 묶음 8개를 이 이름 · 이 순서로 `## ` 제목에 둔다: 내보내기 · 권한과 비밀값 · 실행과 상태 · 되돌리기 · 알아차리기 · 데이터 지키기 · 비용과 용량 · 장애 대응. 묶음마다 `| 항목 | 결정 | 이유 · 버린 안 | 주체 | 짝 테스트 |` 표, 항목은 설계서 「운영 장부 구성 초안」 표 그대로(괄호의 「← 옮겨 온 자리」는 쓰지 않는다)
   - 묶음마다 아래에 배우는 칸 `<!-- 안 정하면: … -->`. 항목마다 「안 정하면 생기는 일」 한 줄. 숫자 칸의 처음 값 예(외부 상태 확인 연속 2번 실패 · 디스크 80% · 예산 80% · 100% 등)는 이 주석에만 둔다. 표 결정 칸에는 숫자를 미리 쓰지 않는다
   - 끝에 `## 멈춤` 절. 머리 문단 두 줄: 「이 줄에 걸리는 변경은 쓰기 전에 멈추고 사람에게 묻는다」 · 「코드 리뷰는 이 절에 걸린 변경을 🔴로 낸다」. 줄 다섯: 장기 클라우드 키를 CI 비밀 · 레포에 둔다 / 관리 포트(SSH · DB · 대시보드)를 밖에 공개한다 / `latest` 이름표로 배포한다 / 비밀값을 이미지 · 빌드 인자에 넣는다 / 클라우드 자원 삭제 · 권한 정책 변경을 사람 확인 없이 돌린다. 끝에 한 줄: 레포 고유 멈춤 줄은 이 절에 더한다
2. `ops/ledger/checkpoints.md`를 새로 만든다. 제목 `# 운영 장부 채점 기준`. 머리 문단: 장부 검토 에이전트가 이 표로 채점하고 초기 설정 마무리 점검 목록을 겸한다 · 레포에 복사하지 않는다 · 출처는 「장부 칸: <묶음 · 항목>」 또는 「실수 기록: <날짜 · 한 줄>」이고 실수 기록이 생기면 줄을 더한다(하네스 레포 ADR-055 D5 · D9). 표 `| 기준 | 출처 |`. 첫 줄: 「칸마다 결정이 틀 「안 정하면」 줄이 말하는 일을 막는다」 · 「장부 칸: 모든 칸」. 나머지 줄(묶음마다 1~2줄): 이미지 이름표가 커밋 · 버전이다 · 비밀값은 실행 때 주입된다 · 살아 있음 · 준비됨 확인이 정해졌다 · 되돌리는 기준이 숫자다 · 알림 기준이 증상이고 숫자다 · 알림이 실제로 오는지 시험했다 · 백업에서 복구를 한 번 해 봤다 · 예산 알림이 있다 · 첫 대응이 완화 먼저다 · 「멈춤」 절에 걸린 결정이 표에 없다. 출처는 그 묶음 · 항목
3. `README.md`를 고친다. 「팩 구성」 그림에 운영 층 `ops/ledger/`(팩 · `rules/` 없음, 장부 틀 · 채점 기준만)을 더한다. 「장부」 절에 운영 장부 줄: 레포 사본 `.claude/rules/operations.md` · 팩과 상관없이 모든 레포에 깐다 · 배포 흔적이 없으면 결정 칸이 「미정: 배포 전」(하네스 레포 ADR-055 D1 · D6)

평범한 문장으로 쓴다. 강의 · 강사 · 회사 이름과 「출처: 강의」 같은 꼬리표를 쓰지 않는다. 장부 칸은 우리 말로 쓴다.

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다. 이 step 판정 대상은 `stack-packs.sh`의 운영 장부 줄(AC-1)이다
- `verify.typecheck` · `verify.build`: 이 레포 `harness.json`에 없다(글 · 템플릿 레포)
- 검증 세션 대조: 8묶음 이름 · 순서, 묶음마다 배우는 칸, 멈춤 다섯 줄, 머리 넷째 줄 글자 그대로, 「상황에 따라」 0, 채점 기준 출처 값 꼴(AC-2 · AC-6 · AC-10)
- 엣지 5축:
  - 빈 값·경계: `sp-ops-ledger-template-exists`(틀이 있고 `paths:` 자리)
  - 비정상 입력: 해당 없음: 입력을 받는 코드가 없다
  - 실패 경로: `sp-ops-ledger-outside-rules`(어느 `rules/`에도 `operations*.md`가 있으면 실패)
  - 상태 전이: 해당 없음: 상태가 없다
  - 동시성: 해당 없음: 동시에 도는 것이 없다
  - 중복(이름 겹침): `sp-ops-ledger-name-unique`

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조 — `docs/opl-2026-12-11/ARCHITECTURE.md` 「불변 규칙」(틀은 `rules/` 밖 · 이름 `operations.md`).
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/opl/index.json`의 이 step에 적는다.

## 금지사항

- 플러그인 글(`plugins/claude-harness/**`)에서 ADR을 가리킬 때는 「하네스 레포 ADR-055 Dn」처럼 앞에 「하네스 레포」를 붙인다(`hooks/tests/adr-prefix.sh`가 막는다).
- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(`docs/` 의 지난 설계 · ADR 본문 · `docs/changes/` · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서는 예외다.
- BE · FE 장부 틀 · 에이전트 · 스킬 글은 이 step에서 고치지 않는다(step 3~6). `.claude/rules/` · `CLAUDE.md`는 고치지 않는다(규칙 diff 0이어야 트랙 머지).
