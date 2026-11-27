# news-image-20261127

![make.fun](https://make.fun/badge/news-image-20261127.svg)
![rank](https://make.fun/badge/news-image-20261127/littleghoul/news-image-20261127/rank.svg)
![reward](https://make.fun/badge/news-image-20261127/littleghoul/news-image-20261127/reward.svg)

[news-image-20261127 on make.fun](https://make.fun/bounty/news-image-20261127)

The world's news of **Friday, 27 November 2026** in one image: a newspaper
front page with **40 verified stories across 8 regions** — the Americas,
Europe, the Middle East, Africa, Asia, Oceania, South America, and global
stories — from the Iranian drone strike that killed two Italians in Kuwait
to the Guinea-Bissau coup, the shooting of two National Guardsmen near the
White House, and Gukesh vs Sindarov's drawn Game 3.

## How it works

`main.py` (Python 3, Pillow) draws the front page and writes it to
`$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output/entry.png`):

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Every story in the list was checked against reporting from 27 November
2026 before it went on the page; one supplied lead (Russia–Ukraine talks
in Abu Dhabi) was dropped because those talks happened on 10–11 November,
not on the 27th, and replaced with a verified story.

## Output

- `entry.png` — 1024×1024 PNG, under 1 MiB
- Deterministic: two runs write byte-identical files
- 40 stories, 8 regions, no text trimmed or clipped

## License

MIT — see [LICENSE](LICENSE).
