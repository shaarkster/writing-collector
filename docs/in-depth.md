# The Writing Collector in depth

`HWCollect.pkg` ("Writing Collector" in the Extras drawer, with an icon of its
own, `src/`) asks the writer to
copy out short sentences and keeps the ink of each with the sentence, as
training data for an open handwriting recognizer.
It uses only what NewtonOS 2.x has, so the one package runs on a
MessagePad 120 or 130 with NewtonOS 2.0, a MessagePad 2000 or 2100, an eMate, in
Einstein, and in newton-re's own builds (the desktop, the reMarkable, the
Boox, Android).  It has been used in Einstein and newton-re (NewtonOS 2.1), at
those Newtons' screen sizes; on no real Newton yet, and NewtonOS 2.0 itself is
untried.

## What the writer sees

A NewtonOS 2.x application as the built-in ones are: `protoApp`'s framed
base, its title at the top and its status bar at the bottom (the clock and
the close box), with three pages between them.

1. **Consent:** what the writing is for, what is kept (the ink,
   the time of each stroke, the sentence, the kind of device and the three choices below - no name),
   and the licence: the writing is shared with everyone under **CC BY
   4.0** (Creative Commons Attribution), the credit being "the Writing Collector's contributors" - no names.  (The owner's
   choice, 2026-12-18, "for now": a later change of licence would apply
   only to writing collected after it, so each sample keeps its own.)
   "No thanks" closes the application and nothing is kept; "I agree" goes on.
   On a screen too small for the text the button is "More", which turns to the
   next part, until the end has been shown: nobody agrees to what they have
   not been shown.
