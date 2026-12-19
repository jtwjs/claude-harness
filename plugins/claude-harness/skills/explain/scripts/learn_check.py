#!/usr/bin/env python3
"""explain 학습용 검사 — 저장한 학습용 결과 HTML 하나의 셀 수 있는 규칙을 센다 (하네스 레포 ADR-054).

Usage:
    learn_check.py <결과 HTML> [--topics <주제 목록 파일>]

꼴 두 개: <body data-form="weekly"> 면 주간 복습 꼴(--topics 가 꼭 있어야 한다), 없으면 학습용 꼴(--topics 를 주면 사용법 오류).
주간 꼴은 학습용 갈래 대신 chars · title · topics · core · quiz · figs · order 를 이 순서로 돈다. 주간 chars 는 이번 주 표(section#table) 장을 세지 않는다.
주간 꼴 셈 규칙의 정본은 이 주석과 check_weekly 이고, 목록 파일 꼴의 정본은 explain SKILL.md 「주간 복습」 1번과 load_topics 다.

주간 꼴 갈래(chars · title 은 아래 학습용 갈래와 같다):
    chars     이번 주 표 장을 세지 않는 이유: 표 길이는 목록의 주제 수와 이름으로 정해져 채우는 쪽이 줄일 수 없다
    topics    목록 주제마다 머리 표(table.wk-table) 칸(a.wk-t[data-topic]) 1개 · 카드(.slide.wk-card[data-topic]) 1개.
              카드는 그 주제 갈래의 section.wk-area[data-area] 안. 칸 링크는 그 카드 id. 목록에 없는 칸 · 카드도 걸린다
    core      카드마다 비지 않은 p.wk-core 1~2개 · p.wk-confused 0~1개. 목록에 after 가 있으면 그 원문이 p.wk-core 하나에 든다
    quiz      목록 주제마다 문항(.q[data-topic]) 2개. 문항마다 data-layer = 그 주제 갈래 · 보기(button[data-opt]) 4개
              · data-answer 있음 · 떠올려 쓰기(data-kind=recall) 아님
    figs      카드마다 그림 0~1장, 비유 그림(data-kind=analogy) 없음
    order     머리 표 → 카드 전부 → 문항 전부. 끝 입력칸(textarea.reflect-in) 없음
주제 이름 · 후 줄은 NFC로 맞추고 공백을 하나로 줄여 견준다.

학습용 갈래(이 순서로 내고, 갈래 안에서는 문서 순서):
    title     탭 제목(<title>)이 비었거나 「채움」 글이 남음. <title> 요소가 없으면 보지 않는다
    chars     장(.slide)마다 그림 카드 밖 설명 글자 수 상한
    claim     그림이 든 장의 주장형 제목(h2.slide-claim)
    cast      배역표(ul.cast)와 층마다 배역 색(data-cast)을 쓴 그림
    callback  figure[data-callback]이 앞 그림을 가리키는지, 원리 · 응용 층의 앞 그림 콜백
    anchor    목적지 앵커(#fig-anchor) · 층마다 앵커 콜백 · 종합 칸 회수 장
    trace     실물 단계 그림(figure[data-kind=trace], 콜백 제외) 자리(큰 그림 · 개념 층 · 원리 층)와 꼴:
              영역 상자(.tr-zone) 2개 이상 · 상자마다 이름(data-zone = .tr-zone-k 글) · 줄(.code .ln) 2개 이상
              · data-steps 2 이상 · 단계마다 켜진 줄(.ln[data-hl]) · 단계로 켜지는 값(.tr-zone .tr-tok[data-on])
    analogy   비유 그림은 선택이다. 콜백 아닌 비유마다 이유 표시(data-why = scale · invisible · asked)
              · 돕는 실물 그림(data-for → 앞에 있는 trace 그림) · 깨지는 곳(p.fg-limit)
              · 장면(svg.fg-scene) 사물(.fg-prop) 2개 이상과 실제 이름(data-real) · 다리(ul.fg-bridge)에 실제 이름
              · 옛 틀(얼굴 · 말풍선) 없음 · 한 장 안 장면 뼈대가 서로 다름 · 글 비유 단락(.analogy) 없음
    stack     띠(.fg-stack-bar) 칸 --w 합 100, --w 는 단위 없는 숫자
    like      지도 행의 「장면:」(span.map-like)과 도착 표의 「한 장면」 열
    reflect   끝 입력칸(textarea.reflect-in[data-layer])마다 같은 층의 주제 질문(ul.reflect-ask) · 글 있는 질문 2~3개 · 「채움」 글 없음
    terms     용어 부록(#appendix)은 카드 그리드(ul.terms)로 쓴다. 표(table) 없음
셈 규칙의 정본은 하네스 레포 ADR-054 결정 1 · 2다. terms 는 그 뒤(0.66.2)에 더했고, 정본은 explain SKILL.md 「용어 부록」 줄이다.
analogy 장면 규칙(0.67.0)의 정본은 explain references/figure-kinds.md 「비유 그림」이다.
깨지는 곳 줄의 정본은 하네스 레포 ADR-057(0.70.0)이다. 그 ADR의 쉬운 말 조각 줄은 하네스 레포 ADR-059가 지웠다.
실물 단계 그림 · 비유 이유 표시 · 짝 · 한 장면은 하네스 레포 ADR-059(0.72.0)다. 끝 입력칸 주제 질문(reflect)은 하네스 레포 ADR-059 결정 9다.

인자로 받은 파일(HTML · 목록 파일)만 읽는다. 어떤 파일도 쓰지 않는다.
Exit: 0 통과(stdout 「학습용 검사 통과」) · 1 걸린 것 있음(stdout 에 걸린 것마다 「<갈래>: 」로 시작하는 줄)
      · 2 인자 없음 · 파일 없음 · 못 읽음 · 검사 중 예외 · 꼴과 --topics 가 안 맞음 · 목록 파일 오류
        (stderr 한 줄, 파일 이름과 이유만. traceback 없음)
"""
import json
import os
import re
import sys
import unicodedata
from html.parser import HTMLParser

