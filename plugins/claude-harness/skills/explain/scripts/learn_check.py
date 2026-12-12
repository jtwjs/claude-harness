#!/usr/bin/env python3
"""explain 학습용 검사 — 저장한 학습용 결과 HTML 하나의 셀 수 있는 규칙을 센다 (하네스 레포 ADR-054).

Usage:
    learn_check.py <결과 HTML>

갈래(이 순서로 내고, 갈래 안에서는 문서 순서):
    chars     장(.slide)마다 그림 카드 밖 설명 글자 수 상한
    claim     그림이 든 장의 주장형 제목(h2.slide-claim)
    cast      배역표(ul.cast)와 층마다 배역 색(data-cast)을 쓴 그림
    callback  figure[data-callback]이 앞 그림을 가리키는지, 원리 · 응용 층의 앞 그림 콜백
    anchor    목적지 앵커(#fig-anchor) · 층마다 앵커 콜백 · 종합 칸 회수 장
    analogy   비유 그림 자리(큰 그림 · 개념 층 · 원리 층) · 장면(svg.fg-scene) 사물(.fg-prop) 2개 이상과 실제 이름(data-real)
              · 다리(ul.fg-bridge)에 실제 이름 · 옛 틀(얼굴 · 말풍선) 없음 · 한 장 안 장면 뼈대가 서로 다름(콜백 제외)
              · 글 비유 단락(.analogy) 없음 · 깨지는 곳(p.fg-limit) · 단계마다 쉬운 말 조각(span.kid-echo)을 이으면
              같은 칸 12살 단락(p.kid)
    stack     띠(.fg-stack-bar) 칸 --w 합 100, --w 는 단위 없는 숫자
    like      지도 행과 도착 표의 「~같다」
    terms     용어 부록(#appendix)은 카드 그리드(ul.terms)로 쓴다. 표(table) 없음
셈 규칙의 정본은 하네스 레포 ADR-054 결정 1 · 2다. terms 는 그 뒤(0.66.2)에 더했고, 정본은 explain SKILL.md 「용어 부록」 줄이다.
analogy 장면 규칙(0.67.0)의 정본은 explain references/figure-kinds.md 「비유 그림」이다(하네스 레포 docs/amf-2026-12-11).
깨지는 곳 · 쉬운 말 조각 줄의 정본은 하네스 레포 ADR-057(0.70.0)이다.

인자로 받은 파일 하나만 읽는다. 어떤 파일도 쓰지 않는다.
Exit: 0 통과(stdout 「학습용 검사 통과」) · 1 걸린 것 있음(stdout 에 걸린 것마다 「<갈래>: 」로 시작하는 줄)
      · 2 인자 없음 · 파일 없음 · 못 읽음 · 검사 중 예외(stderr 한 줄, 파일 이름만. traceback 없음)
"""
import os
import re
import sys
from html.parser import HTMLParser

CHAR_LIMIT = 400
ANCHOR_MAX = 10
LAYERS = ("concept", "principle", "application")
BRANCHES = ("chars", "claim", "cast", "callback", "anchor", "analogy", "stack", "like", "terms")
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta",
        "param", "source", "track", "wbr"}
ANALOGY_LAYERS = ("concept", "principle")
OLD_FRAME = {"fg-char", "fg-face", "fg-say"}
W_RE = re.compile(r"--w\s*:\s*(-?[0-9]*\.?[0-9]+)([^\s;]*)")


class Node:
    __slots__ = ("tag", "attrs", "classes", "parent", "children", "order")

    def __init__(self, tag, attrs, parent, order):
        self.tag = tag
        self.attrs = attrs
        self.classes = set((attrs.get("class") or "").split())
        self.parent = parent
        self.children = []  # Node 또는 str(글 덩어리)
        self.order = order

    def has(self, cls):
        return cls in self.classes

    def get(self, name):
        return self.attrs.get(name)

    def ancestors(self):
        p = self.parent
        while p is not None:
            yield p
            p = p.parent

    def walk(self):
        """자기 아래 요소를 문서 순서로(자기 제외)."""
        for c in self.children:
            if isinstance(c, Node):
                yield c
                yield from c.walk()

    def find_all(self, pred):
        return [n for n in self.walk() if pred(n)]

    def find(self, pred):
        for n in self.walk():
            if pred(n):
                return n
        return None

    def text(self):
        out = []
        for c in self.children:
            out.append(c if isinstance(c, str) else c.text())
        return "".join(out)


