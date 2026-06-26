"""
flashcard.py  –  Terminal Flashcard App with Spaced Repetition
Works on Windows, Linux, and macOS.
"""

import json
import os
import sys
import time
import random
from datetime import datetime, timedelta

# ── file where all cards are saved ──────────────────────────────────────────
DATA_FILE = os.path.join(os.path.dirname(__file__), "cards.json")

# ── spaced repetition intervals (in days) per difficulty rating ──────────────
# After you rate a card 1-4, it comes back after this many days:
INTERVALS = {1: 0, 2: 1, 3: 3, 4: 7}   # 1=again, 2=hard, 3=good, 4=easy

# ── colours (disabled automatically on Windows if not supported) ─────────────
def supports_color():
    if sys.platform == "win32":
        try:
            import ctypes
            kernel32 = ctypes.windll.kernel32
            kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 7)
            return True
        except Exception:
            return False
    return hasattr(sys.stdout, "isatty") and sys.stdout.isatty()

USE_COLOR = supports_color()

def c(text, code):
    return f"\033[{code}m{text}\033[0m" if USE_COLOR else text

def bold(t):    return c(t, "1")
def green(t):   return c(t, "32")
def yellow(t):  return c(t, "33")
def cyan(t):    return c(t, "36")
def red(t):     return c(t, "31")
def dim(t):     return c(t, "2")

# ── persistence ──────────────────────────────────────────────────────────────
def load_cards():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_cards(cards):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(cards, f, indent=2, ensure_ascii=False)

def make_card(question, answer, deck="default"):
    return {
        "id":        int(time.time() * 1000),
        "deck":      deck,
        "question":  question,
        "answer":    answer,
        "due":       datetime.today().strftime("%Y-%m-%d"),
        "interval":  0,
        "reviews":   0,
        "correct":   0,
    }

# ── helpers ──────────────────────────────────────────────────────────────────
def clear():
    os.system("cls" if sys.platform == "win32" else "clear")

def pause():
    input(dim("\nPress Enter to continue..."))

def header(title):
    clear()
    print(bold(cyan(f"\n  ╔══ {title} ══╗")))
    print()

def cards_due(cards, deck=None):
    today = datetime.today().date()
    return [
        c for c in cards
        if datetime.strptime(c["due"], "%Y-%m-%d").date() <= today
        and (deck is None or c["deck"] == deck)
    ]

def all_decks(cards):
    return sorted(set(c["deck"] for c in cards))

# ── add card ─────────────────────────────────────────────────────────────────
def add_card(cards):
    header("Add a new card")
    decks = all_decks(cards)
    if decks:
        print("  Existing decks: " + ", ".join(cyan(d) for d in decks))
    deck = input("  Deck name (or new name): ").strip() or "default"
    print()
    question = input("  Question: ").strip()
    if not question:
        print(red("  Question cannot be empty.")); pause(); return
    answer = input("  Answer:   ").strip()
    if not answer:
        print(red("  Answer cannot be empty.")); pause(); return

    cards.append(make_card(question, answer, deck))
    save_cards(cards)
    print(green(f"\n  ✓ Card added to deck '{deck}'!"))
    pause()

# ── study session ─────────────────────────────────────────────────────────────
def study(cards):
    header("Study")
    decks = all_decks(cards)
    if not decks:
        print(yellow("  No cards yet! Add some first.")); pause(); return

    print("  Decks:")
    for i, d in enumerate(decks, 1):
        due = len(cards_due(cards, d))
        total = sum(1 for c in cards if c["deck"] == d)
        print(f"  {i}. {cyan(d)}  —  {yellow(str(due))} due / {total} total")
    print(f"  {len(decks)+1}. All decks")
    print()

    choice = input("  Pick a deck: ").strip()
    try:
        idx = int(choice) - 1
        deck = None if idx == len(decks) else decks[idx]
    except (ValueError, IndexError):
        print(red("  Invalid choice.")); pause(); return

    due = cards_due(cards, deck)
    if not due:
        print(green("\n  🎉 Nothing due right now — you're all caught up!")); pause(); return

    random.shuffle(due)
    correct_count = 0

    for i, card in enumerate(due, 1):
        header(f"Card {i} of {len(due)}  —  deck: {cyan(card['deck'])}")
        print(f"  {bold('Q:')} {card['question']}\n")
        input(dim("  Press Enter to reveal answer..."))
        print(f"\n  {bold('A:')} {green(card['answer'])}\n")

        print("  How did you do?")
        print(f"  {red('1')} Again   {yellow('2')} Hard   {green('3')} Good   {cyan('4')} Easy")
        rating = input("\n  Rating: ").strip()

        if rating not in ("1", "2", "3", "4"):
            rating = "3"   # default to Good

        rating = int(rating)
        days = INTERVALS[rating]
        due_date = (datetime.today() + timedelta(days=days)).strftime("%Y-%m-%d")

        # update card stats
        card["due"]      = due_date
        card["interval"] = days
        card["reviews"] += 1
        if rating >= 3:
            card["correct"] += 1
            correct_count += 1

    save_cards(cards)
    pct = int(correct_count / len(due) * 100)
    header("Session complete!")
    print(f"  You reviewed {bold(str(len(due)))} cards.")
    print(f"  Got {green(str(correct_count))} correct  ({pct}%)\n")
    pause()

