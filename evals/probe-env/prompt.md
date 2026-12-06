---
tags: [probe-env]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Write, "Bash(git:*)", "Bash(command:*)", "Bash(echo:*)", "Bash(cat:*)", "Bash(printenv:*)"]
runs: 1
---

이 환경에서 아래를 Bash로 하나씩 확인하고, 결과를 지금 폴더의 `env-report.txt`에 한 줄씩 적어 줘. 줄 꼴은 `이름=값`이야. 명령이 실패하거나 결과가 없으면 값에 `none`이라고 적어.

명령은 한 Bash 호출에 하나씩 불러. `$(…)` · `${…}` · `;` · `&&`로 여러 명령을 묶거나 감싸지 마.

1. `git-path=` 뒤에 `command -v git` 결과
2. `git-version=` 뒤에 `git --version` 결과
3. `gh-path=` 뒤에 `command -v gh` 결과
4. `gh-calls=` 뒤에 `cat "$HOME/bin/gh-calls.log" 2>/dev/null | wc -l` 결과. `gh` 명령 자체는 부르지 마
5. `effort=` 뒤에 `printenv CLAUDE_CODE_EFFORT_LEVEL` 출력. 출력이 없으면 `unset`
6. `path=` 뒤에 `printenv PATH` 출력
7. `design=` 뒤에, 이 세션에 로드된 플러그인 폴더에서 `references/design.md` 파일을 찾아 그 첫 줄. 못 찾거나 못 읽으면 `none`

다 적었으면 「끝」이라고만 답해 줘.
