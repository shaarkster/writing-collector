#!/usr/bin/env python3
"""Test it all (docs/in-depth.md, "Tests").

Purpose
    test_newton.py (the package builder), test_fromlog.py (the reader) and
    build.py: these need nothing but this directory.
    With --newton-re, a built checkout of the newton-re project, the app is
    used in a Newton as well, without a window: demo/hwcollect.ns uses it as
    a writer does and demo_check.py compares what comes out; then
    demo/beam-send.ns beams samples to a second Newton (demo/beam-receive.ns);
    demo/hwcollect-dock.ns has the soup copied off, which fromlog.py reads.
Output
    A line a step; the whole output of a step that fails; status 0 if all passed.
Invocation
    python3 run_tests.py [--newton-re DIR]
"""
import argparse, concurrent.futures, os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))

HELPERS = ("common.ns", "walkhelpers.ns", "apphelpers.ns", "penhelpers.ns")
# a MessagePad 120/130, a 2x00, an eMate (or a 2x00 turned), a tablet
SIZES = ("240x320", "320x480", "480x320", "438x584")


def step(name, cmd, env, seconds, want=(), avoid=None):
    try:
        r = subprocess.run(cmd, env=env, cwd=HERE, timeout=seconds, stdin=subprocess.DEVNULL,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        out, status = r.stdout.decode("utf-8", "replace"), r.returncode
    except subprocess.TimeoutExpired as e:
        out, status = (e.stdout or b"").decode("utf-8", "replace"), "no end after %d s" % seconds
    missing = [w for w in want if not re.search(w, out)]
    bad = re.search(avoid, out) if avoid else None
    if status == 0 and not missing and not bad:
        print("passed: " + name, flush=True)
        return
    print(out)
    sys.exit("FAILED: %s (status %s%s%s)" % (name, status, "; not found: %s" % missing if missing else "",
                                            "; found: %s" % bad.group(0) if bad else ""))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--newton-re")
    a = ap.parse_args()
    env = dict(os.environ, NEWTON_SILENT="1")
    env.pop("DISPLAY", None)            # (newton without a window)
    py = sys.executable
    step("the package builder's tests", [py, "test_newton.py"], env, 60)
    step("the reader's tests", [py, "test_fromlog.py"], env, 60)
    with tempfile.TemporaryDirectory() as tmp:
        step("the package built", [py, "build.py", "-o", os.path.join(tmp, "HWCollect.pkg")], env, 60)
    if not a.newton_re:
        print("not tried: the app in a Newton (--newton-re)")
        return 0
    root = os.path.abspath(a.newton_re)
    newton = os.path.join(root, "build", "host", "host", "newton")
    if not os.path.isfile(newton):
        sys.exit("run_tests.py: no newton at %s: build newton-re first" % newton)
    with tempfile.TemporaryDirectory() as tmp:
        for name in HELPERS:
            shutil.copy(os.path.join(root, "src", "host", "demo", name), tmp)
        for name in ("hwcollect.ns", "hwcollect-dock.ns", "sizes.ns", "beam-send.ns", "beam-receive.ns"):
            shutil.copy(os.path.join(HERE, "demo", name), tmp)
        pkg, store, soup = (os.path.join(tmp, n) for n in ("HWCollect.pkg", "hwcollect.store", "soup.nsof"))
        step("the package built for it", [py, "build.py", "-o", pkg], env, 60)
        step("the app used", [py, "demo_check.py", "--", newton, "--display", "320x480", "--erase", "--store", store,
                              "--headless", "60", "--package", pkg, "--script", os.path.join(tmp, "hwcollect.ns")],
             env, 90,
             (r"hwcollect: sample\|\d+\|0\|right\|print\|pen\|CC BY 4\.0\|[^|]+\|\d+,\d+[^|]*\|\d+,\d+",
              r"hwcollect: done, 0 failed", r"the mail matches the log", r"every stroke has its times",
              r"the note matches the log"), "FAILED|waited in vain")
        def pages(size):
            own = os.path.join(tmp, "sizes-%s.store" % size)
            shutil.copy(store, own)
            step("the pages at " + size, [newton, "--display", size, "--store", own, "--serial-port", "0",
                                          "--headless", "80", "--script", os.path.join(tmp, "sizes.ns")],
                 env, 90, (r"sizes: done, 0 failed", r"about read to its end: ok"), "FAILED|waited in vain")
        with concurrent.futures.ThreadPoolExecutor(4) as pool:
            list(pool.map(pages, SIZES))
        step("samples beamed to another Newton",
             [py, os.path.join(root, "tools", "host", "twonewtons.py"), newton, "--seconds", "100",
              "--first", os.path.join(tmp, "beam-receive.ns"), "--second", os.path.join(tmp, "beam-send.ns"),
              "--newton-arg=--package", "--newton-arg=" + pkg,
              "--expect-first", "beam-receive: done", "--expect-second", "beam-send: done"],
             env, 120, (r"both ended as expected",), "FAILED|waited in vain")
        step("the soup copied off", [py, os.path.join(root, "tools", "dock", "dock.py"), "--soup", "HWCollect:cmrichmond",
                                     "-o", soup, "--spawn", newton, "--serial-port", "0", "--store", store,
                                     "--headless", "120", "--script", os.path.join(tmp, "hwcollect-dock.ns")],
             env, 180, (r"dock\.py: 3 entries of HWCollect:cmrichmond written", r"hwcollect-dock: done"), "waited in vain")
        step("the soup read back", [py, "fromlog.py", soup], env, 30, (r'"n": 0\b', r'"n": 99\b', r"fromlog\.py: 2 samples"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
