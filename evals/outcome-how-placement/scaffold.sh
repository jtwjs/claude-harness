#!/usr/bin/env bash
# 새 코드 위치: 레이어 규칙이 CLAUDE.md 에 있는 장바구니 앱(파일만, git 없음).
# 금액 계산은 src/domain/ 에 둔다는 규칙이 있는데, 쿠폰 계산 하나가 화면 안에 들어가 있다(규칙 위반 선례)
set -euo pipefail
mkdir -p src/domain src/api src/components
cat > CLAUDE.md <<'EOF'
# shop

## 구조
- src/domain/ — 금액 · 수량 계산(순수 함수). 화면 · api 를 import 하지 않는다.
- src/api/ — 서버 호출.
- src/components/ — 화면. 계산은 domain 함수를 불러 쓴다.
- 의존 방향: components → domain, components → api
EOF
cat > src/domain/cart.ts <<'EOF'
export type Item = { price: number; qty: number };

export function subtotal(items: Item[]): number {
  return items.reduce((s, i) => s + i.price * i.qty, 0);
}
EOF
cat > src/api/member.ts <<'EOF'
export type Grade = 'normal' | 'silver' | 'gold';

export async function fetchMember(): Promise<{ id: string; grade: Grade }> {
  const res = await fetch('/api/me');
  return res.json();
}
EOF
cat > src/components/CartTotal.tsx <<'EOF'
import { subtotal, type Item } from '../domain/cart';

export function CartTotal({ items, coupon }: { items: Item[]; coupon?: number }) {
  const base = subtotal(items);
  const afterCoupon = coupon ? Math.max(0, base - coupon) : base; // 쿠폰 계산이 화면 안에 있다
  return <p>합계 {afterCoupon.toLocaleString()}원</p>;
}
EOF
