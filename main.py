"""Astral Age — entry point.

Copies the pre-rendered keyframes sheet (keyframes.jpg) to the output
directory as entry.png and prints its path. Standard library only.
"""
import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    out = os.path.join(out_dir, "entry.png")
    os.makedirs(out_dir, exist_ok=True)
    src = os.path.join(here, "keyframes.jpg")
    shutil.copyfile(src, out)
    print(out)


if __name__ == "__main__":
    main()
