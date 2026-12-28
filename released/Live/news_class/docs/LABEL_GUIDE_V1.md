# LABEL_GUIDE_V1: how to label a news headline (LIVE5, 23 Oct 2026, PAPER; ARCH_NEWS_CLASS_V2 section 7)

For the readers of the gold set: FIND (all 600 rows) and QUANT (the 100 shared rows). Frozen by sha16 on hb/LIVE5 BEFORE the first
label; a change is LABEL_GUIDE_V2 and the labels made under V1 stay V1's.
You see, per row: the title, the site, the link, the time (UTC) and the day's coin list. You do NOT see the classifier's answer,
and you never look at a price chart while labelling. Label from the text alone, as a trader would on reading it at that moment.

## 1. Four answers per row

1. COIN: which of the day's coins the story is mainly about (one, or several separated by '|'); MARKET if it is about the crypto
   market or the outside world as a whole; NONE if it is about nothing we trade or watch.
   A coin counts only when the story is really about it: 'Pepeto presale', 'AlphaPepe' are NOT PEPE; 'Sui Dynasty' is NOT SUI;
   'Monad' in a programming article is NOT MON. A name only inside a list of prices ('BTC, ETH, SOL slide') = MARKET.
2. STREAM: COIN (about one of our coins), CRYPTO (crypto as a whole: regulation of crypto, ETFs, stablecoins, exchanges, market-wide
   liquidations), POLITICAL (war, sanctions, tariffs, trade, elections, shutdowns, executive orders), TRADFI (central banks, rates,
   inflation, jobs, growth, stocks, bonds, the dollar, oil), OTHER.
3. KIND: delisting, listing, contract (leverage, margin, funding), maintenance, unlock, security (hack, exploit, depeg, halt),
   regulation, trade_policy, macro, partnership (or product), market (prices, flows, records), other.
4. ACTION: what you would want on the owner's screen at that moment.
   - ALERT: you would want a sound now. Something that can move a coin or the whole market in the next hour, from a source you would
     trust, and it is NEW.
   - MARK: worth a mark on the coin or market line, no sound. Real news about a coin or the market, but not urgent or not surprising.
   - NOTHING: noise, opinion, price commentary, promotions, old news, or not about us.

## 2. ALERT, with examples

- An exchange delists, settles or halts one of our coins' perpetuals (Binance futures, Hyperliquid): 'Binance Futures will delist
  XYZUSDT perpetual contract'.
- A leverage, margin or funding change on our coin's perpetual.
- A spot listing on Upbit, Coinbase or Binance spot: 'Upbit lists ABC (KRW market)'.
- A hack, exploit, drained bridge, depeg or chain halt of our coin: 'XYZ bridge exploited for 40 million dollars'.
- Crypto regulation from the SEC, CFTC, White House or Treasury itself: 'SEC approves spot ETH ETF options'.
- A tariff, sanction or trade action from the White House, Treasury, USTR or Commerce, even with no crypto word: 'Trump announces
  100% tariffs on China' (10 Oct 2025 is the model case).
- A war, missile strike, invasion, emergency rate cut, sovereign default or market-wide trading halt.
- The release itself of CPI, the jobs report, an FOMC decision or press conference (the headline of the number or decision).

## 3. MARK, with examples

- Any other exchange item about our coin: wallet maintenance, a network upgrade, an unlock notice.
- A real story about our coin from a desk: 'Solana ETF filings see record inflows', 'Chainlink partners with a big bank'.
- Medium macro: PPI, GDP, retail sales, ECB or Bank of Japan decisions, Fed speakers.
- A political or traditional market story that many outlets carry at once, without a shock: 'Senate passes budget bill'.

## 4. NOTHING, with examples

- Price talk and predictions: 'Can XRP hit 5 dollars?', 'Analyst says BTC could rally'.
- Promotions and presales: 'Best crypto to buy now', 'Pepeto presale passes 5 million'.
- Old news repeated, weekly roundups, explainers, opinion pieces.
- Stories about coins we do not cover, or not about markets at all.

## 5. Hard cases (decide this way)

- In doubt between ALERT and MARK: MARK. Between MARK and NOTHING: MARK if it is about one of our coins by its real name, else NOTHING.
- A threat counts like the act when it comes from the head of state or the agency itself ('threatens massive tariffs').
- A rumour or 'sources say' story: MARK at most, unless several outlets carry it in the same hour (then judge as the act).
- A headline that is only a site name or a cut title: NOTHING, and write 'torn' in the note.
- Several coins: list them all in COIN; the ACTION is for the most important one.

## 6. The form

One TSV row per item: item_id, coin, stream, kind, action, note (optional, short). Save the file whole; post its sha16 on your board.
Do not change a label after you have seen any classifier output or any price.
