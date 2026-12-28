#!/usr/bin/env python3
"""Of everything that was due, 98.8 in 100 has started. Is that good?

needs: nothing
takes: 1 s
came out: 278 of 22,949 starts are missing, and 275 of them belong to three jobs that never ran once. If all 11 jobs that come once a day had been dead, 95.6 of 100 would still have run
A copy of the house ran alone for 13 weeks on a made-up market, with trouble planted on purpose. The table is from its own records: how often each job was due, and how often it ran.
"""
DUE_AND_RAN = {
    "watchman": (8766, 8766), "second watchman": (8766, 8766), "paper trades": (2192, 2192), "sealing": (2192, 2192), "build": (92, 92), "archive": (92, 92),
    "morning page": (92, 92), "autopsy": (91, 91), "life of the rules": (91, 91), "charter": (91, 91), "next question": (91, 91), "Scout": (92, 89), "Archie": (92, 0),
    "Maestro": (92, 0), "Doc's desk": (91, 0), "referee's exam": (13, 13), "the weekly look back": (13, 13)}


def main():
    due, ran = (sum(numbers) for numbers in zip(*DUE_AND_RAN.values()))
    print(f"due {due:,}, ran {ran:,}: {100 * ran / due:.2f} of 100. Missing: {due - ran}")
    never = [job for job, (_, times) in DUE_AND_RAN.items() if times == 0]
    print(f"jobs that never ran: {', '.join(never)}. They make up {sum(DUE_AND_RAN[job][0] for job in never)} of the missing ones")
    watchmen = sum(DUE_AND_RAN[job][0] for job in ("watchman", "second watchman"))
    print(f"the two watchmen alone: {watchmen:,} starts, {100 * watchmen / due:.1f} of 100 of all")
    daily = [job for job, (times, _) in DUE_AND_RAN.items() if times in (91, 92)]
    left = due - sum(DUE_AND_RAN[job][0] for job in daily)
    print(f"{len(daily)} jobs come once a day. If all of them had been dead, {100 * left / due:.1f} of 100 would still have run")


if __name__ == "__main__":
    main()
