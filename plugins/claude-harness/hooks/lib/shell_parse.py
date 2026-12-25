"""셸 명령 한 줄에서 실제로 실행되는 조각을 가른다. 위험한 명령 막기가 글 속 글자와 명령을 가를 때 쓴다.

runnable(cmd)    셸이 실행하는 조각의 목록. 나누지 못하면 None 이고, 부르는 쪽은 덜 막지 않는다
program(text)    조각의 명령 자리에 적힌 글자 그대로. 아는 명령인지 볼 때 쓴다
head_words(text) 조각에서 앞에 붙는 낱말을 뗀 낱말 목록. 첫 낱말이 명령 자리의 프로그램이다

틀리는 방향: 더 많이 내놓는다. 글인지 명령인지 모르면 명령으로 본다.
파일을 읽거나 프로그램을 띄우지 않는다. 무엇이 위험한지는 여기에 적지 않는다.
identifier_check.py 의 mask_quotes 를 쓰지 않고 따로 읽는다: 그 함수는 주석과 따옴표가 섞인 끝 표시(EOF'X')를 모른다.
"""
import bisect
import re
from collections import namedtuple

Piece = namedtuple("Piece", "text next")  # 조각의 원문 · 같은 파이프에서 뒤에 오는 조각들의 원문

MAX_DEPTH = 20  # 겹(명령 치환 · 괄호 · 셸에 넘긴 글)의 상한. 넘으면 못 나눈 것으로 본다

# 여러 줄 본문을 글로만 받는 명령. 여기 없는 명령이 받는 본문은 셸이 돌리는 글로 본다
TEXT_ONLY = re.compile(r"cat|tee|python(?:\d+(?:\.\d+)*)?")
SHELLS = {"sh", "bash", "zsh", "dash", "ksh", "ash", "fish"}
SSH_VALUE = "BbcDEeFIiJLlmOoPpQRSWw"  # ssh 에서 값을 받는 옵션

OPENERS = {"{", "if", "while", "until", "for", "select", "case"}
CLOSERS = {"}", "fi", "done", "esac"}
KEYWORDS = {"then", "do", "else", "elif", "!", "if", "while", "until", "{"}  # 뒤에 명령이 온다
# 앞에 붙는 명령 → (값이 없는 옵션 글자, 값을 받는 옵션 글자, 값이 없는 긴 옵션, 값을 받는 긴 옵션)
PREFIXES = {
    "sudo": ("ABbEeHiKklNnPSsVv", "CDghpRrTtUu",
             {"--non-interactive", "--preserve-env", "--set-home", "--stdin", "--login", "--shell", "--background"},
             {"--user", "--group", "--host", "--prompt", "--chdir", "--chroot", "--other-user"}),
    "env": ("i0v", "uCP", {"--ignore-environment", "--null", "--debug"}, {"--unset", "--chdir"}),
    "xargs": ("0prtxo", "IJnPLsdEaRS", {"--null", "--no-run-if-empty", "--interactive", "--verbose", "--exit"},
              {"--max-args", "--max-procs", "--max-lines", "--max-chars", "--delimiter", "--arg-file"}),
    "time": ("plhqavV", "fo", set(), set()),
    "nohup": ("", "", set(), set()),
    "command": ("pvV", "", set(), set()),
    "exec": ("cl", "a", set(), set()),
}
ASSIGN = re.compile(r"[A-Za-z_][A-Za-z0-9_]*(?:\[[^\]\s]*\])?\+?=")
PLAIN = re.compile(r"[^\s\\'\"$`<>()|&;]+")
DQ_PLAIN = re.compile(r"[^\"\\$`]+")
BRACE_PLAIN = re.compile(r"[^\"'\\$`}]+")
ANSI_C = {"n": "\n", "t": "\t", "r": "\r", "\\": "\\", "'": "'", '"': '"'}


class _Unsplit(Exception):
    """조각으로 나누지 못했다."""


