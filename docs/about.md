# About the Writing Collector

The Writing Collector is a small Newton app that lets people give samples of their handwriting. This page explains what it does, why it was made, how it works and how it has done so far. For the technical details, read [its own page](in-depth.md).

It describes the app as it was on 22 December 2026; the word lists and the way it is built were replaced the day after.

**Contents:** [In brief](#in-brief) · [Why it was made](#why-it-was-made) · [Using it](#using-it) · [The sentences](#the-sentences) · [What is kept](#what-is-kept) · [Your choice and your privacy](#your-choice-and-your-privacy) · [Sending your writing](#sending-your-writing) · [Where the ideas came from](#where-the-ideas-came-from) · [Device by device](#device-by-device) · [Lessons along the way](#lessons-along-the-way) · [Limits](#limits) · [What comes next](#what-comes-next) · [Credits](#credits)

## In brief

- The app shows a short sentence. You copy it with your pen, tap **Next**, and carry on for as long as you like.
- The writing is meant to teach handwriting readers, such as this project's own ink reader, to read many different people.
- It keeps your ink and the sentence, but **not your name**. Nothing leaves the device until you send it.
- You agree to share your writing under an open licence before anything is kept.
- It is an ordinary Newton package of about 150 KB. The same file is meant for real Newtons, for Einstein and for newton-re (a rebuilt version of the Newton software).
- So far only the owner of this project has written with it. It has not been released.
- It was written by the owner working with **Claude Code**, Anthropic's AI programming assistant. The owner decided how it should look and work, and tested it by hand. Claude Code wrote the program and its automatic tests.

## Why it was made

A handwriting reader learns from examples. To read people it has never met, it needs examples from many different hands.

Those examples are hard to find. Many handwriting collections may only be used for research, or not in anything that is sold. Most of the free ones hold single letters, not whole words. And none is known that was written on a Newton.

So the idea was to ask Newton users themselves. They already have the device and the pen, and many still care about it. If enough of them write a few sentences each, the result could be a free collection that helps everybody, not only this project.

**How much writing would help?** These are rough estimates:

| Goal | Writers | Each |
|---|---|---|
| Add variety to the free collections already in use | 30 to 50 | 300 to 500 words, about 20 to 30 minutes |
| A collection good enough on its own | 150 to 200 or more | about 500 words, in two sittings |

The number of **different people** matters more than how much each one writes.

## Using it

The [user guide](user-guide.md) goes through all of it, step by step.

![Three screens of the Writing Collector: the first page, which asks for your agreement; the choices page; and the writing page, with a sentence copied out by hand.](writing-collector.png)

*From left to right: agreeing to take part, choosing how you will write, and a sentence copied out. The handwriting was made by a program from an open source font, so it is nobody's real sample.*

**1. Agree, or don't.** The first page says what the writing is for, what is kept and how it is shared. "No thanks" closes the app and nothing is kept.

**2. Say how you will write.** Choose print, cursive or mixed. The app asks this every time you open it, so that writing is not marked wrongly by a choice you forgot about. It also asks which hand you use, and whether you write with a pen, a finger or a mouse. Those two answers are remembered.

**3. Copy the sentence.** It appears at the top, with a large space to write in below. There are three buttons:

| Button | What it does |
|---|---|
| **Redo** | Clears your writing so that you can try again |
| **Skip** | Moves to another sentence and keeps nothing |
| **Next** | Keeps your writing and shows the next sentence |

After 20 sentences it says "enough for today, thank you!" You may write more. You can also stop at any time, because each sentence is saved as soon as you tap Next.

Please write as you normally do. Neat, careful writing teaches a reader less about real life.

## The sentences

The app holds **2,884 sentences and notes**, all short enough for a Newton's screen:

| Kind | How many | Example or source |
|---|---|---|
| From old books | 1,668 | *Peter Pan*, *Treasure Island*, *The Wizard of Oz*, *Sherlock Holmes* and others that are free of copyright |
| Groups of words | 573 | Common words, first names and cities |
| Everyday notes | 400 | Times, dates, phone numbers, prices and shopping lists |
| Written for the app | 243 | "Meet Jack at the station at 4:15 pm." |

Together they cover every letter, the numbers and the common punctuation marks. Each person gets them in a different order, so that two people rarely write the same ones.

## What is kept

For every sentence, the app keeps:

- the sentence itself, so that nobody has to work out later what was written;
- your **ink**: the path of the pen, in finer detail than the screen can show;
- when each stroke began and ended, because pauses can say something about how people write;
- your choices: print or cursive, left or right hand, pen or finger;
- the kind of device and its screen size;
- a **random writer number**, so that one person's writing can be kept together;
- the licence it was shared under.

The app does not try to read your writing. It only records it.

## Your choice and your privacy

- **You decide first.** Nothing is kept until you tap "I agree".
- **No name is kept.** The writer number is made at random on your device. It isn't made from your name or from the Newton's owner information.
- **It works offline.** Nothing leaves the Newton until you send it.
- **You can delete it.** "Delete samples…" removes what you have already sent, or everything. It warns you if some of it has not been sent.
- **You can write on two Newtons.** Type the same writer number on both, and your writing counts as one person's.

**The licence is CC BY 4.0** (Creative Commons Attribution). Anyone may use the writing for any purpose, including commercial products, if they credit "the Writing Collector's contributors". Once writing has been shared this way, it cannot really be taken back, because others may already have a copy.

Handwriting can be personal even without a name, so think about that before you share. The app only asks you to copy its own sentences, so there is no need to write anything private.

## Sending your writing

The button with the envelope offers three ways:

| Way | How it works |
|---|---|
| **Mail** | Puts up to ten sentences in an email, on a Newton that can send email |
| **Beam** | Sends them to another Newton that has the Writing Collector |
| **Copy to Notepad** | Puts them in ordinary notes, which you can then move to a computer |

The samples are turned into plain text, so that any mail program can carry them. On the computer, a small program turns that text back into ink. If the same sample arrives twice, it is kept once.

**There is no address to send them to yet.** That has to be settled before the app is released.

## Where the ideas came from

| Idea | Where it came from |
|---|---|
| Ask people to copy known sentences | How many handwriting collections have been made |
| Ask Newton users, and use an open licence | Talks between the owner and Claude Code about what the ink reader needed |
| Ask for print or cursive each time | The owner |
| Put the buttons just above the writing area | The owner, after using it on a tablet |
| Copy to Notepad | The owner, who pointed out that people will not want to install special tools |
| One writer number on two Newtons | The owner writes on two tablets |
| Look and behave like Apple's own apps | The Newton itself: the title, the status bar, the "i" button and the envelope button |

## Device by device

| Device | What was tried | How it worked out |
|---|---|---|
| **reMarkable Paper Pro Move** | Real writing, several versions of the app | Works well. More than 50 sentences written by 20 December. |
| **Boox Note Mini C** | Installing it, writing and copying to the Notepad | Works. The newest version is installed. |
| **Einstein on a Linux laptop** | A few sentences with a mouse or trackpad, copied out as notes | The app works. The writing came back correctly on the computer. A mouse is not suitable for real samples. |
| **Einstein on the Boox** | Three sentences written with a real pen and copied to the Notepad | Works well. The ink looked good, and all of it was saved. |
| **Linux laptop** | Automatic tests of newton-re | They pass. They cover writing, saving, copying, beaming and the mail text. |
| **A real MessagePad or eMate** | Nothing yet | It should work, because the app uses only what NewtonOS 2 offers. That is not proven. |

## Lessons along the way

- **Smaller is kinder.** The first version was 262 KB, which is slow to install on a real Newton. Storing the sentences more compactly brought it down to about half, before later features were added.
- **Logs can lose ink.** At first samples were collected from a log file, and the two longest came out cut short. The Newton's own storage had them complete. The collector now relies on that, and the log has been fixed as well.
- **Fast writing needs care.** After a stroke, the Newton can ignore the next one if it follows very quickly. The app now takes every stroke directly, so none are lost.
- **Real use finds what tests miss.** On the tablet, one button turned out to be off the page. Sideways, the app would not start at all. Both have been corrected.

## Limits

- **One writer so far.** The collection does not have the variety it was made for.
- **English only.**
- **Not used for training yet.** The ink reader has learned from other handwriting and from the owner's separate test pages.
- **Not tried on a real Newton,** and moving the notes to a Mac or PC with the old Newton programs has not been tested either.
- **Not everyone can email from a Newton.** Most old mail programs cannot talk to today's mail servers.

## What comes next

1. **Try it on a real Newton,** the owner's MessagePad 2100.
2. **Decide where samples should be sent,** and who looks after them.
3. **Check each sample as it arrives,** to catch those with far too little ink for their sentence.
4. **Ask other people to write.** The NewtonTalk mailing list is the natural place to start.
5. **Add German,** with sentences that use ä, ö, ü and ß. This needs German speakers to check the text and to write.
6. **Train the ink reader on the new writing,** and keep some writers apart to test it fairly.

Whether enough people will take part is an open question. Even a few dozen would show how the ink reader copes with handwriting other than its owner's.

## Credits

- **The books** come from [Project Gutenberg](https://www.gutenberg.org): *Aesop's Fables*, *Grimms' Fairy Tales*, *Peter Pan*, *The Wonderful Wizard of Oz*, *The Adventures of Tom Sawyer*, *Treasure Island*, *Pride and Prejudice* and *The Adventures of Sherlock Holmes*.
- **The common words** are the ones those books use most. **The names and cities** were written out for the app.
- **The handwriting in the picture** was made by a program from the font EMS Pepita, by Sheldon B. Michaels and Windell H. Oskay, after Pecita by Philippe Cochy (SIL Open Font License).
- **The licence** is [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/).

And thank you in advance to everyone who picks up a pen.
