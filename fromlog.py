#!/usr/bin/env python3
"""The collection package's samples out of a newton-re log or a mail (docs/in-depth.md).

Purpose
    On a newton-re build (the desktop, the reMarkable, the Boox, ...) the
    package prints each sample it keeps as one line of the log:
        "hwcollect: sample|WRITER|N|HAND|STYLE|INPUT|LICENCE|PROMPT|TIMES|x,y x,y ...;x,y ..."
    (Print's quotes around it; TIMES each stroke's "down,up", or "-"; the
    points in eighths of a pixel, the strokes separated by ";"; before
    2026-12-19 there were no TIMES).  On any Newton the samples can be mailed
    from the Action button, or copied into the Notepad and exported from
    there, as text (app.ns's hcFormat says how it is written: "hwcollect-mail
    3", then "@", "t", "m", "d", "b", "p", "s" and "+" lines; version 2 had
    no "p", version 1 no "m", "d" or "b" either).  This
    turns either into JSON, one sample a line, which training scripts read.
    The soup itself, copied off a Newton by newton-re's tools/dock/dock.py --soup
    HWCollect:cmrichmond -o FILE (an NSOF array of the entries; each
    stroke a 'stroke binary, four bytes a point, v then h, eighths of a
    pixel), is read as well.
Inputs
    One or more logs (newton.log, the output of a run), mails (the
    message's text, or a whole .eml/mbox file: its text parts are read)
    or soups (dock.py --soup's file).
Output
    JSON lines on stdout or -o: {"writer", "n", "hand", "style", "input",
    "licence", "text", "strokes": [[[x, y], ...], ...] (eighths of a pixel),
    "source": the log's file name}, and "strokeTimes": [[down, up] or null,
    ...], one a stroke, in ticks (a sixtieth of a second) after startTime,
    when the sample has them; from a mail, a note or a soup also
    "made" (minutes), "startTime", "endTime" (ticks), "device" {manufacturer,
    machineType, ROMversion, ROMstage, screenWidth, screenHeight,
    screenResolutionX, screenResolutionY, newtonre} and "bounds" (each
    word's [left, top, right, bottom]).  A sample written twice (the same
    writer and number in two logs) is kept once.  One that is damaged, cut
    short or under another licence is left out, and stderr says so.
Invocation
    python3 fromlog.py newton.log|mail.eml [more ...] [-o samples.jsonl]
"""
import argparse, json, os, re, struct, sys


from newton import nsof
from newton.objects import Symbol

LINE = re.compile(r'"?hwcollect: sample\|([^"\n]*)"?')
LICENCE = "CC BY 4.0"
DAMAGE = (ValueError, IndexError, TypeError, AttributeError, OverflowError)
MORE = re.compile(r'^[-0-9,;| ]*"?$')		# (the rest of a sample's times and points)


def skipped(why):
    print("fromlog.py: skipped: %s" % why, file=sys.stderr)


def whole(s):
    """The sample, if it is all there and may be used; a ValueError if not."""
    if s["licence"] != LICENCE:
        raise ValueError("its licence is not " + LICENCE)
    if not (isinstance(s["text"], str) and s["text"]):
        raise ValueError("it has no sentence")
    if not s["strokes"]:
        raise ValueError("it has no ink")
    if "strokeTimes" in s and len(s["strokeTimes"]) != len(s["strokes"]):
        raise ValueError("its strokes and their times do not match")
    return s


def joined(text):
    """The log with each sample's line whole again: a long line reaches the
    log in pieces of about 4 KB, other threads' lines (the window's "[rm]",
    Qt's warnings) between them, so a sample's line not yet closed by its
    quote takes the next lines that hold nothing but points, until its
    closing quote, the next sample or newton's next start."""
    out = []
    open_sample = None
    # (another thread's line can even start where a piece ends, with no line
    # break between: it is put on a line of its own)
    text = re.sub(r"(?<=[0-9, ;])(\[(?:rm|host)\] )", "\n\\1", text)
    for line in text.splitlines():
        if open_sample is not None:
            if MORE.match(line) and line.strip():
                open_sample += line
                if line.endswith('"'):
                    out.append(open_sample)
                    open_sample = None
                continue
            if not ("hwcollect: sample|" in line or line.startswith("--- ")):
                continue				# (another thread's line, in between: the
                                        # window's "[rm]", the reader's, even Qt's
                                        # own warnings; the rest can come ~1000
                                        # lines later)
            out.append(open_sample)		# (cut short by a new sample or a restart:
            open_sample = None			# kept as far as it got)
        if "hwcollect: sample|" in line and line.startswith('"') and not line.endswith('"'):
            open_sample = line
        else:
            out.append(line)
    if open_sample is not None:
        out.append(open_sample)
    return "\n".join(out)


