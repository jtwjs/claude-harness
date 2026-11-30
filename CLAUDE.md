# claude-harness

Claude Code 플러그인을 만드는 레포다. 마켓플레이스는 `plugins/claude-harness/`만 설치한다.

## 검증

- 평소(커밋 전 · PR 전): `bash hooks/test.sh --since {since}`. `{since}`에는 커밋 전이면 `HEAD`, PR 전이면 브랜치 시작점(`git merge-base HEAD origin/main`의 출력)을 넣는다. 표(`hooks/test-map.tsv`)에 없는 파일이 바뀌었을 때처럼 `test.sh`가 스스로 전부 돌면 그대로 둔다.
- 전체: `bash hooks/test.sh`. 사람이 시켰을 때만 돌린다. 릴리스 때는 `scripts/release.sh`가 CI의 `full.yml`로 전체를 돌린다.
- 스킬이나 에이전트 글이 `verify`나 전체 테스트를 돌리라고 해도, 이 레포에서는 위 기준을 따른다. `commit` 스킬로 커밋할 때도 같다.
- 새 테스트: [「필요한 테스트」](docs/test-trim-2026-11-30/ADR.md) 기준에 맞는 것만 쓴다. 엣지 5축 칸에도 이 기준에 맞는 테스트 이름만 적고, 맞는 것이 없는 축에는 「해당 없음」이라고 적는다.

두 명령의 글자는 [.claude/harness.json](.claude/harness.json)의 `verify`가 정본이다. 언제 돌릴지는 위 기준을 따른다.

## 구조

진입점

- 플러그인: `plugins/claude-harness/hooks/hooks.json`(훅 등록) · `plugins/claude-harness/skills/*/SKILL.md`(스킬) · `plugins/claude-harness/agents/*.md`(에이전트)
- 개발 쪽: `hooks/test.sh`(테스트) · `scripts/release.sh`(릴리스) · `evals/README.md`(eval 실행법)
- 설치 범위: `.claude-plugin/marketplace.json`의 `source`

루트 `hooks/`에는 테스트만 있다. 실제 훅은 `plugins/claude-harness/hooks/`에서 고친다.

의존 방향: 개발 쪽 → 플러그인. 개발 쪽은 플러그인 파일을 읽고 실행한다. 플러그인의 훅과 스크립트는 개발 쪽 파일을 불러오지 않는다(import · source). 설치본에는 개발 쪽 파일이 없어서 그 파일에 기대면 설치한 곳에서 깨진다. 플러그인 글에서 개발 쪽 파일을 가리킬 때는 앞에 「하네스 레포」를 붙인다.
