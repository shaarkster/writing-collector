#!/usr/bin/env python3
"""Build the Writing Collector's package (docs/in-depth.md).

Purpose
    Makes HWCollect.pkg, a NewtonOS 2.x application package, from src/ and
    prompts.txt.  The prompts are packed into one binary: a big-endian
    count, the offset of each prompt, then the prompts as one-byte text,
    each ended by a zero byte - the application takes one out with
    ExtractCString when it is shown, so 2,909 prompts cost ~110 KB, not
    ~250 KB of strings.  newton/script.py compiles the source,
    newton/objects.py lays the package out.
Inputs
    src/app.ns, the pictures beside it, prompts.txt.  Python 3.9 or later
    and nothing else.
Output
    The package file (-o, default build/HWCollect.pkg); the same source
    gives the same bytes.
Invocation
    python3 build.py [-o OUT.pkg]
"""
import argparse, os, re, shutil, struct, sys, tempfile

from newton.objects import pack
from newton.script import ScriptError, Source

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = "HWCollect:cmrichmond"
COPYRIGHT = "Writing Collector; the collected writing CC BY 4.0"
INFO = "Writing Collector"
VERSION = 1
DATE = 3880828800        # 2026-12-23, in seconds from 1904: fixed, so a build can be repeated


def not_to_ask():
    """==> a pattern of the words no prompt may have (words/not-to-ask.txt)."""
    with open(os.path.join(HERE, "words", "not-to-ask.txt"), encoding="utf-8") as f:
        words = [w for line in f if not line.startswith("#") for w in line.split()]
    return re.compile(r"(?<![A-Za-z])(?:%s)(?![A-Za-z])" % "|".join(re.escape(w).replace(r"\*", "[a-z]*").replace("_", " ") for w in words), re.I)


def prompts(path):
    out, never = [], not_to_ask()
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line.strip() or line.startswith("#"):
                continue
            if "|" in line:
                sys.exit("build.py: a prompt may not hold '|': %s" % line)
            if any(ord(c) > 126 or ord(c) < 32 for c in line):
                sys.exit("build.py: a prompt must be plain ASCII: %s" % line)
            if never.search(line):
                sys.exit("build.py: a word nobody is asked to write (words/not-to-ask.txt): %s" % line)
            out.append(line)
    return out


def prompts_binary(lines):
    """count, then each prompt's offset from the binary's start, then the
    prompts, zero-ended: all words big-endian (ExtractLong)."""
    head = 4 + 4 * len(lines)
    offsets, text = [], b""
    for t in lines:
        offsets.append(head + len(text))
        text += t.encode("ascii") + b"\0"
    return struct.pack(">%dI" % (1 + len(lines)), len(lines), *offsets) + text


def package(lines):
    """==> the package's bytes, with these prompts."""
    with tempfile.TemporaryDirectory() as tmp:
        tree = os.path.join(tmp, "src")
        shutil.copytree(os.path.join(HERE, "src"), tree)
        with open(os.path.join(tree, "prompts.bin"), "wb") as f:
            f.write(prompts_binary(lines))
        with open(os.path.join(tree, "app.ns"), encoding="utf-8") as f:
            part = Source(f.read(), tree).value("part")
    return pack(part, NAME, COPYRIGHT, INFO, VERSION, DATE)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("-o", "--output", default=os.path.join(HERE, "build", "HWCollect.pkg"))
    a = ap.parse_args()
    lines = prompts(os.path.join(HERE, "prompts.txt"))
    try:
        data = package(lines)
    except (ScriptError, OSError, ValueError) as e:
        sys.exit("build.py: %s" % e)
    os.makedirs(os.path.dirname(os.path.abspath(a.output)), exist_ok=True)
    with open(a.output, "wb") as f:
        f.write(data)
    print("build.py: %d prompts, %d bytes -> %s" % (len(lines), len(data), a.output))
    return 0


if __name__ == "__main__":
    sys.exit(main())
