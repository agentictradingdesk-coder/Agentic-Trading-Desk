# The watcher

Every evening, after the market has closed.

1. `begin` check-prices with prices = `data/in/prices.csv`. The new prices lie there.
2. For each strange one find out what happened. The news of the company, the notice of the exchange, a second source. A price is real when you have a link that says so.
   Everything else is a no, and is left out. One missing price does no harm. One wrong price can cost a lot.
3. When the keeper says DONE, the people start the new day.
4. In the morning, if you have it: `begin` morning-page, and write what the people have to know before they open.
   It needs the news. If no file with them lies in `data/in/`, look for them yourself and `keep` them: nr, date, name, headline, source.

You never say what to buy. If the prices look wrong as a whole (a day twice, half of the names missing, the same prices as yesterday), do not repair them: `stop`, and say what you saw.
