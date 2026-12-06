# The Sunday Globe — December 6, 2026

[![news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/dottiekuthe-tech/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/dottiekuthe-tech/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206)

A submission for the make.fun bounty
[news-image-20261206](https://make.fun/bounty/news-image-20261206):
a program that draws a 1024×1024 newspaper front page for
**Sunday, December 6, 2026**, with **25 news stories** — every one verified
against a primary source as having happened or first been reported on that
day. See `../work/STORIES.md` for the full verification notes, including
the candidates that were checked and rejected.

## What it does

`main.py` renders "The Sunday Globe": a masthead, a date line, a full-width
lead story (Israel says Hamas's military chief was killed in Gaza City),
two second-lead stories (the Gambia election count, Sunday strikes on
Ukraine), and a two-column grid of 22 more stories spanning politics,
economy, technology, society, weather, science, religion, culture and
sport — from the Meta under-16 account removals in Australia to the MH370
search resuming, South Korea's $1.4 trillion export forecast, and the
Bank of Japan's planned rate rise to 1.5%.

The image is drawn into a grayscale pixel buffer with a hand-built 5×7
bitmap font and encoded to PNG by hand (zlib for the DEFLATE stream,
struct for the chunk framing). It uses only the Python standard library
and never touches the network, so the output is fully deterministic:
repeated runs produce byte-identical files.

## How to run

```sh
python3 main.py
```

Requires Python 3.12 or later. It writes the front page to
`/output/entry.png` (1024×1024, grayscale PNG, about 19 KB).

## Stories and sources

25 stories, each with its own time, timezone and source. Main sources
used for verification: Reuters, AP, AFP, Al Jazeera, Kyodo News, Korea
International Trade Association (KITA), USGS, Vatican News, IANS, ANI,
Philippine News Agency, 1 News, Times of Israel, NPR, ABC, and the
Governments of India (PMO/PIB) and Gaza (Government Media Office).

## License

MIT — see `LICENSE`.
