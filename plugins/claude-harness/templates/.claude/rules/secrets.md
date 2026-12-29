---
paths: ["**/*.kt", "**/*.kts", "**/*.ts", "**/*.tsx", "**/*.js", "**/*.jsx", "**/*.mjs", "**/*.py", "src/**", "app/**", "**/resources/application*.yml", "**/resources/application*.yaml", "**/db/migration/**", "**/migrations/**", "**/.env*", "next.config.*"]
checked: 2026-12-20
---

# 비밀값 · 개인정보

- **[secret-no-log]** 비밀값 · 토큰 · 개인정보를 로그에 찍지 않는다. 필터 · 컨트롤러 · 에러 처리에서도 같다. 로그는 지우기 어렵고 여러 사람이 본다
- **[secret-env-only]** 비밀값을 코드나 설정 파일에 쓰지 않고 환경 변수로만 받는다. 한 번 커밋하면 지워도 git 기록에 남는다
- **[secret-public-env]** 브라우저로 나가는 환경 변수(`NEXT_PUBLIC_` · `VITE_`로 시작하는 것)에 비밀값을 넣지 않는다. 빌드할 때 브라우저 코드에 그대로 들어간다
- **[secret-env-files]** 환경 파일을 쓰면 `.env.example`은 커밋하고, 값이 든 `.env` · `.env.local`은 커밋하지 않는다. 필요한 변수 이름은 예시 파일로 알린다
- **[secret-no-tracking-pii]** 개인정보와 토큰을 통계 도구나 오류 수집 도구로 보내지 않는다. 도구가 스스로 모으는 화면의 글 · 입력한 값 · 주소와 쿼리 문자열도 같다. 사용자는 내부 ID로 구분한다. 밖으로 나간 값은 되찾지 못한다
- **[secret-tracking-defaults]** (사람) 통계 도구나 오류 수집 도구를 붙일 때 자동 수집의 기본값을 문서로 보고, 안 보낼 것을 끄거나 가린다. 기본값이 화면의 글이나 주소를 통째로 모으는 도구가 있다