def samples(text):
    for m in LINE.finditer(joined(text)):
        f = m.group(1).split("|")
        if len(f) not in (8, 9):
            continue
        try:
            yield whole(_logged(f))
        except DAMAGE as e:
            skipped("a sample of a log: %s" % e)


def _logged(f):
    """The sample of a log line's fields."""
    writer, n, hand, style, kind, licence, prompt = f[:7]
    strokes = []
    for s in f[-1].split(";"):
        pts = [[int(v) for v in p.split(",")] for p in s.split() if "," in p]
        if any(len(p) != 2 for p in pts):
            raise ValueError("a point is not x,y")
        if pts:
            strokes.append(pts)
    s = {"writer": writer, "n": int(n), "hand": hand, "style": style, "input": kind,
         "licence": licence, "text": prompt, "strokes": strokes}
    if len(f) == 9:
        s["strokeTimes"] = _times(f[7])
    return s


def _times(text):
    """Each stroke's "down,up" (ticks after the ink's start), or None for "-"."""
    return [[int(v) for v in t.split(",")] if "," in t else None for t in text.split()]


DEVICE = ("manufacturer", "machineType", "ROMversion", "ROMstage", "screenWidth", "screenHeight",
          "screenResolutionX", "screenResolutionY", "newtonre")


def _value(t):
    """A field of the mail's "m", "d" or "b" lines: a number, nothing (None) or the text."""
    if t == "":
        return None
    try:
        return int(t)
    except ValueError:
        try:
            return float(t)
        except ValueError:
            return t


def _number(t):
    return int(t) if t.lstrip("-").isdigit() else t


