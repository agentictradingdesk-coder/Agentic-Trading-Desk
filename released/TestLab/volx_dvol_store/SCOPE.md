# Scope: volx_dvol_store

## Job
chains_v11.py is chains_v10 with one new argument, `--dvol-store PATH` (no default): when given, every job it files for a chain whose groups hold VOLX (VOLX, COMBO3, COMBO4) passes `--stores deribit_dvol=PATH` to the add-on pass (the A= line and the addon_day call), checks the store exists before the first addon_day call and names it in run.log, and carries `--dvol-store PATH` into the trap's re-calls, so the nightly X1.VOLX reads BTC DVOL from the SEAGATE8 store instead of the reader's Expansion default.

## Not its job
- Moving, copying or linking the DERIBIT folder to DVOL_ROOT (labowner ruled no move).
- Changing any other group's call (FLOWX, POSX, COST, BOOKX, LIQX, ...) or any reader's default store; a chain without VOLX gets text equal to v10's (only the trap's own file name differs).
- Changing anything at all when `--dvol-store` is not given: the job texts stay byte for byte v10's (file name aside).
- Reading or recomputing data: the DVOL values, the reader's file name and its pin (363a836292758985) are read by addon_day_v3 and prod_reader_deribit_dvol_v1 as they are; the tool only writes job texts and makes one isdir check per call.
- Changing addon_day_v3's store_map, addon_inputs_v1 or the DVOL reader.
- Rebuilding old days or a VOLX part swap of an old day (a separate ask).
- Pulling DVOL (TESTLAB for 20-22 Dec; DOWNLOADS_V1_3_1 for later days).
- Installing it in the nightly: a new daily chain edition that calls chains_v11 with `--dvol-store` and pins its sha16 is the TESTLAB seat's job.
- Filing into the real runner during tests: tests always use `--runner` with a temp folder and `--dry`.
- Giving PATH a default, or falling back silently to the Expansion store: a missing store is refused at filing (exit 2, nothing filed, message names PATH) and in the job (exit 8).

## Who calls it
The nightly build, once the TESTLAB seat installs it: daily_day (a new daily chain edition after DAILY_CHAIN_V1_0_2) files COMBO3, which holds VOLX, through chains_v11 with `--dvol-store /Volumes/SEAGATE8/volat_archive/seller_dl_20261020/deribit`. Baker reads the result: the first BUILT_<D>.ok after install, for a day whose BTC DVOL file is in that store, to decide whether X1.VOLX has left line 2 (request: Baker, 20261223T173600Z_labowner_bb0e29; design and ruling 1 by labowner).
