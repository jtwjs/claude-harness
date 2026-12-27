---
paths: ["src/**/*.tsx", "vite.config.*", "package.json"]
checked: 2026-12-20
---

# 번들 규칙

- **[bundle-lazy-heavy]** 무거운 라이브러리(차트 · 에디터 · 지도 · 코드 하이라이터)는 정적 import 하지 않고, 쓰는 컴포넌트를 `React.lazy` + `Suspense`로 따로 부른다. 안 그러면 카드 하나 때문에 첫 화면의 번들이 두 배 가까이 커진다
- **[bundle-check-chunks]** 의존성을 더한 PR은 `build` 출력의 청크 크기를 전후로 본다. 경고가 새로 뜨면 나눠 부르는 것부터 한다
- **[bundle-keep-limit]** 경고 한도(`build.chunkSizeWarningLimit`)를 올려 경고를 끄지 않는다. 한도가 신호다

라우트 단위로 나누는 것은 화면이 늘어난 뒤에 한다. 무거운 것 하나를 먼저 떼는 쪽이 크게 준다.