2. **Details:** first "What will you write this time?", a label picker of
   the way of writing (print, cursive, mixed).  It is asked each time the
   application is opened ("tap to choose"; "Start writing" waits for it) and
   holds for every sentence until the application is closed or it is
   changed, so that no sample is marked by a choice forgotten from another day.
   Then the usual choices, which are remembered: the writing hand (right,
   left) and what is written with (pen, finger, mouse or trackpad: a
   mouse's writing is kept but marked, as it is not handwriting).  While
   writing, "Writing choices…" in the "i" button's list comes back here;
   changing a choice throws away ink not yet kept with Next, and the samples
   already kept stay as they were marked.
3. **Writing:** the sentence at the top, the writing area under it, a
   counter, and Redo (the ink thrown away), Skip (the next sentence,
   nothing kept) and Next (the ink kept, the next sentence) twice: in a row
   at the right just above the writing area, nearer the writing hand, and
   in the status bar.
   After 20 the counter says "enough for today, thank you!" (more can be
   written).

The status bar has, as the built-in applications' do, the **"i"** button
after the clock - its **About** says what the application is for and how
the writing may be used (CC BY 4.0, the credit, what is kept, that nothing
leaves the Newton unless the writer sends it) - and, once the writer has
agreed, the **Action** button beside the close box, which sends the
samples (below, "Getting the samples").

Each sample is kept the moment Next is tapped, so the writer can stop at
any time with the close box: everything kept so far stays (only the ink
of a sentence not yet passed with Next is dropped), and opening the
application again goes straight to the details page and on from the
sentence after the last.

No prompt has a word or phrase of `words/not-to-ask.txt` (slurs, the old
books' words for peoples, killing, insults, drink and drugs):
`makeprompts.py` leaves such sentences out and `build.py` builds no package
with one.

The prompts (`prompts.txt`, 2,884, made by `makeprompts.py`; regenerate,
don't edit; plain ASCII, as `build.py` checks) are short enough for a MessagePad's screen and of four kinds:

| Kind | How many | From |
|---|---|---|
| Sentences written for the package | 243 | `own-sentences.txt` (every letter, the digits and the common marks often; many Newton-style notes; decades, years and larger numbers, which readers often get wrong; prices, times and short questions) |
| Short sentences from public-domain books | 1,668 | Project Gutenberg's Aesop, Grimm, Peter Pan, Oz, Tom Sawyer, Treasure Island, Pride and Prejudice and Sherlock Holmes: five to twelve words, plain marks, no dialect spellings, none sharing four words with the recognizer's test passages (Alice, which they come from, is not used) |
| Word groups | 573 | the 858 words the books use most, in threes; first names in threes and cities in threes (`words/`, written out for this) |
| Notes | 400 | made by the script: times, dates, phone numbers, prices, addresses, shopping and to-do lines |

    python3 makeprompts.py --book pg16.txt --book pg21.txt ... --leave-out handwriting-passage.txt

Each writer goes through them in an order of their own: from a random
place, with a random step (a prime the list's length is not a multiple
of), both kept in the settings entry, so 2,884 prompts pass before one
comes back and two writers rarely write the same ones side by side.

## What is kept

The soup `HWCollect:cmrichmond` (a union soup, on the default store), one
entry a sample (until 2026-12-23, before the first release, the
application and its soup were named `HWCollect:newtonre`; `fromlog.py` reads
both):

| Slot | What |
|---|---|
| `kind` | `'sample` (one entry `'settings` holds the writer's choices) |
| `prompt` | the sentence |
| `strokes` | the strokes, each a `'stroke` binary: four bytes a point, v then h, in eighths of a pixel, big-endian |
| `strokeTimes` | one a stroke: `[down, up]`, when the pen went down and came up, in ticks after `startTime`; nil for a stroke whose times are not known (samples from 2026-12-19 on, `version` 2) |
| `bounds` | only in the samples before that: each word's bounds, as the recognition system handed its ink over |
| `startTime`, `endTime` | the ink's, in ticks (sixtieths of a second); `made`, the entry's, in minutes (`Time()`) |
| `writer` | a random twelve-digit number made once per device, to tell one writer's samples from another's - not who they are |
| `n` | the sample's number for this writer (0, 1, ...; samples kept before it was added have none: `made` stands in) |
| `sent` | when it was mailed (the mail format's `TextScript`), beamed (`ItemCompletionScript`, once the beam has gone) or copied to the Notepad, so the next time takes the ones not yet sent |
| `received` | on a Newton the samples were beamed to: when it put them away |
| `hand`, `style`, `input` | the three choices as they were when the sample was kept (`style` is not in the settings entry: it is the session's) |
| `licence` | `"CC BY 4.0"` - kept with every sample, so that samples under another licence later stay told apart |
| `device` | Gestalt's system information (manufacturer, machine type, ROM version and stage, screen size and resolution) and `newtonre` (true on a newton-re build) |

How the ink is had: the writing area is a plain view that allows strokes
and reads nothing (`viewFlags` visible, clickable, strokes allowed), so the
recognition system hands it each stroke as the pen comes up
(`viewStrokeScript`); the view takes the stroke at its full precision
(`ExpandUnit`), its times (`GetUnitDownTime`, `GetUnitUpTime`), and draws
what it has kept.  It must answer true.  A stroke it left to the system
would become ink, and after ink the system passes over every stroke, and
every click, begun within half a second of the one before
(`HandleUnitList`, ROM 0x0019d72c: a tap just after writing is taken for
writing), so that only the first stroke of a word would come.  Ink that
comes back as a word's stroke bundle all the same (`viewRawInkScript`) is
kept too, its strokes' times nil unless it is of one stroke.

**On a newton-re build** each sample is also printed into the log as one
line (`hwcollect: sample|writer|n|hand|style|input|licence|sentence|times|x,y x,y;...`,
the times each stroke's `down,up` or `-`, the points in eighths of a pixel), which `fromlog.py` reads:

    python3 fromlog.py newton.log [more.log ...] -o samples.jsonl

(one JSON object a line: `writer`, `n`, `hand`, `style`, `input`,
`licence`, `text`, `strokes` as `[[x, y], ...]` per stroke, `strokeTimes`
as `[down, up]` or null per stroke, `source`).

## Fonts and small screens

The text is in the Newton's own system fonts, as the built-in applications'
is: `fontSystem10`, headings `fontSystem10Bold`, buttons and pickers as their
prototypes have them; only the sentence to copy is larger.  When a page's text
does not fit (`hcScroller`), the Newton's own scroll arrows
(`protoUpDownScroller`) are shown beside it, and they and the button bar's
arrows scroll it, a screenful less a line at a time; the buttons do not move.
The slips have `ReorientToScreen`: without it a Newton whose application area
is under 320 high asks to turn the screen before it opens them.

## The same writer on two Newtons

The details page shows the writer number ("Writer number: 8150 2381
5349").  "Same writer…" (also "Writer number…" in the "i"
list) opens a slip where the number
of the writer's other Newton is typed twice (spaces and dashes allowed);
twelve figures, the same both times, and this Newton's new samples carry
it.  Samples already written keep the number they had, and the first
number is kept in the settings as `ownWriter`.  The Owner Info is not
used: a number made from a name could be made by anyone who guessed the
name.

## Deleting the samples

Removing the package leaves its soup, so the "i" button's list has
"Delete samples…": it says how many samples the Newton holds and how many
have not been sent; Delete sent removes the ones mailed, beamed or copied
to the Notepad, Delete all removes every one (a first tap, when some have
not been sent, only says so; the second deletes them).  "Give me a new
writer number" gives the writer a new random number as well.  The
settings (the consent, the choices, the place in the sentences) stay.
The notes Copy to Notepad made are the writer's to delete in the Notepad.
The list's "Writer number…" opens the same slip as the details page's
button.

## Getting the samples

The writer's ways are on the Action button - Mail, Beam and Copy to
Notepad; `dock.py --soup` and the log are ours, for our own devices.
`fromlog.py` reads them all (a sample that comes more than one way - the
same writer, number and sentence - is kept once).

The log is not to be trusted for a long sample: a line of ~6 KB reaches
newton.log in pieces, other threads' lines between them, and on the
reMarkable Move (2026-12-17) a piece came ~1000 lines later, after Qt's
warnings, or after the log had been copied, and one sample's middle was
never put together right.  `fromlog.py` rejoins what it can; the soup
(Copy to Notepad, Mail, `dock.py --soup`) is the whole ink.  The cause:
written to a file, stdout was buffered 4 KB at a time, so a longer line went
out in pieces and stderr's lines landed between them.  Since 2026-12-20
newton line-buffers stdout with room for 64 KB (not on Windows), so a
sample's line is written whole; a newton
built before then still breaks them.

- **Copy to Notepad** (the Action button's own item, a `routeScripts`
  entry): every sample not yet sent goes into the Notepad as the mail's
  text below, ten samples at most a note (fewer when their ink passes 16,000
  bytes, `kBatchInk`, or the text 24,000 characters), titled "Handwriting samples (N) - Writing Collector", and
  is marked sent.  From there it leaves as any note does - NCX's Notes
  export on a Mac, NCU's Notepad export (text only) on Windows, or the
  Notepad's own Mail, Beam, Print - and the writer sends the text file to
  the collection however they like.  A sample is ~1.5-2 KB of text, so ten
  make a note of ~20,000 characters.  Not yet tried with NCX or NCU on a
  real Newton.  Only one note's samples are in memory at a time, and the
  notes and the `sent` marks are announced once, at the end: a soup change
  announced one by one keeps each entry in memory (and the open Notepad each
  note) until the action is over, and 30 finely drawn samples then ran out of
  memory (error -48216, on Einstein, 2026-12-24).

- **Mail** (the Action button, on any Newton with a mail transport: ours,
  or a MessagePad's with an Internet mail client).  The target
  (`GetTargetInfo`) is the samples not yet mailed, ten at most - when all
  have been, the last ten again - and the format, `hcFormat` (registered
  for the data class `|samples:HWCollect:cmrichmond|` by the part's
  `InstallScript`), gives the transport text as it sends (`TextScript`,
  which also marks them `sent`):

      hwcollect-mail 3
      (two lines saying what it is)
      @ WRITER|N|HAND|STYLE|INPUT|LICENCE
      t PROMPT
      m MADE START END     the entry's time (minutes), the ink's start and end (ticks)
      d MANUFACTURER|MACHINETYPE|ROMVERSION|ROMSTAGE|WIDTH|HEIGHT|RESX|RESY|NEWTONRE
      b L,T,R,B ...        each word's bounds (samples before 2026-12-19)
      p DOWN,UP - ...      each stroke's times, ticks after START ("-": not known;
                           as many "p" lines as needed)
      s X,Y DDDD...        a stroke: its first point, then each point's
      + DDDD...            difference from the one before, x then y
      end

  (Version 1, before 2026-12-18's afternoon, had no `m`, `d` or `b`
  lines, version 2 no `p`; `fromlog.py` reads them all.)  So everything the soup entry holds
  goes, but the entry's soup bookkeeping.

  A difference d is z = 2d (d >= 0) or -2d-1, written as the character
  63+z when z < 64, else `!` and two characters (63 + z div 64, 63 + z mod
  64), else `"` and three; lines stay under 76 characters of plain ASCII,
  so no mail system rewrites them, and a sample's ink is ~2 KB rather than
  the log line's ~6 KB.  The text is put together in one binary with
  `StuffByte` and made a string once (`ExtractCString`): a MessagePad's
  heap takes ten samples easily.  Save the mail (or the whole mailbox) and
  give it to `fromlog.py`; a quoted reply's `> ` is let be.
- **Beam** (the same button): the target as a frame, to another Newton with
  the Writing Collector, whose `PutAwayScript` adds each sample it does not
  have yet (the In Box's Put Away), ten at a time; the format's `SetupItem`
  asks for `ItemCompletionScript`, which marks them sent once the beam has
  gone and leaves a failed one's as they were - a MessagePad's samples gathered on the
  one that sends the mail or docks.
- **Our own devices:** newton-re's `tools/dock/dock.py --soup
  HWCollect:cmrichmond -o samples.nsof --connect HOST:PORT` (or `--spawn` a newton) docks as the
  Newton Connection does - Connect tapped in the Connection application -
  and copies the soup from every store that has it ('snds') into one NSOF
  file, which `fromlog.py` reads (not something to ask
  a writer to install):

      python3 fromlog.py samples.nsof -o samples.jsonl

  Tried against newton-re; a
  MessagePad or Einstein speaks the same protocol, not yet tried.

## Building it

    python3 build.py [-o OUT.pkg]

(default `build/HWCollect.pkg`), with Python 3.9 or later and nothing else.
The same source always gives the same bytes. The parts:

- `src/app.ns`, the whole application: `name := expression;` definitions, of
  which `part` is the package's part frame. `newton/script.py` says at its top
  what a source file may hold.
- `newton/script.py`, a compiler for the part of NewtonScript the app uses. It
  stops, with the line, at anything it does not know. A system prototype or
  constant used for the first time is added to its `MAGIC` or `CONSTANTS`.
- `newton/objects.py`, which lays objects out as a package, and reads one back.
- `newton/nsof.py`, which reads a Newton's streams, for `fromlog.py`.
- `build.py`, which packs `prompts.txt` into one binary - a count, each
  prompt's offset, then the prompts as one-byte text, each ended by a zero
  byte; the application takes one out when it is shown (`ExtractLong`,
  `ExtractCString`), so 2,884 prompts are ~110 KB rather than ~250 KB of
  strings.

The compiler was written from Apple's published formats. On 2026-12-23 its
package was compared with the one newton-re's separate compiler made of the
same source: all 75 functions had the same instructions, but for a value loaded
and dropped at once, which ours leaves out, and how the locals are numbered.

The package's flags are 0, so a Newton keeps it compressed on its store.
Notes for editing `app.ns`: a declared child view (a `stepAllocateContext`
pair) needs `preallocatedContext` naming its slot, as the Newton Toolkit
writes it; and a child made without `vVisible` is never made at all, so the
three pages are made visible and two hidden.

## Installing it

- Einstein or a MessagePad: as any package.
- newton-re: `newton --package HWCollect.pkg`.

## Tests

    python3 run_tests.py                      # needs only this directory
    python3 run_tests.py --newton-re DIR      # and the app, used in a Newton

- `test_newton.py`: the compiler, the pictures, packages and streams written and
  read back, damaged ones refused, and the package itself.
- `test_fromlog.py`: `fromlog.py` on made-up log lines and mails (big
  differences, a quoted-printable .eml).
- With `--newton-re`, a built checkout of that project, `demo/hwcollect.ns` uses
  the app without a window: opened from the Extras drawer, agreed to, a style
  chosen, words written at a real pen's pace, Next, Mail, Beam and Copy to
  Notepad, the choices changed, the application opened again. `demo_check.py`
  reads the mail's and the note's text back and finds the sample the log has.
  `demo/beam-send.ns` beams samples to a second Newton (`demo/beam-receive.ns`).
  `demo/hwcollect-dock.ns` then has the soup copied off, and `fromlog.py` reads it.
  `demo/sizes.ns`, at each of four screen sizes (240x320, 320x480, 480x320,
  438x584), reads every page to its end with the arrows and checks that no text
  is cut, no button covered, and nobody can agree before the end.
- `python3 demo/guide.py DIR` (it needs Pillow) takes the pictures of
  `docs/user-guide.md` and the README again, after a change to the pages.
- `python3 docs/guide_pdf.py` (it needs Markdown and WeasyPrint) makes the guide
  one PDF, `build/writing-collector-user-guide-vN.pdf`, N the package's version.
