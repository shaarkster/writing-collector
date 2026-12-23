#!/usr/bin/env python3
"""fromlog.py on a made-up log line (docs/in-depth.md, "Tests").
python3 test_fromlog.py"""
import contextlib, io, json, os, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fromlog

LOG = ('[host] something else\n'
       '"hwcollect: sample|123456123456|4|left|cursive|pen|CC BY 4.0|Hello, world.|8,16 24,32;40,48"\n'
       '"hwcollect: sample|123456123456|4|left|cursive|pen|CC BY 4.0|Hello, world.|8,16 24,32;40,48"\n'
       '"hwcollect: sample|broken"\n')


SPLIT = ('"hwcollect: sample|1|0|right|print|pen|CC BY 4.0|Split.|8,16 24,\n'
         '[rm] update gray 1,2 3x4\n'
         'reader: 5 ms: Ours read 1 strokes as "a"; Rosetta "a": logged\n'
         '32;40,48"\n')


def encode(samples):
    """app.ns's hcFormat:Encode, in Python (for the tests)."""
    lines = ["hwcollect-mail 3", "Handwriting samples ...", "under CC BY 4.0. ..."]
    def delta(d):
        z = 2 * d if d >= 0 else -2 * d - 1
        if z < 64:
            return chr(63 + z)
        if z < 4096:
            return "!" + chr(63 + z // 64) + chr(63 + z % 64)
        return '"' + chr(63 + z // 4096) + chr(63 + (z // 64) % 64) + chr(63 + z % 64)
    for s in samples:
        lines.append("@ %s|%s|%s|%s|%s|%s" % (s["writer"], s["n"], s["hand"], s["style"], s["input"], s["licence"]))
        lines.append("t " + s["text"])
        lines.append("m %d %d %d" % (s["made"], s["startTime"], s["endTime"]))
        lines.append("d " + "|".join("" if s["device"][k] is None else str(s["device"][k]) for k in fromlog.DEVICE))
        line = "b"
        for r in s["bounds"]:
            if len(line) >= 56:
                lines.append(line)
                line = "b"
            line += " %d,%d,%d,%d" % tuple(r)
        lines.append(line)
        line = "p"
        for t in s["strokeTimes"]:
            if len(line) >= 56:
                lines.append(line)
                line = "p"
            line += " %d,%d" % tuple(t) if t else " -"
        lines.append(line)
        for st in s["strokes"]:
            line = "s %d,%d " % tuple(st[0])
            for (x0, y0), (x, y) in zip(st, st[1:]):
                if len(line) >= 70:
                    lines.append(line)
                    line = "+ "
                line += delta(x - x0) + delta(y - y0)
            lines.append(line)
    lines.append("end")
    return "\r".join(lines) + "\r"


SAMPLE = {"writer": "123456123456", "n": 7, "hand": "right", "style": "print", "input": "pen",
          "licence": "CC BY 4.0", "text": "Big jumps, and 3 small ones.",
          "made": 65839210, "startTime": 18393412, "endTime": 18394120,
          "device": {"manufacturer": 16777216, "machineType": 268447744, "ROMversion": 131074, "ROMstage": 32768,
                     "screenWidth": 320, "screenHeight": 480, "screenResolutionX": 85, "screenResolutionY": 85,
                     "newtonre": None},
          "bounds": [[10 * i, 20, 10 * i + 40, 60] for i in range(9)],
          "strokes": [[[800, 1600], [800, 1600], [831, 1569], [1000, 1569], [5000, 2]] + [[5000 + 3 * i, 2 + i] for i in range(80)],
                      [[8, 8]]],
          "strokeTimes": [[0, 41], None]}


class FromLog(unittest.TestCase):
    def test_mail(self):
        text = encode([SAMPLE])
        self.assertTrue(all(len(l) < 76 and all(32 <= ord(c) < 127 for c in l) for l in text.split("\r")))
        got = list(fromlog.all_samples(text))
        self.assertEqual(len(got), 1)
        self.assertEqual(got[0]["strokes"], SAMPLE["strokes"])
        self.assertEqual((got[0]["text"], got[0]["n"], got[0]["writer"]), (SAMPLE["text"], 7, SAMPLE["writer"]))
        for k in ("made", "startTime", "endTime", "device", "bounds", "strokeTimes"):
            self.assertEqual(got[0][k], SAMPLE[k], k)

    def test_note(self):
        """A note copied into the Notepad, exported as text (its title
        first, line breaks as the desktop writes them)."""
        text = "Handwriting samples (1) - Writing Collector\r\n" + encode([SAMPLE]).replace("\r", "\r\n")
        got = list(fromlog.all_samples(text))
        self.assertEqual(len(got), 1)
        self.assertEqual(got[0]["strokes"], SAMPLE["strokes"])
        self.assertEqual(got[0]["bounds"], SAMPLE["bounds"])

    def test_version1(self):
        text = encode([SAMPLE]).replace("hwcollect-mail 3", "hwcollect-mail 1")
        text = "\r".join(l for l in text.split("\r") if not l[:2] in ("m ", "d ", "b ", "p ") and l != "b")
        got = list(fromlog.all_samples(text))
        self.assertEqual(got[0]["strokes"], SAMPLE["strokes"])
        self.assertNotIn("device", got[0])

    def test_version2(self):
        """No stroke times before version 3."""
        text = encode([SAMPLE]).replace("hwcollect-mail 3", "hwcollect-mail 2")
        got = list(fromlog.all_samples("\r".join(l for l in text.split("\r") if l[:2] != "p ")))
        self.assertEqual(got[0]["bounds"], SAMPLE["bounds"])
        self.assertNotIn("strokeTimes", got[0])

    def test_many_times(self):
        times = [[40 * i, 40 * i + 25] if i % 7 else None for i in range(90)]
        s = dict(SAMPLE, strokes=[[[8 * i, 8]] for i in range(90)], strokeTimes=times)
        text = encode([s])
        self.assertTrue(all(len(l) < 76 for l in text.split("\r")))
        self.assertEqual(list(fromlog.all_samples(text))[0]["strokeTimes"], times)

    def test_line_times(self):
        line = LOG.splitlines()[1].replace("world.|", "world.|0,12 -|")
        s = list(fromlog.samples(line))[0]
        self.assertEqual(s["strokeTimes"], [[0, 12], None])
        self.assertEqual(s["strokes"], [[[8, 16], [24, 32]], [[40, 48]]])

    def test_mail_file(self):
        import email.message
        m = email.message.EmailMessage()
        m["Subject"] = "1 handwriting samples"
        m["From"] = "newton@example.com"
        m.set_content(encode([SAMPLE]).replace("\r", "\n"), cte="quoted-printable")
        got = list(fromlog.all_samples(m.as_string()))
        self.assertEqual(len(got), 1)
        self.assertEqual(got[0]["strokes"], SAMPLE["strokes"])

    def test_split(self):
        s = list(fromlog.samples(SPLIT))[0]
        self.assertEqual(s["strokes"], [[[8, 16], [24, 32]], [[40, 48]]])

    def test_line(self):
        s = list(fromlog.samples(LOG))[0]
        self.assertEqual(s["text"], "Hello, world.")
        self.assertEqual(s["strokes"], [[[8, 16], [24, 32]], [[40, 48]]])
        self.assertEqual((s["writer"], s["n"], s["hand"], s["style"], s["input"]),
                         ("123456123456", 4, "left", "cursive", "pen"))

    def test_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "newton.log")
            open(path, "w").write(LOG)
            out = os.path.join(tmp, "out.jsonl")
            self.assertEqual(fromlog.main([path, path, "-o", out]), 0)
            lines = open(out).read().splitlines()
            self.assertEqual(len(lines), 1)
            self.assertEqual(json.loads(lines[0])["source"], "newton.log")


class Damaged(unittest.TestCase):
    GOOD = "@ 1|%d|right|print|pen|CC BY 4.0\nt Hello.\np 0,5\ns 8,16 AA\n"

    def read(self, text):
        with contextlib.redirect_stderr(io.StringIO()) as err:
            found = [s["n"] for s in fromlog.mail_samples("hwcollect-mail 3\n" + text)]
        return found, err.getvalue().count("skipped")

    def test_the_others_are_kept(self):
        g = self.GOOD
        for bad in ("s 8;16 AA", "s 8,16 !", "s 8,16 A", "p 1,x", "p 0,5 6,9", "+ AA\ns"):
            with self.subTest(bad):
                self.assertEqual(self.read(g % 0 + g % 1 + bad + "\n" + g % 2 + "end\n"), ([0, 2], 1))

    def test_licence(self):
        self.assertEqual(self.read(self.GOOD % 0 + (self.GOOD % 1).replace("CC BY 4.0", "mine") + "end\n"), ([0], 1))

    def test_cut_short(self):
        g = self.GOOD
        self.assertEqual(self.read(g % 0 + g % 1), ([0], 1))
        self.assertEqual(self.read(g % 0 + "hwcollect-mail 3\n" + g % 1 + "end\n"), ([1], 1))

    def test_an_older_file_stays(self):
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stderr(io.StringIO()):
            out = os.path.join(d, "out")
            with open(out, "w") as f:
                f.write("old")
            with self.assertRaises(OSError):
                fromlog.main([os.path.join(d, "none"), "-o", out])
            with open(out) as f:
                self.assertEqual(f.read(), "old")
            bad = os.path.join(d, "bad")
            with open(bad, "wb") as f:
                f.write(b"\x02\x05\x7f")
            self.assertEqual(fromlog.main([bad, "-o", out]), 1)


if __name__ == "__main__":
    unittest.main()
