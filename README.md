# Sunday 6 December 2026 — The World in One Day

[![news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/dottiekuthe-tech/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/dottiekuthe-tech/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206)

An entry for the [make.fun](https://make.fun/bounty/news-image-20261206)
news-image-20261206 bounty: sum up the world's news of Sunday 6 December
2026 in one image.

## What it is

`main.py` (Python 3.13, standard library only, no network) draws a one-page
front page — "THE WORLD IN ONE DAY" — with **22 stories**, each verified to
have happened or been first reported on 6 December 2026, and each printed
with its own time, time zone and primary source:

- Northern Cyprus votes in parliament and local elections (Reuters) ·
  Eisenkot's deadline to form an Israeli government expires (Reuters) ·
  Czech PM Babis begins a visit to Vietnam (Reuters) · China Coast Guard
  fires a water cannon at a Philippine vessel (Reuters) · Gambia awaits
  presidential results (Reuters) · Trump names Mike Waltz press secretary
  (BBC) · US Army executes the Fort Hood attacker (BBC) · Jennifer Hudson
  sings for Pope Leo XIV at the Vatican (AP) · Senator-elect El-Sayed signs
  a book deal (AP) · storms lash Korea and Jeju (KMA) · Bondi remembers
  with the "We Are One" concert (Channel 7) · Bondi airspace closed to
  drones (CASA) · Mumbai opens a 340-km water taxi network (The Hindu) ·
  Georgia leads Texas 24–10 at half in the SEC title game (AP) · Seahawks
  RB Price out with a torn ACL (AP) · Rangers sign Tarasenko (AP) · Hughes
  scores twice as the Devils beat the Penguins 7–4 (AP) · Nichushkin's
  double lifts the Blue Jackets (AP) · No. 22 USC beats Oregon 81–75 (AP) ·
  No. 25 Pittsburgh stays perfect at 10–0 (AP) · Fears' triple-double leads
  Michigan State past Drake (AP) · East Carolina edges Radford 85–79 in
  overtime (AP)

See [STORIES.md](STORIES.md) for the verification notes on every story,
including the items checked and rejected for being from another day.

## How to run

```sh
python3 main.py
```

It writes `/output/entry.png` (1024×1024 PNG, under 1 MiB). The output is
byte-identical on every run. The text is drawn with a small 5×7 bitmap font
defined in the program itself, and the PNG is encoded by hand — no
third-party packages, no network, no files read at run time.
