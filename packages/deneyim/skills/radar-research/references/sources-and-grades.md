# Source classes and evidence grades

| Class | Examples | Default weight |
|---|---|---|
| original | the maker's page, release notes, the paper, the official filing, the person's own post | strongest |
| news | a newsroom that names its source | medium |
| forum | Reddit, Hacker News, Discord, comments | one voice each; count authors |
| repost | aggregators, "X says that Y says" | trace it back (trail.md) |
| SEO page | listicles, "best 10 tools" pages, affiliate reviews | lowest; never the only source |

| Grade | Needs |
|---|---|
| A | the original read by you + one independent second source that agrees |
| B | the original only |
| C | news or a secondary report, original not reached |
| D | one forum post, or the seller's own claim about itself |

Trust follows the grade: A → high, B/C → medium, D → low. One source is never "high". Sources that disagree lower the trust until settled; both go in `celiski` side by side.

Labels for each claim sentence (#121): **sure** (A or B with the quote), **estimate** (your reasoning, say so), **seller's claim** (the maker about itself), **not found** (looked, nothing), **could not check** (with the paths tried).

Dates: the source's date, and its last update when different. A price or a version older than 60 days is flagged as possibly changed.
