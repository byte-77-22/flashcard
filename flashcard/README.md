# flashcard 📚

A terminal flashcard app with spaced repetition — built in Python, works on Windows, Linux, and macOS.

I built this because I wanted a simple way to memorize things from the command line, without opening a browser or installing a heavy app. It uses spaced repetition, the same technique used by Anki — cards you find hard come back sooner, cards you know well come back later.

---

## Features

- Add cards organized into decks (Physics, Maths, whatever you want)
- Spaced repetition — rate each card 1–4, it schedules itself automatically
- Tracks accuracy per card
- Works with colors on all platforms (gracefully disables on old terminals)
- All data saved locally in a simple `cards.json` file — no account, no internet

---

## Run it

You just need Python 3 — no libraries to install.

```bash
git clone https://github.com/YOUR_USERNAME/flashcard.git
cd flashcard
python flashcard.py
```

---

## How spaced repetition works

After you see a card, you rate yourself:

| Rating | Meaning | Next review |
|---|---|---|
| 1 — Again | Totally forgot | Right now (same session) |
| 2 — Hard | Got it but struggled | Tomorrow |
| 3 — Good | Got it fine | In 3 days |
| 4 — Easy | Too easy | In 7 days |

Cards you struggle with keep coming back. Cards you know well give you a break.

---

## Project structure

```
flashcard/
├── flashcard.py   # everything — menu, study loop, spaced repetition, file I/O
└── cards.json     # auto-created when you add your first card
```

---

## Roadmap

- [ ] Import cards from a CSV file
- [ ] Export deck as PDF for printing
- [ ] Streak tracking (days studied in a row)
- [ ] Timer per card
- [ ] Multiple choice mode

---

## About

I'm a student preparing for JEE and I built this to actually use for studying — and to practice Python. It started as a weekend project and turned into something genuinely useful.

No frameworks, no dependencies, just plain Python and a JSON file.
