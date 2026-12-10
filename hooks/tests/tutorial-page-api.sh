# 튜토리얼 연관 페이지 찾기 스크립트 page_api.py — 이름 단위로 따라가기(ADR-050 D3). test.sh 가 source 한다.
# 「필요한 테스트」 (바) 실제로 겪은 문제: 같은 파일의 다른 내보내기까지 잡힘(AC-1) · 문자열 · 주석 속 이름을 따라감(AC-2)
# (라) 레포 밖(세컨드브레인일 수 있음)을 읽지 않음(AC-4) + 정상 하나(AC-3). 견본 레포는 모두 임시 폴더에 만든다.
printf '\n[tutorial-page-api] 연관 페이지 찾기 — 이름 단위 · 문자열 속 이름 · 레포 밖 막기\n'
_pa_py="$PLUGIN/skills/tutorial/scripts/page_api.py"
_pa_d="$(cd "$TMP" && pwd -P)/_pa_"
rm -rf "$_pa_d"; mkdir -p "$_pa_d"

_pa_w() { # $1 파일 경로 · stdin 내용 → 파일(폴더는 만든다)
  mkdir -p "$(dirname "$1")"; cat > "$1"
}
_pa_run() { # $1 레포 루트 · 나머지는 스크립트 인자 → _pa_out · _pa_err · _pa_rc
  local r="$1"; shift
  _pa_out="$(python3 "$_pa_py" "$r" "$@" 2>"$_pa_d/err")"; _pa_rc=$?
  _pa_err="$(cat "$_pa_d/err")"
}
_pa_q() { # $1 파이썬 식(d = 출력 JSON) → 식의 값을 출력. JSON 이 깨졌으면 「JSON 아님」
  printf '%s' "$_pa_out" | python3 -c '
import json, sys
try:
    d = json.load(sys.stdin)
except ValueError:
    print("JSON 아님"); sys.exit(0)
page = lambda p: next((x for x in d.get("pages", []) if x.get("page") == p), {})
names = lambda p: sorted(a.get("name") for a in page(p).get("apis", []))
print(eval(sys.argv[1]))
' "$1"
}

# ── AC-1 같은 파일의 다른 내보내기는 따라가지 않는다 ──
_pa_r="$_pa_d/r1"
_pa_w "$_pa_r/src/api.ts" <<'EOF'
export function getA() { return fetch('/a'); }
export function getB() { return fetch('/b'); }
EOF
_pa_w "$_pa_r/src/hooks.ts" <<'EOF'
import { getA, getB } from './api';
export function useA() { return getA(); }
export function useB() { return getB(); }
EOF
_pa_w "$_pa_r/src/pages/one.tsx" <<'EOF'
import { useA } from '../hooks';
export default function One() {
  useA();
  return <div />;
}
EOF
_pa_run "$_pa_r" src/pages/one.tsx
_pa_got="$(_pa_q 'names("src/pages/one.tsx")')"
if [ "$_pa_rc" = 0 ] && [ "$_pa_got" = "['getA']" ]; then
  ok "page_api_same_file_other_export_not_followed — 훅 둘이 든 파일에서 쓴 훅의 API 하나만"
else bad "page_api_same_file_other_export_not_followed" "rc=$_pa_rc apis=$_pa_got err=[$_pa_err]"; fi

# ── AC-2 주석 · 문자열 속 이름은 따라가지 않는다 ──
_pa_r="$_pa_d/r2"
_pa_w "$_pa_r/src/api.ts" <<'EOF'
export function getA() { return fetch('/a'); }
export function getB() { return fetch('/b'); }
export function getC() { return fetch('/c'); }
EOF
_pa_w "$_pa_r/src/Card.tsx" <<'EOF'
import { getC } from './api';
export function Card() { getC(); return null; }
EOF
_pa_w "$_pa_r/src/hooks.ts" <<'EOF'
import { getA, getB } from './api';
import { Card } from './Card';
function useB() { return getB(); }
export function useA(ready: boolean) {
  // useB 와 Card 는 여기서 쓰지 않는다
  /* useB() 를 부르던 옛 코드 */
  if (!ready) throw new Error("Card 밖에서 useB 를 부르지 마세요");
  const label = `Card · useB`;
  return getA();
}
export { Card };
EOF
_pa_w "$_pa_r/src/pages/two.tsx" <<'EOF'
import { useA } from '../hooks';
export default function Two() {
  useA(true);
  return null;
}
EOF
_pa_run "$_pa_r" src/pages/two.tsx
_pa_got="$(_pa_q 'names("src/pages/two.tsx")')"
if [ "$_pa_rc" = 0 ] && [ "$_pa_got" = "['getA']" ]; then
  ok "page_api_string_comment_names_ignored — 주석 · 문자열 · 템플릿 글자 속 이름을 따라가지 않는다"
