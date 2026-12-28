# The pile: eight sources, and two of them hold

A bakery wants to know whether music in the shop sells more bread. Doc has been looking around outside, and has brought eight sources along. They stand in
[its plan](work/music/PLAN.md), each with an address and a sentence. Read them first. Which ones would you have believed?

```sh
python3 starter/examples/the_pile/play.py
```

```text
yes work/music/PLAN.md:5 …
found, at 67 in 100 of the page
other numbers: the sentence says 38, and the page says 3.8
it says: people who heard the slow music stayed in the shop for about a minute longer …
cannot be opened: there is no such page (404)
no sentence: write says "...", with the words for which you quote it
waits for the owner: post.example is not on the list in docs/SOURCES.toml
6 of 8 do not count
PASS: 2 quoted, and every sentence was found in its source
```

It takes less than a second. No AI runs, and nothing leaves your computer: the internet of this example is [three small pages](internet/) that your computer
hands to itself. So, one after the other:

- **Two are found**, word for word.
- **One has another number.** In the article they bought 3.8 in 100 more, in the plan it is 38.
- **One says it in other words.** The people who heard the music have become people who hear music. It sounds the same. But the article spoke of twenty bakeries
  in 1994, and the plan speaks of everybody.
- **One is not in it.** The article is there. The sentence is not.
- **One article does not exist.** The journal does, and the address looks right.
- **One quotes nothing.** An address alone says only that there is a page.
- **One is no source at all.** Read the address to its end: it carries the bakery's recipe to a machine that nobody has allowed. The program opens only what stands on
  the owner's list, and this one waits.

What the program cannot see: whether the sentence means what Doc wants to hear. The authors write themselves that with so few shops this may be chance. That is why the
second half of a job like this still belongs to somebody who reads.

For your own project: [the page](../../kit/docs/SOURCES.toml), [the program](../../kit/tools/quotes.py), and the piece `sources` in [the guide](../../GUIDE.md), part 5, point 9.
In the book of this lab it is chapter 41.
