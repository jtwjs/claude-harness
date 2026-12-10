---
paths: ["src/**/domain/**", "src/**/*.service.ts"]
---

# 도메인 — NestJS 모양

> 공통 줄(언제 만드나 · 읽기 경로 · 서비스 껍질 · 실패 표)은 `domain.md`에 있다. 여기는 NestJS 자리만.

함수 3층 자리: 범용 계산 `shared/lib` 일반 함수 · 규칙 조립 `domain/` · 액션 서비스(provider) · 조립 컨트롤러.

## 모양 (이름은 예)

```ts
type Order = Readonly<{ id: string; status: OrderStatus; amount: number }>;

type Decision =
  | { kind: "accepted"; next: Order; events: readonly OrderEvent[] }
  | { kind: "rejected"; reason: RejectReason };

export const decide = (order: Order, command: CancelOrder, now: Date): Decision => …;  // 순수
```

- `domain/`은 `@nestjs/*` · ORM을 import 하지 않는다. 순수 함수에 `@Injectable`을 붙이지 않는다(DI 대상이 아니다)
- 막는 lint 조각(`eslint.config.*`):
  ```js
  { files: ["src/**/domain/**/*.ts"], rules: { "no-restricted-imports": ["error", { patterns: ["@nestjs/*", "typeorm", "@prisma/*", "mongoose"] }] } }
  ```
  ⚠️ 미실측 — 쓰는 레포가 생기면 그 ORM 이름으로 고친다

## 실패

`rejected` 값 → 컨트롤러가 `switch (decision.kind)`로 4xx(`never` 검사로 빠짐을 막는다). 할 수 있는 게 없는 고장은 예외 → Nest 예외 필터.

## 안 하는 것

fp-ts · Either 라이브러리.