def _deltas(text):
    """The differences a stroke line holds (app.ns's Encode, reversed)."""
    out, i = [], 0
    while i < len(text):
        c = ord(text[i])
        if c == 33:
            z = (ord(text[i + 1]) - 63) * 64 + ord(text[i + 2]) - 63
            i += 3
        elif c == 34:
            z = ((ord(text[i + 1]) - 63) * 64 + ord(text[i + 2]) - 63) * 64 + ord(text[i + 3]) - 63
            i += 4
        else:
            z = c - 63
            i += 1
        out.append(z // 2 if z % 2 == 0 else -(z + 1) // 2)
    return out


def mail_texts(raw):
    """The text of a mail, or of each message of an mbox; anything else as it is."""
    head = raw[:2000]
    if not re.search(r"^(From |Received:|Return-Path:|Content-Type:|MIME-Version:|Subject:)", head, re.M):
        return [raw]
    import email, email.policy
    messages = re.split(r"\n(?=From \S+ )", raw) if raw.startswith("From ") else [raw]
    texts = []
    for m in messages:
        msg = email.message_from_string(m, policy=email.policy.default)
        for part in msg.walk():
            if part.get_content_type() == "text/plain":
                try:
                    texts.append(part.get_content())
                except (LookupError, ValueError):
                    pass
    return texts or [raw]


def mail_samples(text):
    """The samples of the mail format: "@", "t", "s", "+" lines after a
    "hwcollect-mail N" line (Print's quotes around a line, in a log, and a
    mail reader's "> ", are let be)."""
    sample, inside = None, False
    for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        line = line.strip().strip('"')
        while line.startswith(">"):
            line = line[1:].lstrip()
        start = re.match(r"hwcollect-mail [123]\b", line)
        if not (inside or start):
            continue
        try:
            if start:
                inside = True
                if sample:
                    raise ValueError("the text before it is cut short")
            elif line == "end" or line.startswith("@ "):
                done, sample = sample, None
                inside = line != "end"
                if inside:
                    f = line[2:].split("|")
                    if len(f) == 6:
                        sample = {"writer": f[0], "n": _number(f[1]), "hand": f[2], "style": f[3], "input": f[4],
                                  "licence": f[5], "text": "", "strokes": []}
                    else:
                        skipped("a sample of a mail: its first line is damaged")
                if done:
                    yield whole(done)
            elif sample:
                _line(sample, line)
        except DAMAGE as e:
            skipped("a sample of a mail: %s" % e)
            if start or not (line == "end" or line.startswith("@ ")):
                sample = None
    if sample:
        skipped("a sample of a mail: the text is cut short")


def _line(sample, line):
    """One line of the mail format put into its sample."""
    kind, _, rest = line.partition(" ")
    if kind == "t":
        sample["text"] = rest
    elif kind == "m":
        f = (rest.split(" ") + ["", "", ""])[:3]
        sample["made"], sample["startTime"], sample["endTime"] = (_value(v) for v in f)
    elif kind == "d":
        sample["device"] = dict(zip(DEVICE, (_value(v) for v in rest.split("|"))))
    elif kind == "b":
        sample.setdefault("bounds", []).extend(
            [_value(v) for v in r.split(",")] for r in rest.split() if r.count(",") == 3)
    elif kind == "p":
        sample.setdefault("strokeTimes", []).extend(_times(rest))
    elif kind in ("s", "+"):
        if kind == "s":
            first, _, rest = rest.partition(" ")
            x, y = (int(v) for v in first.split(","))
            sample["strokes"].append([[x, y]])
        stroke = sample["strokes"][-1]
        x, y = stroke[-1]
        d = _deltas(rest)
        if len(d) % 2:
            raise ValueError("a stroke is damaged")
        for k in range(0, len(d), 2):
            x, y = x + d[k], y + d[k + 1]
            stroke.append([x, y])


def soup_samples(data):
    """The samples in a soup's file (dock.py --soup's)."""
    entries = nsof.decode(data)
    if not isinstance(entries, list):
        raise ValueError("not a soup")
    for e in entries:
        if isinstance(e, dict) and e.get(Symbol("kind")) == Symbol("sample"):
            try:
                yield whole(_entry(e))
            except DAMAGE as x:
                skipped("a sample of a soup: %s" % x)


def _entry(e):
    """The sample of a soup's entry."""
    def get(k):
        return e.get(Symbol(k))
    strokes = []
    for b in get("strokes") or []:
        pts = [[h, v] for v, h in struct.iter_unpack(">hh", b.data)]
        if pts:
            strokes.append(pts)
    n = get("n")
    s = {"writer": get("writer"), "n": n if n is not None else get("made"),
         "hand": get("hand"), "style": get("style"), "input": get("input"),
         "licence": get("licence"), "text": get("prompt"), "strokes": strokes,
         "made": get("made"), "startTime": get("startTime"), "endTime": get("endTime")}
    if isinstance(get("strokeTimes"), list):
        s["strokeTimes"] = get("strokeTimes")
    d = get("device")
    if isinstance(d, dict):
        s["device"] = {k: (1 if d.get(Symbol(k)) is True else d.get(Symbol(k))) for k in DEVICE}
    b = get("bounds")
    if isinstance(b, list):
        s["bounds"] = [[r.get(Symbol(k)) for k in ("left", "top", "right", "bottom")]
                       for r in b if isinstance(r, dict)]
    json.dumps(s)                       # (a TypeError if something in it is no plain value)
    return s


def all_samples(raw):
    for s in samples(raw):
        yield s
    for text in mail_texts(raw):
        for s in mail_samples(text):
            yield s


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("logs", nargs="+")
    ap.add_argument("-o", "--output")
    a = ap.parse_args(argv)
    seen, lines = set(), []
    for path in a.logs:
        with open(path, "rb") as f:
            data = f.read()
        try:
            for s in soup_samples(data) if data[:1] == b"\x02" else all_samples(data.decode("utf-8", "replace")):
                key = (s["writer"], s["n"], s["text"])
                if key not in seen:
                    seen.add(key)
                    s["source"] = os.path.basename(path)
                    lines.append(json.dumps(s) + "\n")
        except DAMAGE as e:
            skipped("%s: %s" % (path, e))
    # (written when all is read, so that a failure leaves an older file as it was)
    if a.output:
        with open(a.output, "w", encoding="utf-8") as out:
            out.writelines(lines)
    else:
        sys.stdout.writelines(lines)
        sys.stdout.flush()
    count = len(lines)
    print("fromlog.py: %d samples" % count, file=sys.stderr)
    return 0 if count else 1


if __name__ == "__main__":
    sys.exit(main())
