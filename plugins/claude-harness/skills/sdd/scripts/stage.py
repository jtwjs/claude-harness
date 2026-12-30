#!/usr/bin/env python3
"""지금 하는 단계를 적거나 지운다(하네스 레포 ADR-137). 훅과 게이트가 기록에 이 단계를 남긴다.

  python3 stage.py <설계 | 계획 | 구현 | 리뷰 | 회고 | 마무리> [--do '<할 일>'] [--why '<이유>']
      지금 브랜치의 단계를 적는다. 같은 단계여도 다시 적어 「어긋나 보임」 표시를 지운다
      할 일과 이유는 작업 기록에 한 줄씩 남는다(ADR-138). 안 넘기면 「할 일 없음」 · 「이유 없음」이다. 비밀값으로 보이는 글은 「가림」이 된다
  python3 stage.py 끝
      단계 파일을 지운다. 할 일과 이유는 받지 않는다

단계의 차례는 따지지 않는다. 앞 단계로 돌아갈 때도 같은 명령을 쓴다.
단계 이름이 맞으면 나머지 인자의 꼴이 틀려도 단계는 적는다. 모르는 인자는 버리고 옵션 이름만 알린다. 넘긴 글은 어디에도 내지 않는다.
틀리면: 기록의 단계만 틀리고 하던 일은 안 멈춘다.
종료 코드: 늘 0. 부른 쪽이 && 로 이은 일이 멈추지 않게 한다. 모르는 이름이거나 못 적었으면 표준 오류에 한 줄을 낸다
"""
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True   # 설치 폴더에 __pycache__ 를 남기지 않는다
sys.path.append(str(Path(__file__).resolve().parents[3] / "hooks" / "lib"))
import stage_file  # noqa: E402

END = "끝"
DO, WHY = "--do", "--why"
OPTION = re.compile(r"--[A-Za-z][A-Za-z0-9-]{0,30}")   # 이 꼴이 아니면 옵션 이름이 아니라 넘긴 글일 수 있어 알리지 않는다


def read_options(args):
    """→ ({옵션: 글}, 버린 것의 이름). 이름 없이 버린 것은 「이름 없는 인자」다."""
    said, dropped = {DO: "", WHY: ""}, []
    args = list(args)
    while args:
        word = args.pop(0)
        value = args.pop(0) if word.startswith("--") and "=" not in word and args and args[0] not in said else ""
        if word in said:
            said[word] = value
        else:
            name = word.split("=", 1)[0]
            dropped.append(name if OPTION.fullmatch(name) else "이름 없는 인자")
    return said, dropped


def main(args):
    word = args[0] if args else None
    if word == END:
        if stage_file.clear("."):
            print("단계 파일을 지웠다")
        else:
            print("단계 파일을 못 지웠다. 하던 일은 그대로 한다", file=sys.stderr)
    elif word in stage_file.STAGES:
        said, dropped = read_options(args[1:])
        if dropped:
            print(f"못 알아본 인자를 버렸다: {' · '.join(dict.fromkeys(dropped))}. 쓰는 꼴: {DO} '<할 일>' {WHY} '<이유>'", file=sys.stderr)
        if stage_file.write(".", word, "command", said[DO], said[WHY]):
            print(f"단계: {word}")
        else:
            lost = " 할 일과 이유도 못 남겼다." if any(text.strip() for text in said.values()) else ""
            print(f"단계를 못 적었다.{lost} 하던 일은 그대로 한다", file=sys.stderr)
    else:
        print(f"단계를 안 적었다. 첫 인자로 이름 하나를 준다: {' · '.join((*stage_file.STAGES, END))}", file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1:])