CHAR_LIMIT = 400
ANCHOR_MAX = 10
LAYERS = ("concept", "principle", "application")
WEEKLY_BRANCHES = ("chars", "title", "topics", "core", "quiz", "figs", "order")
WEEKLY_AREAS = ("FE", "BE", "infra", "UX", "내프로젝트")
BRANCHES = ("title", "chars", "claim", "cast", "callback", "anchor", "trace", "analogy", "stack", "like", "reflect", "terms")
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta",
        "param", "source", "track", "wbr"}
TRACE_LAYERS = ("concept", "principle")
ANALOGY_WHY = ("scale", "invisible", "asked")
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


RANGE_RE = re.compile(r"([0-9]+)(?:(-)([0-9]*))?")


def covers(spec, k):
    """단계 범위 꼴(3 · 2-4 · 4- · 1,3)이 단계 k를 덮으면 참. 공백 · 숫자 아님은 거짓(references/learn-look.md)."""
    for piece in (spec or "").split(","):
        m = RANGE_RE.fullmatch(piece)
        if not m:
            continue
        a = int(m.group(1))
        if m.group(2) is None:
            if k == a:
                return True
        elif m.group(3) == "":
            if k >= a:
                return True
        elif a <= k <= int(m.group(3)):
            return True
    return False