else bad "page_api_string_comment_names_ignored" "rc=$_pa_rc apis=$_pa_got err=[$_pa_err]"; fi

# ── AC-3 정상: 별칭 · 배럴 · import * as · 클라이언트 인스턴스 · 8할 API · getLayout · 연관 ──
_pa_r="$_pa_d/r3"
_pa_w "$_pa_r/tsconfig.json" <<'EOF'
{
  // 별칭
  "compilerOptions": {
    "baseUrl": ".",
    "paths": { "@/*": ["src/*"], },
  },
}
EOF
_pa_w "$_pa_r/src/shared/client.ts" <<'EOF'
import axios from 'axios';
export const http = axios.create({ baseURL: '/api' });
EOF
_pa_w "$_pa_r/src/shared/api/me.ts" <<'EOF'
import { http } from '../client';
export const getMe = () => http.get('/me');
EOF
_pa_w "$_pa_r/src/shared/api/board.ts" <<'EOF'
import { http } from '../client';
export async function getBoard(id: string) {
  return http.get(`/board/${id}`);
}
EOF
_pa_w "$_pa_r/src/shared/api/stats.ts" <<'EOF'
export function getStats() { return fetch('/stats'); }
EOF
_pa_w "$_pa_r/src/shared/api/menu.ts" <<'EOF'
export function getMenu() { return fetch('/menu'); }
EOF
_pa_w "$_pa_r/src/shared/api/index.ts" <<'EOF'
export * from './me';
export { getBoard } from './board';
EOF
_pa_w "$_pa_r/src/features/useMe.ts" <<'EOF'
import { getMe } from '@/shared/api';
export function useMe() { return getMe(); }
EOF
_pa_w "$_pa_r/src/layouts/Shell.tsx" <<'EOF'
import { getMenu } from '@/shared/api/menu';
export function Shell({ children }) { getMenu(); return children; }
EOF
_pa_w "$_pa_r/src/pages/p1.tsx" <<'EOF'
import { useMe } from '@/features/useMe';
import { getBoard } from '@/shared/api';
export default function P1() {
  useMe();
  getBoard('1');
  return null;
}
EOF
_pa_w "$_pa_r/src/pages/p2.tsx" <<'EOF'
import * as api from '@/shared/api';
import { useMe } from '@/features/useMe';
export default function P2() {
  useMe();
  api.getBoard('2');
  return null;
}
EOF
_pa_w "$_pa_r/src/pages/p3.tsx" <<'EOF'
import { useMe } from '@/features/useMe';
import { Shell } from '@/layouts/Shell';
import { getStats } from '@/shared/api/stats';
function P3() {
  useMe();
  getStats();
  return null;
}
P3.getLayout = (page) => <Shell>{page}</Shell>;
export default P3;
EOF
for _pa_n in p4 p5; do
  _pa_w "$_pa_r/src/pages/$_pa_n.tsx" <<'EOF'
import { useMe } from '@/features/useMe';
export default function Page() { useMe(); return null; }
EOF
done
_pa_run "$_pa_r" src/pages/p1.tsx src/pages/p2.tsx src/pages/p3.tsx src/pages/p4.tsx src/pages/p5.tsx
_pa_got="$(_pa_q '[
  names("src/pages/p1.tsx"), names("src/pages/p2.tsx"), names("src/pages/p3.tsx"),
  [a["line"] for a in page("src/pages/p1.tsx")["apis"]],
  [a["line"] for a in page("src/pages/p2.tsx")["apis"]],
  [(r["page"], r["apis"]) for r in page("src/pages/p1.tsx")["related"]],
  [(r["page"], r["apis"]) for r in page("src/pages/p3.tsx")["related"]],
  [(c["name"], c["pages"]) for c in d["common"]],
]')"
_pa_want="[['getBoard'], ['getBoard'], ['getStats'], ['src/pages/p1.tsx:5'], ['src/pages/p2.tsx:5'], [('src/pages/p2.tsx', ['getBoard'])], [], [('getMe', 5)]]"
if [ "$_pa_rc" = 0 ] && [ "$_pa_got" = "$_pa_want" ]; then
  ok "page_api_alias_barrel_namespace_common_layout — 별칭 · 배럴 · import * as 로 API를 찾고, 8할 API는 common, getLayout 안 API는 뺀다"
