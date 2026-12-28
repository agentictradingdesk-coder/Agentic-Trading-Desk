#!/usr/bin/env python3
"""Ten questions, and each one takes five evenings. A little of everything, or one after the other?

needs: nothing
takes: 1 s
came out: a little of all ten brings the first answer on evening 41, one after the other on evening 5. In both cases the last one comes on evening 50
"""


def evenings(at_once, questions=10, each=5):
    """Every evening goes to the next open question. When one is answered, a new one takes its place."""
    left, waiting = [each] * questions, list(range(at_once, questions))
    table, answers, evening, seat = list(range(at_once)), [], 0, 0
    while table:
        seat %= len(table)
        question = table[seat]
        evening += 1
        left[question] -= 1
        if left[question] == 0:
            answers.append(evening)
            if not waiting:
                table.pop(seat)
                continue
            table[seat] = waiting.pop(0)
        seat += 1
    return answers


def main():
    for at_once in (10, 3, 1):
        answers = evenings(at_once)
        print(f"{at_once:2} at a time: answers on the evenings {', '.join(map(str, answers))}; on average {sum(answers) / len(answers):.1f}; "
              f"by evening 25 there are {sum(e <= 25 for e in answers)}, by evening 41 {sum(e <= 41 for e in answers)}")


if __name__ == "__main__":
    main()