def trace_lines(f):
    """실물 단계 그림 하나의 꼴 줄(하네스 레포 ADR-059 결정 3)."""
    fid = f.get("id") or "(id 없음)"
    lines = []
    zones = f.find_all(lambda n: n.has("tr-zone"))
    if len(zones) < 2:
        lines.append(f"trace: {fid} · 영역 상자(.tr-zone) {len(zones)}개(2개 이상)")
    unnamed = 0
    for z in zones:
        name = (z.get("data-zone") or "").strip()
        head = z.find(lambda n: n.has("tr-zone-k"))
        label = " ".join(head.text().split()) if head is not None else ""
        if not name or label != name:
            unnamed += 1
    if unnamed:
        lines.append(f"trace: {fid} · 이름 없는 영역 상자 {unnamed}개")
    lns = [n for n in f.walk() if n.has("ln") and any(a.has("code") for a in n.ancestors())]
    if len(lns) < 2:
        lines.append(f"trace: {fid} · 줄(.ln) {len(lns)}개(2개 이상)")
    raw = (f.get("data-steps") or "").strip()
    steps = int(raw) if re.fullmatch(r"[0-9]+", raw) else None
    if steps is None or steps < 2:
        lines.append(f"trace: {fid} · 단계(data-steps) {raw or '없음'}(2 이상)")
    else:
        for k in range(1, steps + 1):
            if not any(covers(n.get("data-hl"), k) for n in lns):
                lines.append(f"trace: {fid} · 단계 {k}에 켜진 줄(.ln[data-hl]) 없음")
    toks = [t for z in zones for t in z.walk() if t.has("tr-tok") and "data-on" in t.attrs]
    if not toks:
        lines.append(f"trace: {fid} · 단계로 켜지는 값(.tr-tok[data-on]) 없음")
    return lines


def analogy_lines(a, aid, figs):
    """콜백 아닌 비유 그림 하나의 이유 표시 · 짝(하네스 레포 ADR-059 결정 5) · 깨지는 곳(하네스 레포 ADR-057) 줄."""
    lines = []
    if (a.get("data-why") or "").strip() not in ANALOGY_WHY:
        lines.append(f"analogy: {aid} · 이유 표시(data-why) 없음 · 틀림(scale · invisible · asked)")
    want = (a.get("data-for") or "").strip()
    if not want:
        lines.append(f"analogy: {aid} · 돕는 실물 그림(data-for) 없음")
    else:
        target = next((g for g in figs if g.get("id") == want), None)
        if target is None or target.get("data-kind") != "trace":
            lines.append(f"analogy: {aid} · data-for {want}이 실물 단계 그림이 아님")
        elif target.order > a.order:
            lines.append(f"analogy: {aid} · 돕는 실물 그림 {want}이 뒤에 있음")
    limits = a.find_all(lambda n: n.tag == "p" and n.has("fg-limit"))
    if not any(squash(n) for n in limits):
        lines.append(f"analogy: {aid} · 깨지는 곳(p.fg-limit) 없음")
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


def title_lines(nodes):
    """두 꼴 공통. <title> 안 주석은 Python 버전에 따라 글로 오거나(3.14+) 버려져 빈 글이 된다. 줄 하나가 두 경우를 다 덮는다."""
    head_title = next((n for n in nodes if n.tag == "title"
                       and not any(a.tag == "svg" for a in n.ancestors())), None)
    if head_title is not None:
        t = head_title.text().strip()
        if not t or "채움" in t:
            return ["title: <title> 비었거나 채움 글이 남음"]
    return []