class _Budget:
    """다시 읽는 글자 수의 상한. 겹마다 두 번씩 읽는 꼴이 끝없이 늘지 않게 한다."""

    def __init__(self, size):
        self.left = 10 * size + 50_000

    def spend(self, n):
        self.left -= n
        if self.left < 0:
            raise _Unsplit


class _Word:
    __slots__ = ("value", "plain", "assign")

    def __init__(self, value, plain, assign):
        self.value, self.plain, self.assign = value, plain, assign  # 따옴표를 푼 글 · 따옴표가 없었나 · 변수 대입인가


class _Cmd:
    """읽는 중인 조각."""

    def __init__(self, start, up):
        self.start, self.end = start, start
        self.words = []
        self.next = []
        self.up = up  # (이 조각의 출력을 받는 바깥 조각, 그 조각 자신이 받나) 또는 None
        self.feeds = False  # >( ) 로 출력을 다른 명령에 넘긴다
        self.text = ""
        self._quiet = None

    def takes_text(self):
        """받은 글을 돌리지 않는 명령인가."""
        prefixes, words = _strip(self.words)
        return not self.feeds and "xargs" not in prefixes and bool(words) and bool(TEXT_ONLY.fullmatch(_name(words[0])))

    def rest_quiet(self):
        """이 조각의 출력을 받는 명령이 모두 글로만 받나."""
        return all(c.takes_text() for c in self.next) and (
            self.up is None or ((not self.up[1] or self.up[0].takes_text()) and self.up[0].rest_quiet()))

    def quiet(self):
        """이 조각이 받은 본문이 끝까지 글로만 쓰이나."""
        if self._quiet is None:
            self._quiet = self.takes_text() and self.rest_quiet()
        return self._quiet


class _Frame:
    """묶음({ } · if … fi) 하나. 묶음 전체가 파이프의 한 칸이 된다."""

    def __init__(self):
        self.all, self.pipe, self.cell = [], [], []