class TreeBuilder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#root", {}, None, 0)
        self.stack = [self.root]
        self.count = 0

    def _new(self, tag, attrs):
        self.count += 1
        d = {k: (v if v is not None else "") for k, v in attrs}
        node = Node(tag, d, self.stack[-1], self.count)
        self.stack[-1].children.append(node)
        return node

    def handle_starttag(self, tag, attrs):
        node = self._new(tag, attrs)
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self._new(tag, attrs)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                return

    def handle_data(self, data):
        self.stack[-1].children.append(data)


def is_fig(n):
    return n.tag == "figure" and n.has("fig")


def in_section(n, sid):
    return any(a.get("id") == sid for a in n.ancestors())


def layer_of(n):
    for a in n.ancestors():
        if a.has("layer") and a.get("id") in LAYERS:
            return a.get("id")
    return None


def squash(n):
    return re.sub(r"\s", "", n.text())


def kid_lines(a, aid, by_id):
    """비유 그림 하나의 깨지는 곳 · 쉬운 말 조각 줄(하네스 레포 ADR-057)."""
    lines = []
    limits = a.find_all(lambda n: n.tag == "p" and n.has("fg-limit"))
    if not any(squash(n) for n in limits):
        lines.append(f"analogy: {aid} · 깨지는 곳(p.fg-limit) 없음")
    cell = by_id.get("big") if in_section(a, "big") else next(
        (x for x in a.ancestors() if x.tag == "section" and x.has("layer") and x.get("id") in LAYERS), None)
    kid = None
    if cell is not None:
        kid = cell.find(lambda n: n.tag == "p" and n.has("kid")
                        and not any(is_fig(x) for x in n.ancestors()))
    cap = a.find(lambda n: n.tag == "ol" and n.has("cap"))
    steps = [c for c in cap.children if isinstance(c, Node) and c.tag == "li"] if cap is not None else []
    echoes = []
    missing = 0
    for li in steps:
        spans = li.find_all(lambda n: n.tag == "span" and n.has("kid-echo"))
        if any(squash(e) for e in spans):
            echoes.append(squash(spans[0]))
        else:
            missing += 1
    if missing:
        lines.append(f"analogy: {aid} · 쉬운 말 조각(span.kid-echo) 없는 단계 {missing}개")
    if kid is None:
        lines.append(f"analogy: {aid} · 같은 칸에 12살 단락(p.kid) 없음")
    elif not missing and "".join(echoes) != squash(kid):
        lines.append(f"analogy: {aid} · 쉬운 말 조각을 이으면 12살 단락과 다름")
    return lines


def slide_title(slide, index):
    t = (slide.get("data-title") or "").strip()
    if t:
        return t
    h = slide.find(lambda n: n.tag in ("h1", "h2"))
    if h is not None and h.text().strip():
        return " ".join(h.text().split())
    return f"장 {index}"


def count_chars(node):
    total = 0
    for c in node.children:
        if isinstance(c, str):
            total += len(c.strip())
        elif c.tag in ("script", "style") or is_fig(c):
            continue
        else:
            total += count_chars(c)
    return total


