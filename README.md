[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/laylajenap/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/laylajenap/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

# The World Today — 3 December 2026

A program that draws one newspaper front page summing up the world's
news of Thursday 3 December 2026, as a 1024x1024 PNG.

**Lead story:** Warren Buffett dies at 96 — Berkshire Hathaway chief,
with tributes from Obama and Clinton.

**Also on the page:** Kim Jong Un arrives in Beijing; a 7.5 quake shakes
Alaska (tsunami warning) and a 6.8 quake hits Mexico; an Israel strike
kills two MSF staff at a Gaza clinic; Michael Caine dies at 93; the
Pentagon says China tested a new space weapon in orbit; India's Lok
Sabha passes the Delimitation Bill; a migrant boat sinks off Mauritania
(224 dead); November is the first month over 2C above pre-industrial
levels; Oxford's Word of the Year is 'slopaganda'.

## How it works

`main.py` (Python 3 standard library only) draws everything in code:
a hand-written PNG encoder (zlib + struct + CRC), a 5x7 bitmap font
held in the file, and rect/circle/line primitives for the masthead,
the Buffett portrait, and the two-column headline layout. No network,
no downloads, no randomness, no clock — running it twice writes
byte-identical output.

## Run

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Writes `out/entry.png` (1024x1024, under 1 MiB).

## Competition

make.fun `news-image-20261203` — "Sum up 3 December's world news in
one image". Free entry, $100 pot, deadline 5 December 2026 00:00 UTC.
