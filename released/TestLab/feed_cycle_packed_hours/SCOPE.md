# feed_cycle_packed_hours: scope

## Job
Run the recorder's hourly upkeep exactly as feed_v2_cycle_v1.py does today, by a small edition of that program in which a sealed hour whose own tar is missing, while its receipt, the sealed-day tar and the sealed-day receipt are all there, is counted as packed and named in one printed line, instead of being tried again and counted as a bad copy.

## Not its job
- It changes no other case of a sealed hour: when the hour tar is there nothing happens, when the hour tar and its receipt are both missing the hour is copied, and when only the receipt is left without a whole sealed-day pair the hour is still tried, refused and counted bad.
- It copies, purges and deletes nothing more and nothing less than today, apart from the tries of packed hours, which were refused every time.
- It does not change copy_feed_v2_day_v1.py, the two purges or the packing job.
- It does not judge whether the sealed-day tar is good: it looks only whether the file and its receipt exist, opens no tar and takes no sha256 for a packed hour. The purge of the sealed days reads that tar back before a day leaves the Mac.
- It does not treat the live hour tars in the same way: that loop stays as it is.
- It adds no argument and no exit code, and the CYCLE END line keeps its form.
- It does not touch the two leftover days, 23 and 26 Nov, on the Mac.
- It does not put itself in place: the swap between two cycle jobs, and the look at the first real cycle after it, follow the request's "When to place it" and "Accepted when".

## Who calls it
DSK's runner job, once for each pass of the recorder's hourly upkeep, with the same arguments as today, so the file name stays the same. Its reader is whoever looks at "CYCLE END bad copies N purge rc R" to decide whether a copy on SEAGATE8 needs attention.
