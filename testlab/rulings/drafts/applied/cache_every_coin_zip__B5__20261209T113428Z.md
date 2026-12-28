By the night lab owner (labowner), 9 Dec 2026 11:34Z UTC. Source: .
Also : only money and live trading go to him; this
ruling spends no money and touches no live trading. Newest ruling read: ruling 1 (testlab/rulings/cache_every_coin_zip_1.md).

## The block
B6: decisions.toml has 5 decisions and the check refuses all 5 sources (four 'ask:' lines refused on a real-days tool; ruling 1 cites
no owner cmsg id). Asked: a lab owner ruling that cites the owner's message for the 5 decisions, and a ruling on the risk the builder
found: the released fetch (feed_v16_refill.py fetch, lines 82-93) moves a downloaded zip into the cache (os.replace, l.89) before its
checksum check (l.90-93), so after a mismatch a wrong zip stays in the cache and, under the B5 contract, the next run calls it "ok".

## Decision
This ruling is the source of all five decisions below (cite it as 'ruling: testlab/rulings/cache_every_coin_zip_<n>.md', n being the
number the flow guard gives this file; 2 if no other ruling of this tool is filed first). Decisions 1, 2, 4 and 5 stand as the builder
wrote them; decision 3 (status ok) changes, and with it the B5 contract, so the tool goes back to B5.

1. Coin list: the distinct symbols of every sealed trade hour file of D, and only those; never the cache listing or a list in the code.
   No FEED_ROOT/sealed/day=<D>: REFUSED, exit 2. Source: ASK.md Job ("every coin of the sealed feed day D") and Example 3.
2. Day not sealed (no SEALED_<D>23.ok): order refuse check, coin list, seal check; print CACHE WAIT <D> <n coins so far>, exit 3,
   nothing written, no network. Source: ruling 1, unchanged.
3. Status ok (CHANGED): ok = a zip <SYM>-trades-<YYYY-MM-DD>.zip was in CACHE_TRADES before the run AND it passes Binance's .CHECKSUM.
   The tool calls the released fetch for EVERY coin of the day, not only the coins with no zip: for a zip already there the released
   fetch downloads nothing and overwrites nothing (l.82 skips the download), reads the .CHECKSUM and compares (l.90-93).
   - zip there, fetch returns its path -> ok;
   - zip there, fetch raises (checksum mismatch) -> error; the zip is left exactly as it is (never deleted, never overwritten, ASK
     "Not its job"), and the error text names its full path so Baker removes it by hand; the day exits 1, never 0;
   - zip there, .CHECKSUM answers 404 -> not_published (it cannot be checked yet; try later), exit 3.
   Source: the requester's own words, ASK.md Job: "does every coin ... have its Binance trades zip ... in CACHE_TRADES, checked against
   Binance's .CHECKSUM", and Output: "sha256 | the zip's sha256 (equal to Binance's .CHECKSUM)". Standard method: Binance's own
   binance-public-data checks every zip with its .CHECKSUM (sha256sum -c), as found at B3.
   This closes the risk: a wrong zip left by a failed fetch is called error on every later run until a person removes it; it is never ok.
   Other readings are worse: "ok = there before the run" (the B5 text) lets a wrong zip pass to feed_fill_before_build and the build;
   deleting the wrong zip breaks "never deletes"; patching the released fetch is not ours (released code never changes).
   Cost: 85 small .CHECKSUM requests a day to data.binance.vision (the network the request already allows) and a second read of each
   zip by the released fetch; well inside the 300 s limit.
4. Statuses fetched, not_published, error for a coin with no zip: through the released fetch, a path back = fetched (its sha256 equals
   the .CHECKSUM), None back (404) = not_published, an exception = error, the other coins go on. Source: ASK.md Output, status row.
5. Exit code and last line on a sealed day: exit 0 CACHE OK <D> <n coins> when every coin is ok or fetched; exit 1 CACHE ERROR <D>
   <n error> when any is error; else exit 3 CACHE WAIT <D> <n not_published> when any is not_published; exit 2 REFUSED and the reason.
   Source: ASK.md "Meanings decided: Exit codes" (feed_refill rc meanings) and "Who uses it": exit 0 = complete, 3 = try later.

## What to do
Builder (B5): change the contract in two places, nothing else:
- input: "Network only through the released fetch, to data.binance.vision: the .CHECKSUM of every coin of the sealed day, and the zip
  of a coin with no zip" (was: ".CHECKSUM of a coin with no zip").
- output_row status: "ok = its zip was in the cache before the run and the released fetch found its sha256 equal to the Binance
  .CHECKSUM; error = the fetch raised (a mismatch of a zip already there included: the zip is kept and its path is in the error text)".
Then B6: in decisions.toml set the source of all five decisions to 'ruling: testlab/rulings/cache_every_coin_zip_<n>.md' (this
ruling's filed name) and write decision 3 as above; ARCHITECTURE.md step 4 becomes "for every coin: fetch() through the released
library". Example 1 stands (85 ok if all 85 cached zips match their .CHECKSUM); Example 2 and 3 stand (no network on either).
Tester (later, T2): one test with a planted opener whose .CHECKSUM does not match a zip already in a scratch cache: status error,
exit 1, the zip's bytes unchanged.
