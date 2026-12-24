#!/usr/bin/env python3
"""The package builder's tests: newton/ and build.py (docs/in-depth.md, "Tests").
python3 test_newton.py"""
import os, struct, tempfile, unittest, zlib

import build
from newton import nsof
from newton.objects import Array, Binary, Magic, Symbol, pack, unpack
from newton.script import ScriptError, Source

S = Symbol


def function(text):
    return Source("f := %s;" % text).value("f")


def code(f):
    return f[S("instructions")].data.hex(" ")


class Script(unittest.TestCase):
    def test_values(self):
        s = Source('''// a remark
            a := {n: -2, s: "caf\\u00e9\\n", y: '|a b|, l: ['x, nil, true], c: [|Array|: 1], p: @protoApp, o: b, j: vjCenterH + vjCenterV};
            b := {up: nil}; /* another */''')
        a = s.value("a")
        self.assertEqual([a[S("n")], a[S("s")], a[S("y")], list(a[S("l")]), a[S("p")], a[S("j")]],
                         [-2, "caf\u00e9\r", S("A B"), [S("x"), None, True], Magic(157), 6])
        self.assertIs(a[S("O")], s.value("b"))

    # by hand from the byte codes' published description
    def test_codes(self):
        f = function("func(a, b) a + 2 * b")
        self.assertEqual(code(f), "7b 27 00 08 7c c7 00 07 c0 02")
        self.assertEqual(f[S("numArgs")], 2)
        self.assertIsNone(f[S("argFrame")])
        self.assertEqual(code(function("func(a) if a then 1")), "7b 6f 00 08 24 5f 00 09 22 02")
        self.assertEqual(code(function("func(a) begin local b := a; b.x := nil; end")), "7b a4 7c 18 22 99 02")
        self.assertEqual(code(function("func() :Go(1)")), "24 03 18 39 02")
        self.assertEqual(code(function("func() inherited:?Go()")), "18 50 02")

    def test_closure(self):
        f = function("func(a) begin local g := func(b) a + b; call g with (1) end")
        self.assertIn(S("a"), f[S("argFrame")])
        inner = next(x for x in f[S("literals")] if isinstance(x, dict))
        self.assertEqual([str(k) for k in inner[S("argFrame")]], ["_nextArgFrame", "_parent", "_implementor"])
        plain = function("func() func(b) b")
        self.assertIsNone(next(x for x in plain[S("literals")] if isinstance(x, dict))[S("argFrame")])

    def test_refused(self):
        for text, why in (("a := 1;\nb := ;", "line 2"), ("a := func() loop 1;", "not understood"), ("a := b;", "b is not defined"),
                          ("a := [a];", "made of itself"), ("a := @protoNone;", "protoNone"), ('a := "\\q";', "escape"),
                          ("a := 1; a := 2;", "twice"), ("a := {b: 1, B: 2};", "twice"), ("a := 1.5;", "line 1"),
                          ("a := func(i) for i := 0 to 1 do func() i;", "for's variable")):
            with self.subTest(text), self.assertRaisesRegex(ScriptError, why):
                Source(text).value("a")

    def test_picture(self):
        def png(depth, color, rows):
            def chunk(k, b):
                return struct.pack(">I", len(b)) + k + b + struct.pack(">I", zlib.crc32(k + b))
            return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 9, 2, depth, color, 0, 0, 0)) \
                + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b"")
        black = bytes([0x80, 0x80, 0, 0]) + bytes([0x7F, 0, 0, 0])
        one = bytes([0, 0x7F, 0]) + bytes([0, 0x80, 0x80])
        grey = bytes([0, 0] + [255] * 7 + [0]) + bytes([1, 255, 1] + [0] * 7)     # (the second: each less the one before)
        with tempfile.TemporaryDirectory() as d:
            for name, data, want in (("1", png(1, 0, one), black), ("8", png(8, 0, grey), None)):
                with open(os.path.join(d, name + ".png"), "wb") as f:
                    f.write(data)
                b = Source("a := bitmap('bits, \"%s.png\");" % name, d).value("a")
                self.assertEqual(b.data[:16].hex(), "00000000000400000000000000020009")
                if want:
                    self.assertEqual(b.data[16:], want)
                else:
                    self.assertEqual(b.data[16:], bytes([0x80, 0x80, 0, 0, 0x7F, 0x80, 0, 0]))


