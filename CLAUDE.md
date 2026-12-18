# claude-harness

Claude Code 플러그인을 만드는 레포다. 마켓플레이스는 `plugins/claude-harness/`만 설치한다.

## 검증

- 평소(커밋 전 · PR 전): `bash hooks/test.sh --since {since}`. `{since}`에는 커밋 전이면 `HEAD`, PR 전이면 브랜치 시작점(`git merge-base HEAD origin/main`의 출력)을 넣는다. 표(`hooks/test-map.tsv`)에 없는 파일이 바뀌었을 때처럼 `test.sh`가 스스로 전부 돌면 그대로 둔다.
- PR 체크: 이 레포는 PR · main push에 하네스 CI를 돌리지 않는다(ADR-034). `kits/**`를 바꾼 push에만 kit CI(`kits.yml`)가 돌고, 머지 가드는 PR 머리 커밋의 그 체크도 본다. kit 체크는 kits 변경이 든 push의 머리 커밋에 붙어서, 그 뒤 kits 변경 없는 push로 머리가 바뀌면 머리에는 없다. 그때는 마지막 kit 실행(`gh run list --workflow kits.yml --branch <브랜치> -L 1`)의 `headSha`가 `kits/` 마지막 변경을 품는지 본다(ADR-071 결정 5). 브랜치를 push한 뒤 PR을 만들기 전에 `bash scripts/local-verify.sh`를 돌린다. 이 스크립트는 PR 전 평소 검증을 돌리고, 통과하면 머리 커밋에 `local-test` 체크를 올린다. 트랙 머지 조건의 「PR CI 통과」는 이 체크 통과다. 커밋을 더 올리면 다시 돌린다.
- 버전을 올리는 PR: 위 스크립트가 전체를 돈다(표가 `plugin.json`을 전부에 잇는다). 통과한 뒤에만 PR을 만들고, 출력 끝(「통과 N · 실패 0」 줄까지)을 PR 본문에 붙인다.
- 전체: `bash hooks/test.sh`. 사람이 시켰을 때만 돌린다. 릴리스 때는 `scripts/release.sh`가 로컬에서 전체를 돌린다. CI `full.yml`은 사람이 원할 때 손으로만 발동한다.
- 스킬이나 에이전트 글이 `verify`나 전체 테스트를 돌리라고 해도, 이 레포에서는 위 기준을 따른다. `commit` 스킬로 커밋할 때도 같다.
- 새 테스트: [「필요한 테스트」](docs/test-trim-2026-11-30/ADR.md) 기준에 맞는 것만 쓴다. 엣지 5축 칸에도 이 기준에 맞는 테스트 이름만 적고, 맞는 것이 없는 축에는 「해당 없음」이라고 적는다.

두 명령의 글자는 [.claude/harness.json](.claude/harness.json)의 `verify`가 정본이다. 언제 돌릴지는 위 기준을 따른다.

## 구조

진입점

- 플러그인: `plugins/claude-harness/hooks/hooks.json`(훅 등록) · `plugins/claude-harness/skills/*/SKILL.md`(스킬) · `plugins/claude-harness/agents/*.md`(에이전트)
- 개발 쪽: `hooks/test.sh`(테스트) · `scripts/release.sh`(릴리스) · `evals/README.md`(eval 실행법)
- 설치 범위: `.claude-plugin/marketplace.json`의 `source`

루트 `hooks/`에는 테스트만 있다. 실제 훅은 `plugins/claude-harness/hooks/`에서 고친다. 훅을 만들거나 고치면 먼저 [훅 작성 기준](docs/hook-authoring.md)을 읽는다.

의존 방향: 개발 쪽 → 플러그인. 개발 쪽은 플러그인 파일을 읽고 실행한다. 플러그인의 훅과 스크립트는 개발 쪽 파일을 불러오지 않는다(import · source). 설치본에는 개발 쪽 파일이 없어서 그 파일에 기대면 설치한 곳에서 깨진다. 플러그인 글에서 개발 쪽 파일을 가리킬 때는 앞에 「하네스 레포」를 붙인다.