else bad "page_api_alias_barrel_namespace_common_layout" "rc=$_pa_rc got=$_pa_got want=$_pa_want err=[$_pa_err]"; fi

# ── AC-4 레포 밖을 가리키는 링크 · 별칭은 읽지 않는다 · 출력에 절대 경로 없음 ──
_pa_r="$_pa_d/r4"
_pa_w "$_pa_d/outside/secret.ts" <<'EOF'
export function useSecret() { return fetch('/secret'); }
EOF
_pa_w "$_pa_r/tsconfig.json" <<'EOF'
{ "compilerOptions": { "baseUrl": ".", "paths": { "~out/*": ["../outside/*"] } } }
EOF
mkdir -p "$_pa_r/src/pages"
ln -s "$_pa_d/outside/secret.ts" "$_pa_r/src/link.ts"
_pa_w "$_pa_r/src/pages/p.tsx" <<'EOF'
import { useSecret } from '../link';
import { useSecret as useOut } from '~out/secret';
export default function P() {
  useSecret();
  useOut();
  return null;
}
EOF
_pa_run "$_pa_r" src/pages/p.tsx
_pa_got="$(_pa_q '[names("src/pages/p.tsx"), any("../link" in u for u in d["unresolved"]), any("~out/secret" in u for u in d["unresolved"])]')"
_pa_abs=0
case "$_pa_out" in *"$_pa_d"*) _pa_abs=1 ;; esac
if [ "$_pa_rc" = 0 ] && [ "$_pa_got" = "[[], True, True]" ] && [ "$_pa_abs" = 0 ]; then
  ok "page_api_outside_root_not_read — 레포 밖 링크 · 별칭은 따라가지 않고 unresolved 에 낸다, 절대 경로 없음"
else bad "page_api_outside_root_not_read" "rc=$_pa_rc got=$_pa_got abs=$_pa_abs err=[$_pa_err]"; fi

# ── 감싸기 층(실제 환경 사전 확인에서 겪음): 인스턴스 생성 함수 → 공용 get/post → API 모듈 ──
# 주소를 글자 그대로 넘기는 호출이 있는 정의가 API 함수다. 주소가 변수뿐이면 감싸기로 보고, 그래도 안으로는 따라간다
_pa_r="$_pa_d/r5"
_pa_w "$_pa_r/src/shared/axios.ts" <<'EOF'
import axios from 'axios';
const BASE = process.env.API;
const createInstance = (baseURL: string) => {
  const instance = axios.create({ baseURL });
  return instance;
};
export const http = createInstance(BASE);
EOF
_pa_w "$_pa_r/src/shared/requests.ts" <<'EOF'
import { http } from './axios';
export const get = async <T>(url: string) => http.get<T>(url);
export const post = async <T, B = undefined>(url: string, body?: B) => http.post<T>(url, body);
EOF
_pa_w "$_pa_r/src/shared/apis/users.ts" <<'EOF'
import { get, post } from '../requests';
export const fetchMe = async () => {
  const res = await get<{ id: string }>('/users/me');
  return res;
};
export const updateMe = (body: unknown) => post<{ id: string }, unknown>(`/users/me`, body);
EOF
_pa_w "$_pa_r/src/entities/useSignIn.ts" <<'EOF'
import { updateMe } from '../shared/apis/users';
export const useSignIn = () => {
  const upload = async (putUrl: string) => {
    await fetch(putUrl, { method: 'PUT' });
  };
  return {
    mutate: async (url: string) => {
      await upload(url);
      return updateMe({});
    },
  };
};
EOF
_pa_w "$_pa_r/src/pages/a.tsx" <<'EOF'
import { fetchMe } from '../shared/apis/users';
export default function A() { fetchMe(); return null; }
EOF
_pa_w "$_pa_r/src/pages/b.tsx" <<'EOF'
import { useSignIn } from '../entities/useSignIn';
export default function B() { useSignIn(); return null; }
EOF
_pa_w "$_pa_r/src/pages/c.tsx" <<'EOF'
import { fetchMe, updateMe } from '../shared/apis/users';
export default function C() { fetchMe(); updateMe({}); return null; }
EOF
_pa_run "$_pa_r" src/pages/a.tsx src/pages/b.tsx src/pages/c.tsx
_pa_got="$(_pa_q '[
  names("src/pages/a.tsx"), names("src/pages/b.tsx"), names("src/pages/c.tsx"),
  [(r["page"], r["apis"]) for r in page("src/pages/a.tsx")["related"]],
  [(r["page"], r["apis"]) for r in page("src/pages/b.tsx")["related"]],
  [c["name"] for c in d["common"]],
]')"
_pa_want="[['fetchMe'], ['updateMe'], ['fetchMe', 'updateMe'], [('src/pages/c.tsx', ['fetchMe'])], [('src/pages/c.tsx', ['updateMe'])], []]"
if [ "$_pa_rc" = 0 ] && [ "$_pa_got" = "$_pa_want" ]; then
  ok "page_api_wrapper_layers_use_literal_url — 공용 get/post · 인스턴스 생성 함수는 API가 아니고, 주소를 글자로 넘기는 API 모듈 함수가 API다"