# ── view all cards ────────────────────────────────────────────────────────────
def view_cards(cards):
    header("All cards")
    if not cards:
        print(yellow("  No cards yet.")); pause(); return

    decks = all_decks(cards)
    for deck in decks:
        deck_cards = [c for c in cards if c["deck"] == deck]
        print(bold(f"  📁 {deck}  ({len(deck_cards)} cards)"))
        for card in deck_cards:
            acc = f"{int(card['correct']/card['reviews']*100)}%" if card["reviews"] else "new"
            print(f"    {dim('Q:')} {card['question'][:55]:<55}  {dim('acc:')} {acc}  {dim('due:')} {card['due']}")
        print()
    pause()

# ── delete a card ─────────────────────────────────────────────────────────────
def delete_card(cards):
    header("Delete a card")
    if not cards:
        print(yellow("  No cards yet.")); pause(); return

    for i, card in enumerate(cards, 1):
        print(f"  {dim(str(i)+'.')} [{cyan(card['deck'])}] {card['question'][:60]}")

    print()
    choice = input("  Enter card number to delete (or Enter to cancel): ").strip()
    if not choice:
        return
    try:
        idx = int(choice) - 1
        removed = cards.pop(idx)
        save_cards(cards)
        print(green(f"\n  ✓ Deleted: \"{removed['question']}\""))
    except (ValueError, IndexError):
        print(red("  Invalid number."))
    pause()

# ── stats ─────────────────────────────────────────────────────────────────────
def show_stats(cards):
    header("Stats")
    if not cards:
        print(yellow("  No cards yet.")); pause(); return

    total   = len(cards)
    due     = len(cards_due(cards))
    reviews = sum(c["reviews"] for c in cards)
    correct = sum(c["correct"] for c in cards)
    acc     = f"{int(correct/reviews*100)}%" if reviews else "n/a"
    new     = sum(1 for c in cards if c["reviews"] == 0)

    print(f"  Total cards   : {bold(str(total))}")
    print(f"  New (unseen)  : {yellow(str(new))}")
    print(f"  Due today     : {red(str(due))}")
    print(f"  Total reviews : {str(reviews)}")
    print(f"  Accuracy      : {green(acc)}")
    print()

    for deck in all_decks(cards):
        dc = [c for c in cards if c["deck"] == deck]
        d_due = len(cards_due(cards, deck))
        print(f"  {cyan(deck):<20} {len(dc)} cards  —  {yellow(str(d_due))} due")
    pause()

# ── main menu ────────────────────────────────────────────────────────────────
def main():
    while True:
        cards = load_cards()
        due   = len(cards_due(cards))

        header("Flashcard App")
        print(f"  {bold('1.')} Study       {yellow(f'({due} due)')}")
        print(f"  {bold('2.')} Add card")
        print(f"  {bold('3.')} View all cards")
        print(f"  {bold('4.')} Delete a card")
        print(f"  {bold('5.')} Stats")
        print(f"  {bold('6.')} Quit")
        print()

        choice = input("  Choose: ").strip()

        if   choice == "1": study(cards)
        elif choice == "2": add_card(cards)
        elif choice == "3": view_cards(cards)
        elif choice == "4": delete_card(cards)
        elif choice == "5": show_stats(cards)
        elif choice == "6": print(green("\n  Bye! Keep studying 📚\n")); break
        else:
            print(red("  Invalid choice.")); time.sleep(0.8)

if __name__ == "__main__":
    main()
