"""End-to-end tests for the chatbot engine.

Run after training:
    python scripts/train_model.py
    python scripts/test_chatbot.py

Each test sends a natural-language question to respond() and asserts that the
reply contains the expected fact. Exits with a non-zero code if any test fails.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from chatbot.engine import respond

TESTS = [
    ("How many students are there?", "Total number of students: 5000."),
    ("How many students in total?", "5000"),
    ("How many female students are there?", "2449"),
    ("How many male students are there?", "2551"),
    ("What is the average age of students?", "21.05"),
    ("What is the average total score?", "70.22"),
    ("What is the average quiz score?", "74.84"),
    ("What is the average assignment score?", "74.96"),
    ("What is the average participation score?", "49.96"),
    ("What is the average midterm score?", "70.7"),
    ("What is the average final score?", "69.55"),
    ("What is the average attendance?", "75.36"),
    ("Who has the highest total score?", "student2108@university.com"),
    ("Who has the highest total score?", "95.48"),
    ("Who has the lowest total score?", "student2390@university.com"),
    ("Who has the highest quiz score?", "student17@university.com"),
    ("Who has the lowest quiz score?", "student2@university.com"),
    ("Who has the highest assignment score?", "student1157@university.com"),
    ("Who has the lowest assignment score?", "student2127@university.com"),
    ("Who has the highest participation score?", "student2598@university.com"),
    ("Who has the lowest participation score?", "student3907@university.com"),
    ("Who has the highest midterm score?", "student188@university.com"),
    ("Who has the lowest midterm score?", "student3221@university.com"),
    ("Who has the highest final score?", "student2688@university.com"),
    ("Who has the lowest final score?", "student2137@university.com"),
    ("Who has the highest attendance?", "student1894@university.com"),
    ("Who has the lowest attendance?", "student2836@university.com"),
    ("Who is the oldest student?", "student2@university.com"),
    ("Who is the youngest student?", "student1@university.com"),
    ("What percentage of students passed?", "91.76"),
    ("How many students got grade A?", "446"),
    ("How many students got grade F?", "7"),
    ("How many students got grade B?", "2138"),
    ("How many students have a B?", "2138"),
    ("How many students have an F?", "7"),
    ("Show the grade distribution", "A: 446 students"),
    ("Show the grade distribution", "F: 7 students"),
    ("Show dataset statistics", "Age"),
    ("Show dataset statistics", "count"),
    ("Who is the best student?", "student2108@university.com"),
    ("Who is the worst student?", "student2390@university.com"),
    ("Hello", ["help", "know", "scores"]),
    ("Thank you", ["welcome", "Happy to help", "Anytime"]),
    ("Goodbye", ["Goodbye", "Thank you for using", "See you next time"]),
    ("<script>alert(1)</script>", "I'm not sure"),
    ("asdf qwerty zxcv", "I'm not sure"),
]

FAILS = 0
for query, expected in TESTS:
    reply = respond(query)
    if isinstance(expected, list):
        ok = any(sub in reply for sub in expected)
    else:
        ok = expected in reply
    if not ok:
        FAILS += 1
        print(f"FAIL  {query!r:55} expected {expected!r}")
        print(f"      got: {reply!r}")
    else:
        print(f"PASS  {query!r:55} -> {reply[:70]!r}")

print()
print(f"{len(TESTS) - FAILS}/{len(TESTS)} assertions passed.")
if FAILS:
    print(f"{FAILS} FAILED")
    sys.exit(1)
print("ALL TESTS PASSED")