else bad "page_api_wrapper_layers_use_literal_url" "rc=$_pa_rc got=$_pa_got want=$_pa_want err=[$_pa_err]"; fi

# ── 반환 타입이 객체 꼴인 function(실제 환경 사전 확인에서 겪음): `function f(): { … } {` 의 본문을 반환 타입으로 잡지 않는다 ──
_pa_r="$_pa_d/r6"
_pa_w "$_pa_r/src/api.ts" <<'EOF'
export function saveName() { return fetch('/name', { method: 'POST' }); }
export function listItems() { return fetch('/items'); }
EOF
_pa_w "$_pa_r/src/hooks.ts" <<'EOF'
import { saveName, listItems } from './api';
export function useProfile(fallback: string): {
  save: () => Promise<void>
  name: string
} {
  const save = async () => {
    await saveName();
  };
  return { save, name: fallback };
}
export async function loadList(): Promise<{ items: string[] }> {
  const res = await listItems();
  return { items: [] };
}
EOF
_pa_w "$_pa_r/src/pages/x.tsx" <<'EOF'
import { useProfile } from '../hooks';
export default function X() { useProfile('a'); return null; }
EOF
_pa_w "$_pa_r/src/pages/y.tsx" <<'EOF'
import { loadList } from '../hooks';
export default function Y() { loadList(); return null; }
EOF
_pa_run "$_pa_r" src/pages/x.tsx src/pages/y.tsx
_pa_got="$(_pa_q '[names("src/pages/x.tsx"), names("src/pages/y.tsx")]')"
if [ "$_pa_rc" = 0 ] && [ "$_pa_got" = "[['saveName'], ['listItems']]" ]; then
  ok "page_api_return_type_annotation_skipped — 반환 타입 { … } · Promise<{ … }> 를 건너뛰고 본문에서 API를 찾는다"
else bad "page_api_return_type_annotation_skipped" "rc=$_pa_rc got=$_pa_got err=[$_pa_err]"; fi

