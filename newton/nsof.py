"""Newton Streamed Object Format, read (Apple's "Newton Formats").

decode(bytes) ==> the object, shown in Python as newton/objects.py says.
A soup copied off a Newton comes so (fromlog.py).
"""
import struct

from .objects import Array, Binary, Char, Magic, NIL, Symbol, TRUE, Word


def decode(data):
    if data[:1] != b"\x02":
        raise ValueError("not a Newton stream this can read")
    at, known = 1, []

    def take(n):
        nonlocal at
        if n < 0 or at + n > len(data):
            raise ValueError("the stream is cut short")
        at += n
        return data[at - n:at]

    def number():
        n = take(1)[0]
        return n if n < 255 else struct.unpack(">i", take(4))[0]

    def count():
        n = number()
        if not 0 <= n <= len(data) - at:        # (each takes a byte at least)
            raise ValueError("the stream is damaged")
        return n

    def add(o):
        known.append(o)
        return o

    def one(depth=0):
        if depth > 200:
            raise ValueError("the stream's objects are too deep")
        kind = take(1)[0]
        if kind == 0:
            r = number()
            if r & 3 == 0:
                return r >> 2
            if r & 3 == 3:
                return Magic(r >> 2)
            return None if r == NIL else True if r == TRUE else Word(r)
        if kind == 1:
            return Char(take(1).decode("mac-roman"))
        if kind == 2:
            return Char(chr(struct.unpack(">H", take(2))[0]))
        if kind == 3:
            n = count()
            o = add(Binary(None, b""))
            o.cls = one(depth + 1)
            o.data = take(n)
            return o
        if kind in (4, 5):
            n = count()
            o = add(Array(Symbol("array")))
            if kind == 4:
                o.cls = one(depth + 1)
            for _ in range(n):
                o.append(one(depth + 1))
            return o
        if kind == 6:
            n = count()
            o = add({})
            names = [one(depth + 1) for _ in range(n)]
            for k in names:
                if not isinstance(k, Symbol):
                    raise ValueError("the stream is damaged")
                o[k] = one(depth + 1)
            return o
        if kind == 7:
            return add(Symbol(take(count()).decode("mac-roman")))
        if kind == 8:
            return add(take(count()).decode("utf-16-be", "replace").rstrip("\0"))
        if kind == 9:
            n = number()
            if not 0 <= n < len(known):
                raise ValueError("the stream is damaged")
            return known[n]
        if kind == 10:
            return None
        if kind == 11:
            top, left, bottom, right = take(4)
            return add({Symbol("top"): top, Symbol("left"): left, Symbol("bottom"): bottom, Symbol("right"): right})
        raise ValueError("unknown kind %d in the stream" % kind)
    return one()
