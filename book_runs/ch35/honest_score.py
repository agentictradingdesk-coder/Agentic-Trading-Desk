#!/usr/bin/env python3
"""You know that something happens in 53 of 100 cases. What does it cost you to say 90?

needs: nothing
takes: 1 s
came out: whoever says 53 gets 0.2491 on average, whoever says 50 gets 0.2500, and whoever says 90 gets 0.3860. Nobody does better than with the number they really believe
The score is the distance between what was said and what happened (1 or 0), squared, and the smaller it is the better (G. W. Brier, 1950).
"""


def average_score(true, said):
    return true * (1 - said) ** 2 + (1 - true) * said**2


def main():
    for true, all_said in ((0.53, (0.5, 0.53, 0.6, 0.7, 0.9, 1)), (0.70, (0.5, 0.6, 0.7, 0.8, 0.9, 1))):
        print(f"it happens in {100 * true:.0f} of 100 cases")
        for said in all_said:
            print(f"   says {100 * said:3.0f}: {average_score(true, said):.4f} on average")


if __name__ == "__main__":
    main()
