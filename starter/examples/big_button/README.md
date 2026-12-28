# The big button: a flower stall, and somebody has to stop everything

At a flower stall six small programs are running. One sends orders to the grower. An agent talks to the grower about the price. A newsletter goes out to the
customers. A thermometer watches the cold room. There is a radio. And there is one that somebody built on a good day: it starts the newsletter again
whenever that is gone.

Then the grower's prices look wrong, and the owner presses the button. Nothing here is acted: the programs really run on your computer, and they are really
stopped. No AI runs, and it costs nothing.

```
python3 play.py
```

After 16 seconds you have seen this:

- **"Stopped."** That is what the agent writes when it is told to stop. Then it writes another line about the price, and another. The button does not believe
  it. It waits half of the time that the page allows, ends it by force, and looks again.
- **The newsletter comes back.** It is stopped, and after half a second it is there again: 14 times. A button that looks only once would have said that all is well.
- **Two that nobody has named.** The waker and the radio stand on no list. The button does not touch them, because it does not know what they are. But it
  names them, and it does not say that everything stands still.
- **The thermometer goes on.** It stands on the other list, with its reason: it sends nothing out, and an hour that nobody has written down is gone for ever.

The owner writes the two into [the page](BUTTON.toml) and presses once more. Now everything stands still.

It is the first press that was worth it. That is why you press such a button on a quiet day, with everything running, and then once a week: the day on which
you need it is a bad day for finding out what you forgot.

For your own project: [the empty page](../../kit/docs/BUTTON.toml), [the program](../../kit/tools/big_button.py), and the piece `button` in
[the guide](../../GUIDE.md), part 6, step 6. In the book of this lab these are chapters 23, 25 and 62.
