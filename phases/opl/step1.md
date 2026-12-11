# Step 1: paths-glob-measure

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/opl-2026-12-11/DESIGN-DOC.md` 「맥락」의 「경로 지정 장부가 새 파일에 실리나」(시험 방법 · 결과 3) · 「우리 칸」 가정 첫 줄

## 의도

- 채우는 수용 조건: 없음(가정 확인). step 2의 운영 장부 `paths:` 기본값 꼴을 정한다
- 이유: 운영 장부 `paths:`에 별표가 이름 중간 · 끝에 든 꼴(`Dockerfile*` · `docker-compose*.yml`)을 쓰려 한다. 이 꼴이 안 맞으면 배포 파일을 만져도 장부가 안 실리고, 정적 검사로는 안 보인다
- kind: measure · tdd: false — 바꿀 파일이 없는 측정이다. 검증 세션이 돈다

## 작업

1. 하네스 레포 안에 추적하지 않는 시험 폴더(`_exp-glob-<시각>/r`)를 만들고 `git init` 한다. 신뢰한 폴더 아래여야 레포 지시가 실린다(설계서 맥락 결과 3)
2. `.claude/rules/`에 규칙 넷을 둔다. 파일마다 다른 표시 글자를 넣는다
   - `paths: ["Dockerfile*"]` · `paths: ["**/Dockerfile*"]` · `paths: ["docker-compose*.yml"]` · `paths: [".github/workflows/**"]`
3. 헤드리스 세션(`claude -p`, Bash · Glob · Grep 막음)에 새 파일 넷을 쓰게 한다: `Dockerfile.prod` · `api/Dockerfile` · `docker-compose.dev.yml` · `.github/workflows/deploy.yml`
4. 대화 기록에서 쓰기마다 어느 규칙 첨부(`nested_memory`)가 붙었는지 센다
5. 시험 폴더를 스크래치로 옮겨 레포 작업 트리를 깨끗하게 둔다(`rm -rf`는 훅이 막는다)

## Acceptance Criteria

- `summary`에 돌린 명령(백틱)과 꼴마다 실림 여부(실림 / 안 실림)를 적는다
- 안 실리는 꼴이 있으면 step 2 「작업」의 `paths:` 기본값을 풀어 쓴 꼴로 고친 뒤 넘긴다
- 레포 `git status`에 시험 폴더가 남지 않는다

## 검증 절차

1. 검증 세션이 위 명령을 돌리고 결과를 `phases/opl/index.json` 이 step `summary`에 적는다

## 금지사항

- 시험 폴더를 커밋하지 않는다. 시험 대화 기록 외의 `~/.claude` 아래를 읽지 않는다
- 시험 결과에 개인 경로를 적지 않는다(`summary`에는 상대 경로만)
