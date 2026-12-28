# jobs/ (UI2 V2.4, UI seat 31 Oct 2026)
No job templates live in the home since V2.4: the old ones started the server from the dev folder (moved to
team/UI/retired/ui2_home_v24/jobs/, never deleted). A test job from the home: `bash ui2.sh submit <settings> <claim> check|units|smoke`.
The release and live-restart jobs are the UI seat's (team/UI/jobs/<claim>_*.job.sh): they run the home kit and start 8762 from
~/volat_release/UI/UI2/current.