class _Reader:
    """글 하나를 앞에서부터 한 번 읽는다."""

    def __init__(self, src, depth, budget, up=None, lone=False):
        budget.spend(len(src))
        self.src, self.depth, self.budget, self.up = src, depth, budget, up
        self.lone = lone  # 조각 하나만 읽는다. 본문이 이미 빠져 끝 표시가 없어도 된다
        self.cmds = []  # 읽은 조각 전부
        self.top = []  # 그 가운데 명령 치환 밖의 조각
        self.cuts = []  # 원문에서 뺄 자리: 줄 이음 · 비운 본문
        self.docs = []  # (받는 조각, 본문 시작, 본문 끝, 끝 표시 줄까지, 끝 표시에 따옴표가 있나)
        self.ticks = []  # (백틱 안의 글, 바깥 조각)
        self.defines = False  # 함수를 정의한다

    # ── 글자 읽기 ──

    def deeper(self):
        self.depth += 1
        if self.depth > MAX_DEPTH:
            raise _Unsplit

    def single(self, i):
        e = self.src.find("'", i + 1)
        if e < 0:
            raise _Unsplit
        return e + 1, self.src[i + 1:e]

    def ansi_c(self, i):
        """$'…' — i 는 여는 따옴표 자리."""
        out, i = [], i + 1
        while i < len(self.src):
            c = self.src[i]
            if c == "'":
                return i + 1, "".join(out)
            if c == "\\" and i + 1 < len(self.src):
                d = self.src[i + 1]
                out.append(ANSI_C.get(d, "\\" + d))
                i += 2
            else:
                out.append(c)
                i += 1
        raise _Unsplit

    def double(self, i, cmd, body=False):
        """큰따옴표 안 — i 는 여는 따옴표 다음 자리. body 면 여러 줄 본문이라 글 끝까지 읽고 따옴표를 글자로 본다."""
        src, out = self.src, []
        while i < len(src):
            c = src[i]
            if c == '"':
                if not body:
                    return i + 1, "".join(out)
                out.append(c)
                i += 1
            elif c == "\\" and i + 1 < len(src):
                d = src[i + 1]
                if d == "\n":
                    self.cuts.append((i, i + 2))
                else:
                    out.append(d if d in '"\\$`' else c + d)
                i += 2
            elif c in "$`":
                i, value = self.dollar(i, cmd, True)
                out.append(value)
            else:
                m = DQ_PLAIN.match(src, i)
                e = m.end() if m else i + 1
                out.append(src[i:e])
                i = e
        if body:
            return i, "".join(out)
        raise _Unsplit

    def dollar(self, i, cmd, quoted):
        """$ 나 백틱에서 시작하는 것 하나. (다음 자리, 글)"""
        src, start = self.src, i
        if src[i] == "`":
            i += 1
            out = []
            while i < len(src) and src[i] != "`":
                if src[i] == "\\" and i + 1 < len(src):
                    d = src[i + 1]
                    out.append(d if d in "\\$`" or (quoted and d == '"') else "\\" + d)
                    i += 2
                else:
                    out.append(src[i])
                    i += 1
            if i >= len(src):
                raise _Unsplit
            self.ticks.append(("".join(out), cmd))
            i += 1
        elif src.startswith("$((", i):
            i = self.arith(i + 3, cmd) or self.sub(i + 2, cmd)
        elif src.startswith("$(", i):
            i = self.sub(i + 2, cmd)
        elif src.startswith("${", i):
            i = self.brace(i + 2, cmd, quoted)
        elif not quoted and src.startswith("$'", i):
            return self.ansi_c(i + 1)
        elif not quoted and src.startswith('$"', i):
            return self.double(i + 2, cmd)
        else:
            i += 1
        return i, src[start:i]

    def brace(self, i, cmd, quoted):
        """${…} 안. 닫는 괄호 다음 자리."""
        self.deeper()
        src = self.src
        while i < len(src):
            c = src[i]
            if c == "}":
                self.depth -= 1
                return i + 1
            if c == "\\":
                if src.startswith("\n", i + 1):
                    self.cuts.append((i, i + 2))
                i += 2
            elif c == '"':
                i, _ = self.double(i + 1, cmd)
            elif c == "'" and not quoted:
                i, _ = self.single(i)
            elif c in "$`":
                i, _ = self.dollar(i, cmd, quoted)
            else:
                m = BRACE_PLAIN.match(src, i)
                i = m.end() if m else i + 1
        raise _Unsplit

    def arith(self, i, cmd):
        """(( … )) 안. 닫는 괄호 다음 자리. 산술이 아니면 읽은 것을 되돌리고 None."""
        src, start, parens = self.src, i, 0
        marks = [(box, len(box)) for box in (self.cmds, self.cuts, self.docs, self.ticks)]
        depth = self.depth
        self.deeper()
        try:
            while i < len(src):
                c = src[i]
                if c == "(":
                    parens += 1
                    i += 1
                elif c == ")":
                    if not parens:
                        if src.startswith("))", i):
                            self.depth = depth
                            return i + 2
                        break
                    parens -= 1
                    i += 1
                elif c == "\\":
                    if src.startswith("\n", i + 1):
                        self.cuts.append((i, i + 2))
                    i += 2
                elif c == '"':
                    i, _ = self.double(i + 1, cmd)
                elif c in "$`":
                    i, _ = self.dollar(i, cmd, False)
                else:
                    i += 1
        except _Unsplit:
            if self.budget.left < 0:
                raise
        self.budget.spend(i - start)
        for box, size in marks:
            del box[size:]
        self.depth = depth
        return None

    def sub(self, i, cmd):
        """$( ) · <( ) · >( ) 안. 닫는 괄호 다음 자리."""
        waiting = []
        i, _ = self.commands(i, ")", (cmd, True), waiting, True)
        if waiting and not self.lone:
            raise _Unsplit
        return i

    # ── 여러 줄 본문 ──

    def end_mark(self, i):
        """<< 다음 자리에서 끝 표시를 읽는다. (끝 표시, 탭 떼기, 따옴표가 있나, 다음 자리)"""
        src = self.src
        dash = src.startswith("-", i)
        i += dash
        while i < len(src) and src[i] in " \t":
            i += 1
        out, quoted, start = [], False, i
        while i < len(src) and src[i] not in " \t\n;&|<>()":
            c = src[i]
            if c == "'":
                i, value = self.single(i)
            elif c == '"':
                e = src.find('"', i + 1)
                if e < 0:
                    raise _Unsplit
                i, value = e + 1, src[i + 1:e]
            elif c == "\\":
                i, value = i + 2, src[i + 1:i + 2]
            else:
                out.append(c)
                i += 1
                continue
            out.append(value)
            quoted = True
        if i == start:
            raise _Unsplit
        return "".join(out), dash, quoted, i

    def bodies(self, i, waiting, in_sub):
        """줄바꿈 다음 자리에서 기다리던 본문을 차례로 읽는다. 본문 뒤의 자리."""
        src = self.src
        for cmd, mark, dash, quoted in waiting:
            start, held = i, ""
            while True:
                if i > len(src) or (i == len(src) and mark):
                    if self.lone:
                        return start
                    raise _Unsplit
                e = src.find("\n", i)
                e = len(src) if e < 0 else e
                raw = src[i:e]
                # 끝 표시에 따옴표가 없으면 셸은 줄 이음을 먼저 붙인다
                if not quoted and (len(raw) - len(raw.rstrip("\\"))) % 2 and e < len(src):
                    held += raw[:-1]
                    i = e + 1
                    continue
                line, joined, held = held + raw, bool(held), ""
                line = line.lstrip("\t") if dash else line
                if line == mark:
                    stop = after = e
                    after += e < len(src)
                    break
                if in_sub and not joined and line.startswith(mark + ")"):  # $( ) 안에서는 「EOF)」도 끝이다
                    after = stop = i + len(raw) - len(line) + len(mark)
                    break
                i = e + 1
            body_end = min(i, stop)
            self.docs.append((cmd, start, body_end, after, quoted))
            i = after
        waiting.clear()
        return i

    # ── 명령 읽기 ──

    def commands(self, i, closer, up, waiting, in_sub=False):
        """명령의 목록을 closer 까지 읽는다. (다음 자리, 읽은 조각)"""
        self.deeper()
        src, n = self.src, len(self.src)
        frames = [_Frame()]
        cases = 0
        cmd, at_head, skip = _Cmd(i, up), True, False  # 지금 조각 · 명령 자리인가 · 다음 낱말이 리다이렉트 대상인가
        word, plain, begun = [], True, None  # 지금 낱말

        def end_word():
            nonlocal word, plain, begun, at_head, skip, cases
            if begun is None:
                return
            value, w_plain, start = "".join(word), plain, begun
            word, plain, begun = [], True, None
            if skip:
                skip = False
                return
            if at_head and w_plain and value in OPENERS:
                frames.append(_Frame())
                cases += value == "case"
            elif at_head and w_plain and value in CLOSERS:
                if len(frames) > 1:
                    close_frame()
                cases -= value == "esac" and cases > 0
            cmd.words.append(_Word(value, w_plain, bool(ASSIGN.match(src, start))))
            at_head = at_head and w_plain and value in KEYWORDS

        def end_cmd(pos, following):
            nonlocal cmd, at_head, skip
            end_word()
            cmd.end = pos
            self.defines = self.defines or (bool(cmd.words) and cmd.words[0].value == "function")
            if src[cmd.start:pos].strip():
                self.cmds.append(cmd)
                frames[-1].cell.append(cmd)
                frames[-1].all.append(cmd)
            cmd, at_head, skip = _Cmd(following, up), True, False

        def end_cell():
            f = frames[-1]
            if f.cell:
                f.pipe.append(f.cell)
                f.cell = []

        def end_pipe():
            end_cell()
            f, later = frames[-1], []
            for cell in reversed(f.pipe):
                if later:
                    self.budget.spend(len(cell) * len(later))
                    for c in cell:
                        c.next.extend(later)
                later = cell + later
                self.budget.spend(len(later) if len(f.pipe) > 1 else 0)
            f.pipe = []

        def close_frame():
            end_pipe()
            inner = frames.pop().all
            frames[-1].cell.extend(inner)
            frames[-1].all.extend(inner)

        def finish(pos):
            end_cmd(pos, pos)
            while len(frames) > 1:
                close_frame()
            end_pipe()
            self.depth -= 1
            return frames[0].all

        piped = False  # 바로 앞이 | 인가. 줄이 바뀌어도 파이프가 이어진다
        while i < n:
            c = src[i]
            if c in " \t\r":
                end_word()
                i += 1
            elif c == "\n":
                end_cmd(i, i + 1)
                if not (piped and not frames[-1].cell):
                    end_pipe()
                    piped = False
                i += 1
                if waiting:
                    i = self.bodies(i, waiting, in_sub)
                    cmd.start = i
            elif c == "#" and begun is None:
                e = src.find("\n", i)
                e = n if e < 0 else e
                end_cmd(i, e)
                i = e
            elif c == ";":
                end_cmd(i, i + 1)
                end_pipe()
                piped = False
                i += 1
            elif c == "&" and src.startswith("&>", i):
                end_word()
                i += 3 if src.startswith("&>>", i) else 2
                skip = True
            elif c in "&|":
                double = src.startswith(c * 2, i)
                width = 2 if double or src.startswith("|&", i) else 1
                end_cmd(i, i + width)
                piped = c == "|" and not double
                (end_cell if piped else end_pipe)()
                i += width
            elif c in "<>":
                if src.startswith("(", i + 1):  # 프로세스 치환은 리다이렉트가 아니라 값이다
                    begun = i if begun is None else begun
                    cmd.feeds = cmd.feeds or c == ">"
                    e = self.sub(i + 2, cmd)
                    word.append(src[i:e])
                    plain = False
                    i = e
                    continue
                if begun is not None and plain and "".join(word).isdigit():
                    word, begun = [], None  # 파일 번호(2>)
                end_word()
                if src.startswith("<<<", i):
                    skip = True
                    i += 3
                elif src.startswith("<<", i):
                    mark, dash, quoted, i = self.end_mark(i + 2)
                    waiting.append((cmd, mark, dash, quoted))
                else:
                    skip = True
                    i += 1
                    if i < n and (src[i] in "&>" or (c == ">" and src[i] == "|") or (c == "<" and src[i] == ">")):
                        i += 1
            elif c == "(":
                if cases and begun is None and [w.value for w in cmd.words[:1] + cmd.words[-1:]] == ["case", "in"]:
                    end_cmd(i, i + 1)  # case x in (a) — 여는 괄호는 갈래 꼴의 일부다
                    i += 1
                    continue
                if begun is None and at_head:
                    if src.startswith("((", i):
                        e = self.arith(i + 2, cmd)
                        if e:
                            i = e
                            at_head = False
                            continue
                    e, inner = self.commands(i + 1, ")", up, waiting, in_sub)
                    end_cmd(i, e)
                    frames[-1].cell.extend(inner)
                    frames[-1].all.extend(inner)
                    at_head = bool(cases)  # case 의 갈래 꼴이 아니면 뒤에는 리다이렉트만 온다
                    i = e
                    continue
                close = re.compile(r"\(\s*\)").match(src, i)
                if close and len(cmd.words) + (begun is not None) == 1:  # 함수 정의 f()
                    word, plain, begun = [], True, None
                    i = close.end()
                    self.defines = True
                    cmd, at_head = _Cmd(i, up), True
                    continue
                # 배열 · 파일 이름 꼴의 괄호. 안의 것도 내놓되 조각은 끊지 않는다
                begun = i if begun is None else begun
                e, _ = self.commands(i + 1, ")", (cmd, True), waiting, in_sub)
                word.append(src[i:e])
                plain = False
                i = e
            elif c == ")":
                end_word()  # 「esac)」면 case 가 여기서 끝난다
                if cases:  # case 의 갈래 꼴 끝
                    end_cmd(i, i + 1)
                    end_pipe()
                    i += 1
                elif closer == ")":
                    return i + 1, finish(i)
                else:
                    raise _Unsplit
            elif c == "\\" and src.startswith("\n", i + 1):
                self.cuts.append((i, i + 2))
                i += 2
            else:
                begun = i if begun is None else begun
                if c == "\\":
                    if i + 1 >= n:
                        raise _Unsplit
                    value, i, plain = src[i + 1], i + 2, False
                elif c == "'":
                    i, value = self.single(i)
                    plain = False
                elif c == '"':
                    i, value = self.double(i + 1, cmd)
                    plain = False
                elif c in "$`":
                    i, value = self.dollar(i, cmd, False)
                    plain = False
                else:
                    m = PLAIN.match(src, i)
                    e = m.end() if m else i + 1
                    value, i = src[i:e], e
                word.append(value)
        if closer:
            raise _Unsplit
        return i, finish(i)

    # ── 조각 내기 ──

    def cut_text(self, start, end):
        out, k = [], bisect.bisect_left(self.cuts, (start, start))
        while k < len(self.cuts) and self.cuts[k][0] < end:
            out.append(self.src[start:self.cuts[k][0]])
            start = max(start, self.cuts[k][1])
            k += 1
        out.append(self.src[start:end])
        return "".join(out)

    def read(self):
        """글을 다 읽고, 이 글과 그 안에서 셸이 돌리는 글의 조각을 모두 돌려준다."""
        waiting = []
        _, self.top = self.commands(0, None, self.up, waiting)
        if waiting and not self.lone:
            raise _Unsplit
        if self.defines:  # 함수 안의 출력은 함수를 부른 자리의 파이프로 나간다. 어디서 부르는지 따지지 않고 모두 잇는다
            tails = list({id(c): c for cmd in self.cmds for c in cmd.next}.values())
            self.budget.spend(len(self.cmds) * len(tails))
            for cmd in self.cmds:
                cmd.next = list(tails)
        return self.settle()

    def settle(self):
        """읽은 조각의 원문을 정하고, 셸이 돌리는 글을 마저 읽는다."""
        found, inner = [], [(text, cmd, True) for text, cmd in self.ticks]
        for cmd, start, end, after, quoted in self.docs:
            body = self.src[start:end]
            if cmd.quiet():
                self.cuts.append((start, after))
            else:
                inner.append((body, cmd, False))
            if not quoted:  # 셸이 본문을 넘기기 전에 명령 치환을 먼저 돌린다
                r = _Reader(body, self.depth + 1, self.budget)
                r.double(0, cmd, body=True)
                found += r.settle()
        self.cuts.sort()
        for cmd in self.cmds:
            self.budget.spend((cmd.end - cmd.start) // 4)
            cmd.text = self.cut_text(cmd.start, cmd.end)
            found.append(cmd)
            text = _handed_over(cmd.words)
            if text is not None:
                inner.append((text, cmd, False))
        for text, cmd, taken in inner:
            r = _Reader(text, self.depth + 1, self.budget, up=(cmd, taken))
            found += r.read()
            if not taken:  # 셸이 돌리는 글의 출력은 그 셸의 파이프로 나간다
                self.budget.spend(len(r.top) * len(cmd.next))
                for c in r.top:
                    c.next.extend(cmd.next)
        return found


def _name(word):
    return word.rsplit("/", 1)[-1]


def _option_width(word, table):
    """앞에 붙는 명령의 옵션 하나가 차지하는 낱말 수. 모르는 옵션이면 0."""
    flags, values, long_flags, long_values = table
    if word.startswith("--"):
        if "=" in word:
            return 1 if word.split("=", 1)[0] in long_flags | long_values else 0
        return 1 if word in long_flags else 2 if word in long_values else 0
    for k, letter in enumerate(word[1:], 1):
        if letter in values:
            return 1 if k + 1 < len(word) else 2
        if letter not in flags:
            return 0
    return 1


def _strip(words):
    """낱말 목록 → (뗀 명령의 이름들, 남은 낱말의 글). 모르는 옵션을 만나면 그 옵션부터 남긴다."""
    gone, i = [], 0
    while i < len(words):
        w = words[i]
        if w.assign or (w.plain and w.value in KEYWORDS):
            i += 1
            continue
        table = PREFIXES.get(_name(w.value))
        if table is None:
            break
        gone.append(_name(w.value))
        i += 1
        while i < len(words) and words[i].value.startswith("-"):
            if words[i].value == "--":
                i += 1
                break
            width = 1 if words[i].value == "-" else _option_width(words[i].value, table)
            if not width:
                return gone, [x.value for x in words[i:]]
            i += width
    return gone, [x.value for x in words[i:]]


def _handed_over(words):
    """셸에 글자로 넘긴 명령(bash -c · eval · ssh 호스트)의 글. 없으면 None."""
    _, rest = _strip(words)
    if not rest:
        return None
    name, args = _name(rest[0]), rest[1:]
    if name == "eval":
        return " ".join(args) or None
    if name in SHELLS:
        seen, i = False, 0
        while i < len(args):
            a = args[i]
            if a[:1] in ("-", "+") and len(a) > 1:
                seen = seen or (a[0] == "-" and a[1] != "-" and "c" in a)
                i += 2 if a[-1] in "oO" and a[1] != "-" else 1
                continue
            return a if seen else None
        return None
    if name == "ssh":
        i = 0
        while i < len(args) and args[i].startswith("-"):
            taker = next((k for k, x in enumerate(args[i][1:], 1) if x in SSH_VALUE), None)
            i += 2 if taker is not None and taker + 1 == len(args[i]) else 1
        return " ".join(args[i + 1:]) or None
    return None


def runnable(cmd):
    """셸이 실제로 실행하는 조각(Piece)의 목록. 나누지 못하면 None.

    글로만 쓰이는 여러 줄 본문은 조각의 원문에서 빠진다. 함수를 정의한 글이면 그 글의 파이프 뒤 조각을 모든 조각의 next 에 넣는다. 명령 치환 안의 본문은 바깥 명령까지 글로만 받을 때만 뺀다."""
    if not isinstance(cmd, str):
        return None
    try:
        found = _Reader(cmd, 0, _Budget(len(cmd))).read()
    except _Unsplit:
        return None
    return [Piece(c.text, [x.text for x in c.next]) for c in found]


def _lone_words(text):
    """조각의 원문 → 낱말 목록. 읽지 못하면 빈 목록."""
    try:
        r = _Reader(text, 0, _Budget(len(text)), lone=True)
        r.commands(0, None, None, [])
    except _Unsplit:
        return []
    direct = [c for c in r.cmds if c.up is None]
    return direct[0].words if direct else []


def program(text):
    """조각의 명령 자리에 적힌 낱말. 경로를 떼지 않는다. 앞에 붙는 명령을 경로로 불렀으면 그 경로다.

    변수 대입뿐이면 빈 글이다. 명령이 없거나(sudo -s · 리다이렉트뿐) 읽지 못하면 None 이고, 부르는 쪽은 모르는 명령으로 본다."""
    words = _lone_words(text)
    gone, rest = _strip(words)
    for w in words[:len(words) - len(rest)]:
        if "/" in w.value and _name(w.value) in PREFIXES:
            return w.value
    return rest[0] if rest else "" if words and not gone else None


def head_words(text):
    """조각의 원문에서 앞에 붙는 낱말을 뗀 낱말 목록. 첫 낱말은 경로와 맨 앞 역슬래시를 뗀 프로그램 이름이다.

    따옴표는 풀고 리다이렉트는 뺀다. 변수 대입뿐이거나 읽지 못하면 빈 목록이다.
    앞에 붙는 명령의 모르는 옵션은 떼지 않고 첫 낱말로 낸다. 뒤 낱말이 옵션의 값일 수 있어서, 그것을 프로그램으로 내면 덜 막는다.
    부르는 쪽은 모르는 낱말과 빈 목록을 막는 쪽으로 본다."""
    _, words = _strip(_lone_words(text))
    return [_name(words[0])] + words[1:] if words else []