class Packages(unittest.TestCase):
    def test_about_version(self):
        with open(os.path.join(os.path.dirname(os.path.abspath(build.__file__)), "src", "app.ns"), encoding="utf-8") as f:
            self.assertIn("Version %d. Copyright" % build.VERSION, f.read())

    def test_guide_version(self):
        with open(os.path.join(os.path.dirname(os.path.abspath(build.__file__)), "docs", "user-guide.md"), encoding="utf-8") as f:
            self.assertIn("For version %d of the Writing Collector." % build.VERSION, f.read())

    def test_round(self):
        shared = "twice"
        o = {S("a"): [1, -1, None, True, Magic(3)], S("b"): shared, S("c"): {S("_proto"): Magic(5), S("d"): shared},
             S("e"): Binary(S("bits"), b"12345"), S("f"): Array(S("odd"), [S("A")])}
        o[S("me")] = o
        data = pack(o, "T:x", "c", "i", 2, 7)
        head, back = unpack(data)
        self.assertEqual((head["name"], head["copyright"], head["version"], head["date"], head["size"]),
                         ("T:x", "c", 2, 7, len(data)))
        self.assertIs(back[S("me")], back)
        self.assertEqual(list(back[S("a")]), o[S("a")])
        self.assertEqual((back[S("e")].data, back[S("e")].cls, back[S("f")].cls), (b"12345", S("bits"), S("odd")))
        self.assertIs(back[S("b")], back[S("c")][S("d")])

    def test_the_package(self):
        lines = build.prompts(os.path.join(build.HERE, "prompts.txt"))
        data = build.package(lines)
        self.assertEqual(data, build.package(lines))
        head, part = unpack(data)
        self.assertEqual((head["name"], head["size"]), (build.NAME, len(data)))
        packed = part[S("theForm")][S("prompts")].data
        self.assertEqual(struct.unpack_from(">I", packed)[0], len(lines))
        at = struct.unpack_from(">I", packed, 4 * len(lines))[0]
        self.assertEqual(packed[at:-1].decode(), lines[-1])


class Streams(unittest.TestCase):
    def test_decode(self):
        # [{a: 1, b: "x"}, the same frame again, 'a, -1, a two-byte binary]
        data = bytes.fromhex("02 05 05 06 02 07 01 61 07 01 62 00 04 08 04 00 78 00 00 09 01 09 02 00 ff ff ff ff fc 03 02 09 03 01 02")
        a = nsof.decode(data)
        self.assertEqual(a[0], {S("a"): 1, S("b"): "x"})
        self.assertIs(a[1], a[0])
        self.assertEqual((a[2], a[3], a[4].cls, a[4].data), (S("a"), -1, S("b"), b"\1\2"))
        for n in range(len(data)):
            with self.assertRaises(ValueError):
                nsof.decode(data[:n])


class Prompts(unittest.TestCase):
    def test_not_to_ask(self):
        never = build.not_to_ask()
        for bad in ("He killed it.", "The Savages came", "It was a good lay.", "Drunk again"):
            self.assertTrue(never.search(bad), bad)
        for good in ("Buy glasses", "Our skilled class", "Essex, Sussex", "A good layer of paint"):
            self.assertFalse(never.search(good), good)
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "p.txt")
            with open(path, "w") as f:
                f.write("A fine day.\nHe killed it.\n")
            with self.assertRaises(SystemExit):
                build.prompts(path)
        self.assertGreater(len(build.prompts(os.path.join(build.HERE, "prompts.txt"))), 2000)


if __name__ == "__main__":
    unittest.main()