def chars_line(sl, idx, weekly=False):
    """두 꼴 공통. 문항 장 · sources · result 칸은 세지 않는다. 주간 꼴은 이번 주 표(section#table) 장도 세지 않는다(표 길이는 받은 목록이 정한다)."""
    quiz = sl.find(lambda n: n.has("q") or n.has("pre-reveal")) is not None
    if weekly and in_section(sl, "table"):
        return None
    if not quiz and not in_section(sl, "sources") and not in_section(sl, "result"):
        n = count_chars(sl)
        if n > CHAR_LIMIT:
            return f"chars: {slide_title(sl, idx)} · {n}자(상한 {CHAR_LIMIT})"
    return None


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

    out["title"] = title_lines(nodes)

    # chars · claim
    for idx, sl in enumerate(slides, 1):
        title = slide_title(sl, idx)
        line = chars_line(sl, idx)
        if line:
            out["chars"].append(line)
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

    # trace: 세 자리(큰 그림 · 개념 층 · 원리 층)에 실물 단계 그림(콜백 제외) + 그림마다 꼴
    traces = [f for f in figs if f.get("data-kind") == "trace" and "data-callback" not in f.attrs]
    if not any(in_section(f, "big") for f in traces):
        out["trace"].append("trace: 큰 그림 칸에 실물 단계 그림(data-kind=trace) 없음")
    for ly in layers:
        if ly.get("id") in TRACE_LAYERS and not any(f in traces for f in ly.find_all(is_fig)):
            out["trace"].append(f"trace: {ly.get('id')} 층에 실물 단계 그림 없음")
    for f in traces:
        out["trace"].extend(trace_lines(f))

    # analogy(선택): 개념마다 새로 그린 장면(svg.fg-scene > .fg-prop[data-real]) + 실제 이름 다리(ul.fg-bridge)
    analogies = [n for n in nodes if n.tag == "figure" and n.get("data-kind") == "analogy"]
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
            out["analogy"].extend(analogy_lines(a, aid, figs))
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
                spans = li.find_all(lambda n: n.tag == "span" and n.has("map-like"))
                if not any(s.text().strip().startswith("장면:") for s in spans):
                    out["like"].append(f"like: 지도 {i}번째 행에 「한 장면」(span.map-like 「장면:」) 없음")
    arrive = next((n for n in nodes if n.tag == "table" and n.has("arrive")), None)
    if arrive is not None:
        thead = arrive.find(lambda n: n.tag == "thead")
        head_cells = (thead.find_all(lambda n: n.tag in ("th", "td")) if thead is not None else [])
        if not any(c.text().strip() == "한 장면" for c in head_cells):
            out["like"].append("like: 도착 표에 「한 장면」 열 없음")
        for tb in arrive.find_all(lambda n: n.tag == "tbody"):
            for tr in tb.find_all(lambda n: n.tag == "tr"):
                tds = [c for c in tr.children if isinstance(c, Node) and c.tag == "td"]
                if len(tds) != 4:
                    row = tr.get("data-row") or "(data-row 없음)"
                    out["like"].append(f"like: 도착 표 {row} 줄 칸 {len(tds)}개(4개)")

    # reflect: 끝 입력칸 칸마다 주제 질문 묶음(하네스 레포 ADR-059 결정 9)
    asks = [n for n in nodes if n.tag == "ul" and n.has("reflect-ask")]
    for ta in (n for n in nodes if n.tag == "textarea" and n.has("reflect-in") and "data-layer" in n.attrs):
        ly = ta.get("data-layer").strip()
        ul = next((u for u in asks if (u.get("data-layer") or "").strip() == ly), None)
        if ul is None:
            out["reflect"].append(f"reflect: {ly} 칸에 주제 질문(ul.reflect-ask) 없음")
            continue
        items = [c for c in ul.children if isinstance(c, Node) and c.tag == "li" and c.text().strip()]
        if not 2 <= len(items) <= 3:
            out["reflect"].append(f"reflect: {ly} 칸 주제 질문 {len(items)}개(2~3개)")
        if any("채움" in c.text() for c in items):
            out["reflect"].append(f"reflect: {ly} 칸 주제 질문에 채움 글이 남음")

    # terms
    appendix = by_id.get("appendix")
    if appendix is not None:
        for idx, sl in enumerate(slides, 1):
            if in_section(sl, "appendix") and sl.find(lambda n: n.tag == "table") is not None:
                out["terms"].append(f"terms: {slide_title(sl, idx)} · 표(table) · 카드 그리드(ul.terms)로")

    return [line for b in BRANCHES for line in out[b]]


def norm(t):
    """주간 꼴 주제 이름 · 후 줄 맞춤. NFC로 맞춘 뒤 공백을 하나로 줄이고 앞뒤를 뗀다(macOS 파일 이름은 NFD로 올 수 있다)."""
    return " ".join(unicodedata.normalize("NFC", t or "").split())


class TopicsError(Exception):
    pass