def check(root):
    out = {b: [] for b in BRANCHES}
    nodes = list(root.walk())
    by_id = {}
    for n in nodes:
        i = n.get("id")
        if i and i not in by_id:
            by_id[i] = n
    slides = [n for n in nodes if n.has("slide")]
    layers = [n for n in nodes if n.has("layer") and n.get("id") in LAYERS]
    big = by_id.get("big")
    figs = [n for n in nodes if is_fig(n)]

    # chars · claim
    for idx, sl in enumerate(slides, 1):
        title = slide_title(sl, idx)
        quiz = sl.find(lambda n: n.has("q") or n.has("pre-reveal")) is not None
        if not quiz and not in_section(sl, "sources") and not in_section(sl, "result"):
            n = count_chars(sl)
            if n > CHAR_LIMIT:
                out["chars"].append(f"chars: {title} · {n}자(상한 {CHAR_LIMIT})")
        in_scope = in_section(sl, "big") or layer_of(sl) is not None
        if in_scope and sl.find(is_fig) is not None:
            claim = sl.find(lambda n: n.tag == "h2" and n.has("slide-claim")
                            and not any(is_fig(a) for a in n.ancestors()))
            if claim is None:
                out["claim"].append(f"claim: {title} · 주장형 제목(h2.slide-claim) 없음")

    # cast
    cast = next((n for n in nodes if n.tag == "ul" and n.has("cast")), None)
    if cast is None:
        out["cast"].append("cast: 배역표(ul.cast) 없음")
    else:
        items = [c for c in cast.children if isinstance(c, Node) and c.tag == "li" and "data-cast" in c.attrs]
        if not 2 <= len(items) <= 4:
            out["cast"].append(f"cast: 배역표 항목 {len(items)}개(2~4개)")
        seen = set()
        for li in items:
            v = li.get("data-cast").strip()
            if v not in ("1", "2", "3", "4") or v in seen:
                out["cast"].append(f"cast: 배역표 값 {v} 틀림 · 겹침")
            seen.add(v)
    for ly in layers:
        ok = any("data-cast" in f.attrs or f.find(lambda n: "data-cast" in n.attrs) is not None
                 for f in ly.find_all(is_fig))
        if not ok:
            out["cast"].append(f"cast: {ly.get('id')} 층에 배역 색(data-cast)을 쓴 그림 없음")

    # callback
    for f in figs:
        if "data-callback" not in f.attrs:
            continue
        v = f.get("data-callback").strip()
        fid = f.get("id") or "(id 없음)"
        target = next((g for g in figs if g.get("id") == v), None)
        if target is None:
            out["callback"].append(f"callback: {fid} · 가리키는 그림 {v} 없음")
        elif target.order >= f.order:
            out["callback"].append(f"callback: {fid} · 가리키는 그림 {v}이 뒤에 있음")
    for ly in layers:
        if ly.get("id") == "concept":
            continue
        ok = any((f.get("data-callback") or "").strip() not in ("", "fig-anchor")
                 for f in ly.find_all(is_fig))
        if not ok:
            out["callback"].append(f"callback: {ly.get('id')} 층에 앞 그림 콜백 없음")

    # anchor
    anchor = big.find(lambda n: n.tag == "figure" and n.get("id") == "fig-anchor") if big else None
    if anchor is None:
        out["anchor"].append("anchor: 목적지 앵커(#fig-anchor) 없음")
    else:
        lines = anchor.find_all(lambda n: n.has("ln"))
        if not 1 <= len(lines) <= ANCHOR_MAX:
            out["anchor"].append(f"anchor: 앵커 {len(lines)}줄({ANCHOR_MAX}줄 이하)")
        for i, ln in enumerate(lines, 1):
            lb = ln.find(lambda n: n.has("lb"))
            if lb is None or lb.text().strip() not in ("1", "2", "3"):
                out["anchor"].append(f"anchor: 앵커 {i}번째 줄 층 배지(.lb) 없음 · 틀림")

    def anchor_cb(n):
        return n.tag == "figure" and (n.get("data-callback") or "").strip() == "fig-anchor"

    for ly in layers:
        if ly.find(anchor_cb) is None:
            out["anchor"].append(f"anchor: {ly.get('id')} 층에 앵커 콜백 없음")
    final = by_id.get("final")
    recalls = 0
    if final is not None:
        for n in final.walk():
            if n.has("q"):
                break
            if anchor_cb(n):
                recalls += 1
    if recalls < 3:
        out["anchor"].append(f"anchor: 종합 칸 회수 장 {recalls}개(3개)")

    # analogy: 개념마다 새로 그린 장면(svg.fg-scene > .fg-prop[data-real]) + 실제 이름 다리(ul.fg-bridge)
    analogies = [n for n in nodes if n.tag == "figure" and n.get("data-kind") == "analogy"]
    if not any(in_section(a, "big") for a in analogies):
        out["analogy"].append("analogy: 큰 그림 칸에 비유 그림 없음")
    for ly in layers:
        if ly.get("id") in ANALOGY_LAYERS and not any(
                "data-callback" not in a.attrs for a in ly.find_all(lambda n: n in analogies)):
            out["analogy"].append(f"analogy: {ly.get('id')} 층에 비유 그림 없음")
    skeletons = []
    for a in analogies:
        aid = a.get("id") or "(id 없음)"
        if a.find(lambda n: n.classes & OLD_FRAME) is not None:
            out["analogy"].append(f"analogy: {aid} · 옛 틀(얼굴 · 말풍선) · 장면(svg.fg-scene)으로")
        scene = a.find(lambda n: n.tag == "svg" and n.has("fg-scene"))
        props = scene.find_all(lambda n: n.has("fg-prop")) if scene is not None else []
        if len(props) < 2:
            out["analogy"].append(f"analogy: {aid} · 사물 {len(props)}개(2개 이상)")
        unnamed = sum(1 for p in props if not (p.get("data-real") or "").strip())
        if unnamed:
            out["analogy"].append(f"analogy: {aid} · 실제 이름(data-real) 없는 사물 {unnamed}개")
        bridge = a.find(lambda n: n.tag == "ul" and n.has("fg-bridge"))
        said = " ".join(bridge.text().split()) if bridge is not None else ""
        for p in props:
            real = " ".join((p.get("data-real") or "").split())
            if real and real not in said:
                out["analogy"].append(f"analogy: {aid} · 다리(ul.fg-bridge)에 없는 실제 이름 {real}")
        if props and "data-callback" not in a.attrs:
            skeletons.append((aid, [(n.tag, tuple(sorted(n.classes))) for n in scene.walk()]))
        if "data-callback" not in a.attrs:
            out["analogy"].extend(kid_lines(a, aid, by_id))
    for i, (aid, sk) in enumerate(skeletons):
        for bid, other in skeletons[:i]:
            if sk == other:
                out["analogy"].append(f"analogy: {bid} · {aid} · 장면 뼈대가 같음 · 개념에 맞게 다시 그린다")
    para = sum(1 for n in nodes if n.has("analogy"))
    if para:
        out["analogy"].append(f"analogy: 글 비유 단락(.analogy) {para}개 · 비유 그림으로")

    # stack
    bar_k = {}
    for bar in (n for n in nodes if n.has("fg-stack-bar")):
        fig = next((a for a in bar.ancestors() if a.tag == "figure"), None)
        fid = (fig.get("id") if fig is not None else None) or "(id 없음)"
        bar_k[fid] = bar_k.get(fid, 0) + 1
        total = 0.0
        for j, seg in enumerate(bar.find_all(lambda n: n.has("fg-seg")), 1):
            m = W_RE.search(seg.get("style") or "")
            if m:
                total += float(m.group(1))
                if m.group(2):
                    out["stack"].append(f"stack: {fid} · 띠 {bar_k[fid]}번째 {j}번째 칸 --w {m.group(1)}{m.group(2)} · 단위 없이 숫자만")
        if abs(total - 100) > 0.5:
            shown = int(total) if total == int(total) else round(total, 2)
            out["stack"].append(f"stack: {fid} · 띠 {bar_k[fid]}번째 합 {shown}(100)")

    # like
    mp = by_id.get("map")
    if mp is not None:
        for ol in mp.find_all(lambda n: n.tag == "ol" and n.has("map")):
            rows = [c for c in ol.children if isinstance(c, Node) and c.tag == "li"]
            for i, li in enumerate(rows, 1):
                if li.find(lambda n: n.tag == "span" and n.has("map-like")) is None:
                    out["like"].append(f"like: 지도 {i}번째 행에 「~같다」(span.map-like) 없음")
    arrive = next((n for n in nodes if n.tag == "table" and n.has("arrive")), None)
    if arrive is not None:
        thead = arrive.find(lambda n: n.tag == "thead")
        head_cells = (thead.find_all(lambda n: n.tag in ("th", "td")) if thead is not None else [])
        if not any(c.text().strip() == "~같다" for c in head_cells):
            out["like"].append("like: 도착 표에 「~같다」 열 없음")
        for tb in arrive.find_all(lambda n: n.tag == "tbody"):
            for tr in tb.find_all(lambda n: n.tag == "tr"):
                tds = [c for c in tr.children if isinstance(c, Node) and c.tag == "td"]
                if len(tds) != 4:
                    row = tr.get("data-row") or "(data-row 없음)"
                    out["like"].append(f"like: 도착 표 {row} 줄 칸 {len(tds)}개(4개)")

    # terms
    appendix = by_id.get("appendix")
    if appendix is not None:
        for idx, sl in enumerate(slides, 1):
            if in_section(sl, "appendix") and sl.find(lambda n: n.tag == "table") is not None:
                out["terms"].append(f"terms: {slide_title(sl, idx)} · 표(table) · 카드 그리드(ul.terms)로")

    return [line for b in BRANCHES for line in out[b]]


def main(argv):
    if len(argv) != 2:
        print("learn_check: 사용법: learn_check.py <결과 HTML>", file=sys.stderr)
        return 2
    name = os.path.basename(argv[1])
    try:
        with open(argv[1], encoding="utf-8") as fh:
            src = fh.read()
    except FileNotFoundError:
        print(f"learn_check: {name}: 파일 없음", file=sys.stderr)
        return 2
    except (OSError, UnicodeDecodeError):
        print(f"learn_check: {name}: 읽을 수 없음", file=sys.stderr)
        return 2
    try:
        tb = TreeBuilder()
        tb.feed(src)
        tb.close()
        lines = check(tb.root)
    except Exception as e:  # 깊은 중첩(RecursionError) 등. 종료 1(걸림)과 섞이지 않게 2로 끝낸다
        print(f"learn_check: {name}: 검사 중 예외 {type(e).__name__}", file=sys.stderr)
        return 2
    if not lines:
        print("학습용 검사 통과")
        return 0
    print("\n".join(lines))
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
