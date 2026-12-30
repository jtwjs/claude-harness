#!/usr/bin/env python3
"""지금 하는 단계를 적거나 지운다(하네스 레포 ADR-137). 훅과 게이트가 기록에 이 단계를 남긴다.

  python3 stage.py <설계 | 계획 | 구현 | 리뷰 | 회고 | 마무리>   지금 브랜치의 단계를 적는다. 같은 단계여도 다시 적어 「어긋나 보임」 표시를 지운다
  python3 stage.py 끝                                          단계 파일을 지운다

단계의 차례는 따지지 않는다. 앞 단계로 돌아갈 때도 같은 명령을 쓴다.
틀리면: 기록의 단계만 틀리고 하던 일은 안 멈춘다.
종료 코드: 늘 0. 부른 쪽이 && 로 이은 일이 멈추지 않게 한다. 모르는 이름이거나 못 적었으면 표준 오류에 한 줄을 낸다
"""
import sys
from pathlib import Path

sys.dont_write_bytecode = True   # 설치 폴더에 __pycache__ 를 남기지 않는다
sys.path.append(str(Path(__file__).resolve().parents[3] / "hooks" / "lib"))
import stage_file  # noqa: E402

END = "끝"


def main(args):
    word = args[0] if len(args) == 1 else None
    if word == END:
        if stage_file.clear("."):
            print("단계 파일을 지웠다")
        else:
            print("단계 파일을 못 지웠다. 하던 일은 그대로 한다", file=sys.stderr)
    elif word in stage_file.STAGES:
        if stage_file.write(".", word, "command"):
            print(f"단계: {word}")
        else:
            print("단계를 못 적었다. 하던 일은 그대로 한다", file=sys.stderr)
    else:
        print(f"단계를 안 적었다. 이름 하나만 준다: {' · '.join((*stage_file.STAGES, END))}", file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1:])
