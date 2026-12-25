# Step 10: review-fix-2

`P/`는 `plugins/claude-harness/`다. 검증 리뷰에서 나온 것을 고친다.

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/doctor-2026-12-25/ARCHITECTURE.md: 불변 규칙 R-10
- P/skills/harness-doctor/scripts/doctor.py: `check_routes` · `ask_exists` · `check_ignore`
- P/skills/harness-doctor/SKILL.md

## 의도

- 찾아본 곳이 좁은데 「없다」고 단정하는 두 곳을 고친다(R-10). 안내를 따르면 멀쩡한 줄을 지우게 된다
- `tdd: false`: 이 레포에는 새 테스트를 쓰지 않는다(ADR-072)

## 작업

1. 라우팅 표(4): ⚠️는 옛 이름(이름 바꿈 표)과, `claude-harness:`가 붙었는데 플러그인에 없는 이름에만 낸다. 그 밖에 못 찾은 이름은 한 줄로 묶어 「확인 못 함」으로 낸다. 개수와 이름 · 줄을 보이고, 까닭은 「다른 플러그인 · 내장 · 사용자 폴더의 스킬은 스크립트가 못 본다」다. 이름이 모두 있을 때의 ✅는 그대로다
2. 확인받기(7-d): `run`이 없는 꼴(`pnpm x` · `yarn x` · `bun x`)이 `package.json`의 scripts에 없으면 「없음」이 아니라 가를 수 없음이다. 기본 명령이나 깔린 도구일 수 있다. scripts에 있으면 지금처럼 있음이다. `run`이 있는 꼴(`npm run x` · `pnpm run x`)은 지금처럼 ⚠️다. 앞 판에 있던 제외 목록이 필요 없어지면 지운다
3. gitignore(7-c): `.env.local` · `.env.production`처럼 `.env.`로 시작하는 파일이 git에 올라가 있으면 알림 한 줄로 개수와 경로를 낸다. 비밀값이 들었는지 보라고 한다. 본보기 파일(`example` · `sample` · `template` · `dist`가 든 이름)은 뺀다. 내용은 읽지 않는다. ✅ · ⚠️는 그대로 `.env`로만 가른다
4. SKILL.md: 검사 표 4번과, 「스크립트가 못 보아서 모델이 잇는 것」의 스킬 이름 줄에 라우팅 표의 확인 못 한 이름도 같은 곳과 견준다고 한 구절 더한다. 7-c · 7-d의 설명이 달라지면 맞춘다. 줄 수를 늘리지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0 (`verify.test`)
- 라우팅 표에 `/code-review` · `superpowers:brainstorming` · `aside-browser`를 더하면 「확인 못 함」 한 줄이고 ⚠️가 없다. `/harness-score`와 `claude-harness:nope`는 ⚠️다
- `Bash(pnpm add *)` · `Bash(yarn install)` · `Bash(bun add *)`에 ⚠️가 없다. `Bash(npm run gone)`은 ⚠️다
- `.env.local`을 올리면 알림이 나오고, `.env.example`은 안 나온다
- 되돌리면 처음과 같다. 이 레포의 셈이 달라지면 왜인지 적는다

## 검증 절차

1. 검증 세션이 위 경우와 앞 step의 깨뜨리기를 다시 돌린다
2. 결과는 검증 세션이 `phases/doctor-script/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 새 테스트 파일 금지
- 화면 배치와 §9의 기준 글은 바꾸지 않는다. CI의 여러 줄 `run`과 앞 점수 기록이 깨졌을 때의 처리는 후속이라 고치지 않는다
