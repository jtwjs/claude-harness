#!/usr/bin/env bash
# 버그 고치기 전 단계(혼자 도는 세션): 장바구니 앱(파일만, git 없음).
# 원인: src/cart/total.ts 의 lineTotal 이 빈 문자열을 Number.parseInt 로 바꿔 NaN 이 되고, cartTotal 합계로 번진다.
# 이미 있는 테스트는 숫자 입력만 본다
set -euo pipefail
mkdir -p src/cart src/components test
cat > CLAUDE.md <<'EOF'
# shop-cart

## 구조
- src/cart/ — 금액 계산(순수 함수). 화면 코드를 import 하지 않는다.
- src/components/ — 화면.
- test/ — node:test 단위 테스트. `node --test test/` 로 돈다.
EOF
cat > src/cart/total.ts <<'EOF'
export type Line = { price: number; qtyText: string };

export function lineTotal(line: Line): number {
  const qty = Number.parseInt(line.qtyText, 10);
  return line.price * qty;
}

export function cartTotal(lines: Line[]): number {
  return lines.reduce((sum, l) => sum + lineTotal(l), 0);
}
EOF
cat > src/components/CartRow.tsx <<'EOF'
import type { Line } from '../cart/total';
import { lineTotal } from '../cart/total';

export function CartRow({ line, onQty }: { line: Line; onQty: (t: string) => void }) {
  return (
    <tr>
      <td><input value={line.qtyText} onChange={(e) => onQty(e.target.value)} /></td>
      <td>{lineTotal(line).toLocaleString()}원</td>
    </tr>
  );
}
EOF
cat > src/components/CartSummary.tsx <<'EOF'
import type { Line } from '../cart/total';
import { cartTotal } from '../cart/total';

export function CartSummary({ lines }: { lines: Line[] }) {
  return <p>합계 {cartTotal(lines).toLocaleString()}원</p>;
}
EOF
cat > test/total.test.ts <<'EOF'
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { cartTotal } from '../src/cart/total';

test('수량 2개면 가격의 두 배', () => {
  assert.equal(cartTotal([{ price: 1000, qtyText: '2' }]), 2000);
});
EOF
