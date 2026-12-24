# Writing Collector

A small app for Apple Newtons that collects samples of handwriting. It shows a
short sentence, you copy it with the pen, and it keeps the ink together with
the sentence. The samples can teach handwriting readers to read more people.

It is one ordinary NewtonOS 2 package, meant for MessagePads, the eMate, the
Einstein emulator and newton-re. It has been tried in Einstein and newton-re,
not yet on a real Newton.

![Three pages of the app: agreeing, choosing how to write, and a sentence copied out](docs/writing-collector.png)

- [User guide](docs/user-guide.md): how to use it, step by step, with pictures.
- [About the Writing Collector](docs/about.md): what it does and why, your
  choice and your privacy.
- [In depth](docs/in-depth.md): what is kept, the formats, the tests.

## Get it

The package, `HWCollect.pkg`, and the user guide as a PDF are with each
[release](https://github.com/shaarkster/writing-collector/releases).

## Status

The app is **new, and not yet tried on a real Newton**. It is a hobby project, not a commercial product: it is
provided as is, without any warranty (see the [licence](LICENSE)), and there is
no promise of support. Reports are welcome, and are looked at as time allows.

## Build it

You need Python 3.9 or later, and nothing else:

    python3 build.py                 # makes build/HWCollect.pkg
    python3 run_tests.py             # tests the builder and the reader

Install the package as you would any other.

## Read the samples

    python3 fromlog.py notes.txt mail.eml -o samples.jsonl

One sample a line, as JSON: the sentence, every stroke's points and times, and
how it was written.

## What is here

| | |
|---|---|
| `src/` | the app, in NewtonScript, and its icon |
| `prompts.txt` | the sentences; made by `makeprompts.py`, not edited by hand |
| `own-sentences.txt`, `words/` | what `makeprompts.py` uses besides the books; `words/not-to-ask.txt` lists what nobody is asked to write |
| `build.py`, `newton/` | makes the package: a NewtonScript compiler and a package writer |
| `fromlog.py` | reads samples from mails, notes, logs and copied soups |
| `demo/`, `demo_check.py` | the app used by a script, in newton-re (optional); `demo/guide.py` makes the guide's pictures |

## Licence

The code is under the [MIT License](LICENSE). The sentences written for the app
(`own-sentences.txt`) and the writing people share with it are under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [CREDITS.md](CREDITS.md)
says where everything else comes from.
