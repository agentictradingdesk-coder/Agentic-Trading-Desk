# feed_hour_copy_parts_only: scope

## Job
Copy one closed hour of the recorder into its hour tar, feed_v2_hour=(H).tar, with every file of live/hour=(H) and nothing else, read every member back against its source, and write the receipt beside the tar, by a small edition of copy_feed_v2_day_v1.py that no longer puts the sealed files of that hour in this one tar.

## Not its job
- It changes no other copy: --hour with --sealed-only, --day, and --day with --sealed-day give the same members as today, and --verdict still compares a tar with its own receipt, so an old hour tar that holds sealed files stays good.
- It adds no argument, no printed word and no exit code: only the member count of the hour tar is lower.
- It does not touch or write again a tar or a receipt that is already on SEAGATE8, and it deletes nothing.
- It does not change the packing, the two purges or the hourly cycle.
- It does not change the shape of the parts (point 4b, which waits for Baker's table).
- It does not put itself in place: the swap between two cycle jobs, and the comparison with one real old hour tar that comes before it, follow the request's "When to place it" and "Accepted when".

## Who calls it
DSK's hourly cycle, feed_v2_cycle_v1.py, once for each closed hour, to put the live parts of that hour on SEAGATE8; purge_feed_v2_hours_v1.py later removes the live hour from the Mac on the strength of this tar together with a good sealed-hour tar. The cycle and both purges import the program by its name, so the name stays the same.