# ── 새 맥락 리뷰 [c54f8d7-1] JSX 글 속 작은따옴표(Don't)를 문자열로 읽으면 괄호 짝이 깨져 뒤 정의가 사라진다 ──
_pa_r="$_pa_d/r7"
_pa_w "$_pa_r/src/api.ts" <<'EOF'
export function getA() { return fetch('/a'); }
export function getB() { return fetch('/b'); }
EOF
_pa_w "$_pa_r/src/Card.tsx" <<'EOF'
import { getA, getB } from './api';
export function Card({ items }) {
  getA();
  return <div>{items.map(i => <p key={i}>Don't {i}</p>)}</div>;
}
export function CardList() {
  getB();
  return null;
}
EOF
_pa_w "$_pa_r/src/pages/one.tsx" <<'EOF'
import { CardList } from '../Card';
export default function One() { return <CardList />; }
EOF
_pa_w "$_pa_r/src/pages/two.tsx" <<'EOF'
import { Card } from '../Card';
export default function Two() { return <Card items={[]} />; }
EOF
_pa_run "$_pa_r" src/pages/one.tsx src/pages/two.tsx
_pa_got="$(_pa_q '[names("src/pages/one.tsx"), names("src/pages/two.tsx")]')"
if [ "$_pa_rc" = 0 ] && [ "$_pa_got" = "[['getB'], ['getA']]" ]; then
  ok "page_api_jsx_apostrophe_not_string — JSX 글 속 Don't 를 문자열로 읽지 않아 뒤 정의 CardList 가 살아 있다"
else bad "page_api_jsx_apostrophe_not_string" "rc=$_pa_rc got=$_pa_got err=[$_pa_err]"; fi

# ── 새 맥락 리뷰 [c54f8d7-3] 주소를 글자로 부르는 정의가 다른 API도 부르면, 그 API도 잡아 연관을 낸다 ──
_pa_r="$_pa_d/r8"
_pa_w "$_pa_r/src/api.ts" <<'EOF'
export function getBoard() { return fetch('/board'); }
EOF
_pa_w "$_pa_r/src/hooks.ts" <<'EOF'
import { getBoard } from './api';
export function useBoard() {
  const log = () => fetch('/log', { method: 'POST' });
  return getBoard();
}
EOF
_pa_w "$_pa_r/src/pages/p.tsx" <<'EOF'
import { useBoard } from '../hooks';
export default function P() { useBoard(); return null; }
EOF
_pa_w "$_pa_r/src/pages/q.tsx" <<'EOF'
import { getBoard } from '../api';
export default function Q() { getBoard(); return null; }
EOF
_pa_w "$_pa_r/src/pages/r.tsx" <<'EOF'
export default function R() { return null; }
EOF
# 페이지 셋: 둘만이면 두 쪽이 다 부르는 getBoard 가 8할 API(common)로 빠진다
_pa_run "$_pa_r" src/pages/p.tsx src/pages/q.tsx src/pages/r.tsx
_pa_got="$(_pa_q '["getBoard" in names("src/pages/p.tsx"), [(r["page"], r["apis"]) for r in page("src/pages/p.tsx").get("related", [])]]')"
if [ "$_pa_rc" = 0 ] && [ "$_pa_got" = "[True, [('src/pages/q.tsx', ['getBoard'])]]" ]; then
  ok "page_api_api_def_inner_calls_followed — 글자 주소 호출이 있는 훅 안의 다른 API(getBoard)도 잡아 q 와 연관"
else bad "page_api_api_def_inner_calls_followed" "rc=$_pa_rc got=$_pa_got err=[$_pa_err]"; fi

# ── 새 맥락 리뷰 [c54f8d7-2] 큰 페이지(85KB)에서 시간이 제곱으로 늘지 않는다(고치기 전 32초) ──
_pa_r="$_pa_d/r9"
mkdir -p "$_pa_r/src/pages"
python3 -c '
lines = ["export default function P(props) {"]
lines += ["  const v%d = props.item%d.value.label;" % (i, i) for i in range(2000)]
lines += ["  return null;", "}"]
open("'"$_pa_r"'/src/pages/p.tsx", "w").write("\n".join(lines) + "\n")
'
_pa_t0=$SECONDS
_pa_run "$_pa_r" src/pages/p.tsx
_pa_dt=$((SECONDS - _pa_t0))
if [ "$_pa_rc" = 0 ] && [ "$_pa_dt" -le 10 ]; then
  ok "page_api_large_page_not_quadratic — 85KB 페이지가 10초 안에 끝난다(${_pa_dt}초)"
else bad "page_api_large_page_not_quadratic" "rc=$_pa_rc ${_pa_dt}초 err=[$_pa_err]"; fi

# ── 새 맥락 리뷰 🟢 AC-4 「출력에 절대 경로 없음」: 절대 경로로 가져온 곳은 글자를 옮기지 않는다 ──
_pa_r="$_pa_d/r10"
_pa_w "$_pa_r/tsconfig.json" <<'EOF'
{"compilerOptions": {"baseUrl": "."}}
EOF
_pa_w "$_pa_r/src/pages/p.tsx" <<'EOF'
import { x } from '/etc/hosts.js';
export default function P() { x(); return null; }
EOF
_pa_run "$_pa_r" src/pages/p.tsx
_pa_got="$(_pa_q 'd["unresolved"]')"
if [ "$_pa_rc" = 0 ] && [ "$_pa_got" = "['src/pages/p.tsx: (절대 경로)']" ] && ! printf '%s' "$_pa_out" | grep -q '/etc'; then
  ok "page_api_absolute_import_hidden — 절대 경로 가져오기는 unresolved 에 「(절대 경로)」로만 낸다"
else bad "page_api_absolute_import_hidden" "rc=$_pa_rc got=$_pa_got"; fi

# ── 새 맥락 리뷰 2회차 [aa8ff6e-1] 키워드 바로 뒤 문자열(case'x' · return'x')은 문자열이다 ──
_pa_r="$_pa_d/r11"
_pa_w "$_pa_r/src/api.ts" <<'EOF'
export function getFoo() { return fetch('/foo'); }
export function getBar() { return fetch('/bar'); }
EOF
_pa_w "$_pa_r/src/pages/a.tsx" <<'EOF'
import { getFoo } from '../api';
export default function A(k) { switch (k) { case'getFoo': return null; } return'getFoo'; }
EOF
_pa_w "$_pa_r/src/pages/b.tsx" <<'EOF'
import { getBar } from '../api';
export default function B(k) { switch (k) { case'a.': getBar(); const s = 'z'; } return null; }
EOF
_pa_w "$_pa_r/src/pages/c.tsx" <<'EOF'
export default function C() { return null; }
EOF
_pa_run "$_pa_r" src/pages/a.tsx src/pages/b.tsx src/pages/c.tsx
_pa_got="$(_pa_q '[names("src/pages/a.tsx"), names("src/pages/b.tsx")]')"
if [ "$_pa_rc" = 0 ] && [ "$_pa_got" = "[[], ['getBar']]" ]; then
  ok "page_api_keyword_quote_is_string — case'getFoo' · return'getFoo' 속 이름은 따라가지 않고, case'a.' 뒤 진짜 호출은 잡는다"
else bad "page_api_keyword_quote_is_string" "rc=$_pa_rc got=$_pa_got err=[$_pa_err]"; fi

# ── 새 맥락 리뷰 3회차 [a43492e-1] JSX 글 속 영어 낱말 뒤 따옴표(someone else's · do's)는 문자열이 아니다 ──
_pa_r="$_pa_d/r12"
_pa_w "$_pa_r/src/api.ts" <<'EOF'
export function getFoo() { return fetch('/foo'); }
export function getBar() { return fetch('/bar'); }
EOF
_pa_w "$_pa_r/src/X.tsx" <<'EOF'
import { getFoo } from './api';
export function X() { getFoo(); return null; }
EOF
_pa_w "$_pa_r/src/Y.tsx" <<'EOF'
import { getBar } from './api';
export function Y() { getBar(); return null; }
EOF
_pa_w "$_pa_r/src/pages/b.tsx" <<'EOF'
import { X } from '../X';
import { Y } from '../Y';
export default function B() {
  return <div><p>someone else's post <X/> isn't yours</p><p>do's <Y/> don't</p></div>;
}
EOF
_pa_w "$_pa_r/src/pages/c.tsx" <<'EOF'
export default function C() { return null; }
EOF
_pa_run "$_pa_r" src/pages/b.tsx src/pages/c.tsx
_pa_got="$(_pa_q 'names("src/pages/b.tsx")')"
if [ "$_pa_rc" = 0 ] && [ "$_pa_got" = "['getBar', 'getFoo']" ]; then
  ok "page_api_english_word_quote_not_string — JSX 글 someone else's · do's 뒤 따옴표를 문자열로 읽지 않아 X · Y 를 따라간다"
else bad "page_api_english_word_quote_not_string" "rc=$_pa_rc got=$_pa_got err=[$_pa_err]"; fi
