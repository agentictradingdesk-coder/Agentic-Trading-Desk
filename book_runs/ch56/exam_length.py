#!/usr/bin/env python3
"""The new model is worse than the old one. How long must the entrance exam be so that you see it?

needs: nothing
takes: 1 s
came out: with 50 questions the worse one looks at least as good in 27.0 of 100 exams, with 200 in 7.3. When both get the same 200 questions and you look only at those where they differ, in 1.8
The old one is right in 90 of 100 questions, the new one in 85: of the questions the old one gets right it breaks 8.9 in 100, of the others it repairs 30 in 100. 200,000 exams.
"""
import numpy as np

EXAMS, OLD, NEW, REPAIRS = 200_000, 0.90, 0.85, 0.3
BREAKS = (OLD - (NEW - (1 - OLD) * REPAIRS)) / OLD
dice = np.random.default_rng(50)


def main():
    print(f"it breaks {100 * BREAKS:.1f} of 100 that were right, and repairs {100 * REPAIRS:.0f} of 100 that were wrong")
    print("questions   looks at least as good, of 100: each its own questions   both the same questions")
    for questions in (50, 100, 200, 400, 800):
        own = dice.binomial(questions, NEW, EXAMS) >= dice.binomial(questions, OLD, EXAMS)
        broken, repaired = OLD * BREAKS, (1 - OLD) * REPAIRS
        same = dice.multinomial(questions, [broken, repaired, 1 - broken - repaired], EXAMS)
        print(f"{questions:9}{100 * own.mean():54.1f}{100 * (same[:, 1] >= same[:, 0]).mean():26.1f}")
    lost = dice.binomial(200, 0.045, EXAMS)
    print(f"a new one that is exactly as good, but breaks one in twenty: of 200 questions, {lost.mean():.1f} old right answers are now wrong on average, "
          f"and at least one in {100 * (lost > 0).mean():.1f} of 100 exams")


if __name__ == "__main__":
    main()
