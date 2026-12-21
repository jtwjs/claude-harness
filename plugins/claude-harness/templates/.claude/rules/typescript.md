---
paths: ["**/*.ts", "**/*.tsx"]
checked: 2026-12-20
---

# TypeScript 규칙

- **[contract-no-explicit-any]** `any`를 쓰지 않는다. `unknown`으로 받아 좁히거나 제네릭을 쓴다. 안 그러면 틀린 타입이 그 뒤로 조용히 퍼진다 (장치: eslint `@typescript-eslint/no-explicit-any` @ `**/*.{ts,tsx}`)
- **[contract-any-reason]** 피할 수 없으면 린트를 끄는 주석에 이유를 붙인다: `// eslint-disable-next-line @typescript-eslint/no-explicit-any -- <이유>`
- **[contract-validate-at-edge]** 타입은 들어오는 곳에서 확정한다. 바깥 데이터(응답 · 파싱 결과)는 `unknown`으로 받아 거기서 검증한다. 안쪽에서 여기저기 좁히면 같은 검사가 되풀이되고 빠뜨리는 곳이 생긴다 (냄새 `leaky_boundary`)
- **[contract-type-or-interface]** (권함) 구현하거나 확장하는 규격(공개 컴포넌트 `*Props` · 훅 `Options`와 `Return` · 포트)은 `interface`, 값의 모양(DTO · 유니온 · `Pick` 결과)은 `type`으로 쓴다
- **[contract-null-in-type]** (권함) 옵셔널 체이닝으로 덮지 않고, 없을 수 있는 까닭을 타입에 드러낸다. `a?.b?.c ?? 기본값`이 길게 이어지면 모델이 잘못 잡힌 신호다
