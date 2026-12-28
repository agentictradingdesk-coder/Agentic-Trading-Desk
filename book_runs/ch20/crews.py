#!/usr/bin/env python3
"""Nine jobs. How few agents could do them, when some jobs must never be in one hand?

needs: nothing
takes: 1 s
came out: 25 of the 36 pairs must stay apart. Of the 21,147 ways to share nine jobs only 60 break nothing, and the smallest of these crews have 6. When programs have taken over three of the jobs, 3 are enough
Three questions about every two jobs. Does one need a key that the other must never have? Does one judge what the other has made? Can one not wait until the other is finished? The answers
below are those of the book's crew. With your own jobs and answers: starter/kit/crew/WHO.toml and python3 tools/who.py smallest.
"""
import collections
import itertools

JOBS = ("Doc", "Tally", "Nitpick", "Baker", "Scribe", "Scout", "Tidy", "Archie", "Maestro")
PROGRAMS_CAN = ("Scribe", "Baker", "Tidy")                        # keep the line open, bake the tables, empty the bin


def apart():
    """{two jobs: why they must not be in one hand}"""
    why = {}
    for alone, reason, except_ in (("Scout", "other keys", ()), ("Tidy", "other keys", ("Scout",)), ("Scribe", "at the same time", ("Scout", "Tidy"))):
        why |= {frozenset((alone, job)): reason for job in JOBS if job not in (alone, *except_)}
    return why | {frozenset(two): "fresh eyes" for two in (("Doc", "Tally"), ("Doc", "Nitpick"), ("Doc", "Baker"), ("Baker", "Tally"))}


def ways(jobs):
    """Every way to share out the jobs, from one agent who has them all to one agent for each."""
    if not jobs:
        yield []
        return
    first, rest = jobs[0], jobs[1:]
    for way in ways(rest):
        yield [[first], *way]
        for i, own in enumerate(way):
            yield [*way[:i], [first, *own], *way[i + 1:]]


def report(title, jobs, why):
    every = list(ways(jobs))
    good = [way for way in every if not any(frozenset(two) in why for own in way for two in itertools.combinations(own, 2))]
    size = collections.Counter(map(len, good))
    print(f"{title}: {len(jobs)} jobs, {len(every):,} ways to share them, {len(good)} break nothing. The smallest crew has {min(size)} ({size[min(size)]} ways)")
    return [way for way in good if len(way) == min(size)]


def main():
    why = apart()
    print(f"{len(list(itertools.combinations(JOBS, 2)))} pairs, {len(why)} must stay apart: " + ", ".join(f"{reason} {n}" for reason, n in collections.Counter(why.values()).items()))
    report("the whole house", list(JOBS), why)
    for way in report("after programs have taken over three jobs", [j for j in JOBS if j not in PROGRAMS_CAN], why):
        print("   " + " | ".join(" and ".join(own) for own in way))
    for reason in ("other keys", "fresh eyes", "at the same time"):
        report(f"without the question about {reason!r}", list(JOBS), {two: r for two, r in why.items() if r != reason})


if __name__ == "__main__":
    main()