def load_topics(path):
    """주제 목록 파일(꼴은 explain SKILL.md 「주간 복습」 1번)을 읽는다. 틀리면 TopicsError(이유)."""
    try:
        with open(path, encoding="utf-8") as fh:
            raw = fh.read()
    except FileNotFoundError:
        raise TopicsError("파일 없음")
    except (OSError, UnicodeDecodeError):
        raise TopicsError("읽을 수 없음")
    try:
        data = json.loads(raw)
    except ValueError:
        raise TopicsError("JSON 아님")
    if not isinstance(data, dict):
        raise TopicsError("꼴이 다름(최상위가 객체가 아님)")
    topics = data.get("topics", [])
    if not isinstance(topics, list):
        raise TopicsError("꼴이 다름(topics 가 배열이 아님)")
    out = []
    seen = set()
    for i, t in enumerate(topics, 1):
        if not isinstance(t, dict):
            raise TopicsError(f"꼴이 다름(주제 {i}이 객체가 아님)")
        area = t.get("area", "")
        name = t.get("name", "")
        after = t.get("after", "")
        confused = t.get("confused", "")
        wrong = t.get("wrong", [])
        if not all(isinstance(v, str) for v in (area, name, after, confused)) or not isinstance(wrong, list):
            raise TopicsError(f"꼴이 다름(주제 {i}의 값 종류)")
        area = unicodedata.normalize("NFC", area)   # macOS 파일 이름 등 NFD 로 온 「내프로젝트」도 같은 값으로
        if area not in WEEKLY_AREAS:
            raise TopicsError(f"모르는 갈래 {area!r}(주제 {i})")
        key = norm(name)
        if not key:
            raise TopicsError(f"빈 이름(주제 {i})")
        if key in seen:
            raise TopicsError(f"겹친 이름 {key!r}")
        seen.add(key)
        out.append({"area": area, "name": key, "after": norm(after)})
    return out


