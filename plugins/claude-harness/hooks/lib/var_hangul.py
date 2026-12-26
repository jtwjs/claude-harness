"""[var-hangul] 판정 본체(ADR-122). var-hangul.sh 가 $이름 뒤에 ASCII 가 아닌 글자가 있을 때만 부른다.

입력: 표준 입력의 PreToolUse(Bash) 훅 JSON. tool_input.command 만 본다.
출력: 첫 줄은 걸린 이름의 수. 1 이상이면 둘째 줄에 알림 JSON 한 줄. 종료 0. 입력을 못 읽거나 예외면 종료 1(껍데기가 조용히 지나간다).
표준 라이브러리만 쓴다.
"""
import json
import re
import sys

SHOWN = 3   # 알림에 이름을 몇 개까지 쓰나
HANGUL = "\u1100-\u11ff\u3130-\u318f\ua960-\ua97f\uac00-\ud7a3\ud7b0-\ud7ff"   # 자모(옛 자모 포함) · 음절
VAR = re.compile(r"\$\$|\$([A-Za-z_][A-Za-z0-9_]*)([" + HANGUL + "]+)")   # $$ 는 프로세스 번호라 먼저 삼킨다
WORD_START = " \t\n;&|()`"   # 이 글자 뒤나 맨 앞의 # 은 주석이다
WORD_END = " \t\n;&|()<>"


def _delim(cmd, i):
    """「<<」 뒤 → (끝 표시, 탭 떼기, 따옴표나 역슬래시가 있나, 다음 자리). 낱말이 없으면 None."""
    dash = cmd.startswith("-", i)
    i += dash
    while i < len(cmd) and cmd[i] in " \t":
        i += 1
    word, quoted, start = "", False, i
    while i < len(cmd) and cmd[i] not in WORD_END:
        if cmd[i] in "'\"":
            end = cmd.find(cmd[i], i + 1)
            if end < 0:
                return None
            word, quoted, i = word + cmd[i + 1:end], True, end + 1
        elif cmd[i] == "\\":
            word, quoted, i = word + cmd[i + 1:i + 2], True, i + 2
        else:
            word, i = word + cmd[i], i + 1
    return (word, dash, quoted, i) if i > start else None


def _body_end(cmd, i, delim, dash, in_sub):
    """i 에서 시작하는 heredoc 본문 → (본문 끝, 이어 읽을 자리). 끝 표시를 못 찾으면 None."""
    while i < len(cmd):
        end = cmd.find("\n", i)
        end = len(cmd) if end < 0 else end
        line = cmd[i:end]
        text = line.lstrip("\t") if dash else line
        if text == delim:
            return i, end
        if in_sub and text.startswith(delim + ")"):   # $(…) 안에서는 「EOF)」도 끝이다(bash 동작)
            return i, end - len(text) + len(delim)
        i = end + 1
    return None


def visible(command):
    """셸이 값을 넣지 않는 글자를 빈칸으로 가린 글. 길이는 그대로다.
    shell_parse.py 로 옮기지 않는다. 큰따옴표 안을 남겨야 해서 mask_quotes 와 가리는 법이 반대다."""
    out = list(command)

    def hide(a, b):
        for k in range(a, min(b, len(out))):
            if out[k] != "\n":
                out[k] = " "

    def scan(i, stop, base):
        """[i, stop) 을 읽는다. base 는 바닥 자리: cmd(명령) · body(따옴표 없는 heredoc 본문)."""
        stack, pending = [base], []   # cmd · body · dq(큰따옴표) · sub($( … )) · par(그 안의 괄호) · bt(백틱)
        while i < stop:
            c, top = command[i], stack[-1]
            literal = top in ("dq", "body")   # 작은따옴표 · 주석 · heredoc 이 보통 글자인 자리
            if c == "\\":
                hide(i, i + 2)
                i += 2
            elif command.startswith("$(", i):
                stack.append("sub")
                i += 2
            elif c == "`":
                if "bt" in stack:
                    del stack[len(stack) - 1 - stack[::-1].index("bt"):]
                else:
                    stack.append("bt")
                i += 1
            elif c == '"' and top != "body":
                if top == "dq":
                    stack.pop()
                else:
                    stack.append("dq")
                i += 1
            elif literal:
                i += 1
            elif c == "'":
                ansi = i > 0 and command[i - 1] == "$"   # $'…' 안에서는 \' 가 끝이 아니다
                end = i + 1
                while end < stop and command[end] != "'":
                    end += 2 if ansi and command[end] == "\\" else 1
                hide(i + 1, min(end, stop))
                i = end + 1
            elif c == "#" and (i == 0 or command[i - 1] in WORD_START):
                end = command.find("\n", i, stop)
                end = stop if end < 0 else end
                hide(i, end)
                i = end
            elif command.startswith("<<<", i):
                i += 3
            elif command.startswith("<<", i):
                found = _delim(command, i + 2)
                if found:
                    pending.append((*found[:3], "sub" in stack))
                i = found[3] if found else i + 2
            elif c == "\n" and pending:
                i += 1
                for delim, dash, quoted, in_sub in pending:
                    ends = _body_end(command, i, delim, dash, in_sub)
                    if ends is None:
                        if quoted:   # 끝 표시가 없으면 셸은 끝까지 본문으로 읽는다
                            hide(i, stop)
                            i = stop
                        break
                    if quoted:
                        hide(i, ends[0])
                    else:
                        scan(i, ends[0], "body")
                    i = min(ends[1] + (command[ends[1]:ends[1] + 1] == "\n"), stop)
                pending = []
            else:
                if c == "(" and "sub" in stack:
                    stack.append("par")
                elif c == ")" and top in ("sub", "par"):
                    stack.pop()
                i += 1

    scan(0, len(command), "cmd")
    return "".join(out)


def names(command):
    """바로 뒤에 한글이 붙은 (변수 이름, 붙은 한글) 목록. 같은 이름은 한 번만 낸다."""
    found = {}
    for m in VAR.finditer(visible(command)):
        if m.group(1):
            found.setdefault(m.group(1), m.group(2))
    return list(found.items())


def notice(found):
    shown = " · ".join("$" + name for name, _ in found[:SHOWN])
    if len(found) > SHOWN:
        shown += f" 외 {len(found) - SHOWN}개"
    return (f"[var-hangul] {shown} 바로 뒤에 한글이 붙어 셸이 변수 이름을 잘못 읽는다. 값이 비었을 수 있다. "
            f"${{{found[0][0]}}}처럼 중괄호로 감싼다. 이 명령이 빈 값으로 쓰거나 보낸 것이 있으면 고친다.")


def main():
    command = json.loads(sys.stdin.buffer.read().decode("utf-8", errors="replace"))["tool_input"]["command"]
    found = names(command)
    out = str(len(found))
    if found:
        out += "\n" + json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "additionalContext": notice(found)}},
                                 ensure_ascii=False)
    sys.stdout.buffer.write((out + "\n").encode("utf-8"))


if __name__ == "__main__":
    try:
        main()
    except Exception:  # noqa: BLE001 — 알림 하나 때문에 명령이 서면 안 된다
        sys.exit(1)
