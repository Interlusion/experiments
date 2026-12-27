# There will be Blood

Measurements behind the post [There will be Blood](https://interlusion.dev/en/blog/there-will-be-blood/) ([German](https://interlusion.dev/blog/es-wird-blood-fliessen/)), online from 2 January 2027.

How many lines of code did the makers of the language [Blood](https://github.com/anomalyco/blood) add in the first 88 hours after its release?

```sh
git clone --bare https://github.com/anomalyco/blood blood.git
git -C blood.git log 5553fb19 -M --format='%H|%ct|%an' --numstat -- '*.blood' > numstat.txt
python3 lines_per_day.py numstat.txt
python3 lines_per_hour.py numstat.txt
```

**Result:** 1,198,068 lines added after the release commit, 514,668 removed. In 86 of 88 full hours it was more than 1,500. `per-hour.csv` holds the count per hour as `day hour,lines`.

**Limits:** every added line counts, blank ones, comments and reverts included. Moved code counts as added. Blood itself was not run.
