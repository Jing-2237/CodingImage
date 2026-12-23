"""按绘制顺序完成全部或前几步。重用已有图层时，按依赖关系更新倒影。"""

import argparse
from pathlib import Path

from build import LAYERS, approve, compose, enter, file, lock, run, sha


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("rebuild"), help="new or empty folder")
    parser.add_argument("--through", type=int, choices=range(1, len(LAYERS)+1), default=len(LAYERS))
    parser.add_argument("--reuse", type=Path, help="layers/ folder of a previous run")
    parser.add_argument("--redo", nargs="+", choices=[x["id"] for x in LAYERS], default=[])
    args = parser.parse_args()
    if args.out.exists() and (not args.out.is_dir() or any(args.out.iterdir())):
        parser.error("Choose a new or empty output directory.")
    if args.reuse and not args.reuse.is_dir():
        parser.error("--reuse expects an existing layers/ folder.")
    if args.redo and not args.reuse:
        parser.error("--redo requires --reuse.")
    if args.reuse:
        args.reuse = args.reuse.resolve()

    enter(args.out)
    changed = set(args.redo)
    matched = 0
    for spec in LAYERS[:args.through]:
        n, name = spec["number"], spec["id"]
        previous = args.reuse / file(n).name if args.reuse else None
        if (not previous or not previous.exists() or name in changed
                or changed.intersection(spec["depends_on"])):
            print("DRAW", n, name, flush=True)
            run(n)
            approve()
            changed.add(name)
        else:
            checksum = previous.with_suffix(".sha256")
            expected = checksum.read_text().strip() if checksum.exists() else spec["sha256"]
            lock(n, previous, expected)
        matched += sha(file(n)) == spec["sha256"]
    if args.through < len(LAYERS):
        compose(args.through).convert("RGB").save("garden.png")
    print("Matching original PNGs", matched, "/", args.through)


if __name__ == "__main__":
    main()
