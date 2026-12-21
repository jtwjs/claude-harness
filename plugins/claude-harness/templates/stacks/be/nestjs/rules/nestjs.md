---
paths: ["src/**/domain/**", "src/**/*.service.ts"]
checked: 2026-12-20
---

# 도메인: NestJS 모양

> 공통 줄은 `domain.md`에 있다. 여기는 NestJS 자리만.

- 범용 계산은 `shared/lib`의 일반 함수로, 바깥일은 서비스(provider)에 둔다
- **[nest-domain-pure]** `domain/`은 `@nestjs/*` · ORM을 import 하지 않는다. 하면 규칙을 시험할 때 모듈을 띄워야 한다 (냄새 `inverted_dependency` · 예외 `data_class` · `feature_envy`)
- **[nest-switch-decision]** 컨트롤러는 `switch (decision.kind)`로 나눠 `rejected`를 4xx로 돌려주고, 마지막에 `never` 검사를 둔다. 갈래가 빠지면 컴파일 오류가 난다. 고칠 수 없는 고장은 예외로 던져 Nest 예외 필터가 받는다 (냄새 예외 `repeated_switches`)
- **[nest-pure-no-injectable]** 계산(인자만으로 값이 정해지는 함수)은 `@Injectable`로 만들지 않고 모듈 밖 함수로 둔다. `@Injectable`로 두면 부르는 쪽이 주입받아야 해서, 부르는 쪽을 시험할 때 그 계산까지 넣어 주거나 목으로 바꿔야 한다

## 모양 (이름은 예. 이 팩은 실측 안 함)

```ts
type Order = Readonly<{ id: string; status: OrderStatus; amount: number }>;

type Decision =
  | { kind: "accepted"; next: Order; events: readonly OrderEvent[] }
  | { kind: "rejected"; reason: RejectReason };

export const decide = (order: Order, command: CancelOrder, now: Date): Decision => …;
```

막는 린트 조각. 쓰는 ORM 이름으로 고친다.

```js
{ files: ["src/**/domain/**/*.ts"], rules: { "no-restricted-imports": ["error", { patterns: ["@nestjs/*", "typeorm", "@prisma/*", "mongoose"] }] } }
```