def check_weekly(root, topics):
    """주간 꼴 검사(세는 법은 파일 머리 주석 「주간 꼴 갈래」). 갈래 순서는 WEEKLY_BRANCHES."""
    out = {b: [] for b in WEEKLY_BRANCHES}
    nodes = list(root.walk())
    slides = [n for n in nodes if n.has("slide")]
    by_name = {t["name"]: t for t in topics}

    out["title"] = title_lines(nodes)
    for idx, sl in enumerate(slides, 1):
        line = chars_line(sl, idx, weekly=True)
        if line:
            out["chars"].append(line)

    table = next((n for n in nodes if n.tag == "table" and n.has("wk-table")), None)
    cells = table.find_all(lambda n: n.tag == "a" and n.has("wk-t") and n.get("data-topic") is not None) if table is not None else []
    cards = [n for n in slides if n.has("wk-card") and n.get("data-topic") is not None]
    qs = [n for n in nodes if n.has("q")]

    # topics
    if table is None:
        out["topics"].append("topics: 머리 표(table.wk-table) 없음")
    for t in topics:
        name = t["name"]
        my_cells = [c for c in cells if norm(c.get("data-topic")) == name]
        my_cards = [c for c in cards if norm(c.get("data-topic")) == name]
        if table is not None and len(my_cells) != 1:
            out["topics"].append(f"topics: {name} · 머리 표 칸 {len(my_cells)}개(1개)")
        if len(my_cards) != 1:
            out["topics"].append(f"topics: {name} · 카드(.wk-card) {len(my_cards)}개(1개)")
        if len(my_cards) == 1:
            card = my_cards[0]
            sec = next((a for a in card.ancestors() if a.tag == "section" and a.has("wk-area")), None)
            if sec is None or sec.get("data-area") != t["area"]:
                out["topics"].append(f"topics: {name} · 카드가 {t['area']} 갈래 칸(section.wk-area) 밖")
            if len(my_cells) == 1 and (not card.get("id") or my_cells[0].get("href") != "#" + card.get("id")):
                out["topics"].append(f"topics: {name} · 표 칸 링크가 카드를 가리키지 않음")
    for c in cells:
        if norm(c.get("data-topic")) not in by_name:
            out["topics"].append(f"topics: {norm(c.get('data-topic'))} · 목록에 없는 표 칸")
    for c in cards:
        if norm(c.get("data-topic")) not in by_name:
            out["topics"].append(f"topics: {norm(c.get('data-topic'))} · 목록에 없는 카드")

    # core · figs
    for card in cards:
        name = norm(card.get("data-topic"))
        cores = card.find_all(lambda n: n.tag == "p" and n.has("wk-core"))
        filled = [norm(c.text()) for c in cores if norm(c.text())]
        if len(filled) != len(cores) or not 1 <= len(filled) <= 2:
            out["core"].append(f"core: {name} · 비지 않은 핵심 줄(p.wk-core) {len(filled)}개 · 빈 것 {len(cores) - len(filled)}개(1~2개 · 빈 것 0)")
        confused = card.find_all(lambda n: n.tag == "p" and n.has("wk-confused"))
        if len(confused) > 1:
            out["core"].append(f"core: {name} · 헷갈린 곳(p.wk-confused) {len(confused)}개(0~1개)")
        t = by_name.get(name)
        if t and t["after"] and not any(t["after"] in f for f in filled):
            out["core"].append(f"core: {name} · 후 줄 원문이 핵심 줄에 없음")
        figs = card.find_all(is_fig)
        if len(figs) > 1:
            out["figs"].append(f"figs: {name} · 그림 {len(figs)}장(0~1장)")
        for f in figs:
            if f.get("data-kind") == "analogy":
                out["figs"].append(f"figs: {name} · 비유 그림(data-kind=analogy)")

    # quiz
    for t in topics:
        mine = [q for q in qs if norm(q.get("data-topic")) == t["name"]]
        if len(mine) != 2:
            out["quiz"].append(f"quiz: {t['name']} · 문항 {len(mine)}개(2개)")
    for i, q in enumerate(qs, 1):
        label = q.get("data-n") or str(i)
        name = norm(q.get("data-topic"))
        t = by_name.get(name)
        if t is None:
            out["quiz"].append(f"quiz: 문항 {label} · 목록에 없는 주제 {name!r}")
            continue
        if q.get("data-layer") != t["area"]:
            out["quiz"].append(f"quiz: {name} · 문항 {label} data-layer {q.get('data-layer')!r}(갈래 {t['area']})")
        if q.get("data-kind") == "recall":
            out["quiz"].append(f"quiz: {name} · 문항 {label} 떠올려 쓰기(recall)는 쓰지 않음")
        opts = q.find_all(lambda n: n.tag == "button" and n.get("data-opt") is not None)
        if len(opts) != 4 or not (q.get("data-answer") or "").strip():
            out["quiz"].append(f"quiz: {name} · 문항 {label} 보기 {len(opts)}개 · 정답 {'있음' if (q.get('data-answer') or '').strip() else '없음'}(보기 4개 · 정답 있음)")

    # order
    if table is not None and cards and table.order > cards[0].order:
        out["order"].append("order: 머리 표가 첫 카드보다 뒤")
    if cards and qs and cards[-1].order > qs[0].order:
        out["order"].append("order: 첫 문항이 마지막 카드보다 앞(표 → 카드 → 퀴즈)")
    if any(n.tag == "textarea" and n.has("reflect-in") for n in nodes):
        out["order"].append("order: 끝 입력칸(textarea.reflect-in)은 주간 꼴에 두지 않음")

    return [line for b in WEEKLY_BRANCHES for line in out[b]]


def is_weekly(root):
    body = root.find(lambda n: n.tag == "body")
    return body is not None and body.get("data-form") == "weekly"


def main(argv):
    if len(argv) == 2:
        topics_path = None
    elif len(argv) == 4 and argv[2] == "--topics":
        topics_path = argv[3]
    else:
        print("learn_check: 사용법: learn_check.py <결과 HTML> [--topics <목록 파일>]", file=sys.stderr)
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
        weekly = is_weekly(tb.root)
        if weekly and topics_path is None:
            print(f"learn_check: {name}: 주간 꼴(data-form=weekly)은 --topics <목록 파일>이 있어야 함", file=sys.stderr)
            return 2
        if not weekly and topics_path is not None:
            print(f"learn_check: {name}: 학습용 꼴에는 --topics 를 주지 않음", file=sys.stderr)
            return 2
        if weekly:
            try:
                topics = load_topics(topics_path)
            except TopicsError as e:
                print(f"learn_check: {os.path.basename(topics_path)}: {e}", file=sys.stderr)
                return 2
            lines = check_weekly(tb.root, topics)
        else:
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
