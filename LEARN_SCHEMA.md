# Lesson format

Lessons are JSON files in `learn/<slug>.json` (slug: lowercase letters, digits, hyphens). Check them with `.venv/Scripts/python app/learn.py --force` (prints PROBLEM lines for anything invalid). Look at `learn/url-shortener.json` as the model of quality and tone.

Top level: `title`, `track` ("System design" = design-a-system questions, "Design fundamentals" = building blocks such as caching, consensus, queues, "Software engineering" = OS, networking, databases, OOP, patterns, security, testing, interviews, "Backend and cloud" = Django, DRF, FastAPI, asyncio, PostgreSQL, MySQL, SQLAlchemy, multi-tenancy, Docker, Jenkins, AWS, monitoring, "AI and ML", "CS fundamentals" = maths and core computer science behind the interview), `kind` ("design" for a "design X" interview question, "concept" otherwise), `level` ("Starter" | "Medium" | "Hard"), `position` (order within the track, integer), `summary` (one or two sentences), `blocks` (list). At least one block must be a `diagram` or `widget`.

Text may use `**bold**` and `` `code` ``. Everything else is plain text (it is escaped). Write original wording, calm and exact, sentence-case headings, no emoji, no filler. Code only where it truly helps.

## Blocks (each may have an optional `heading`)

- `text`: `body` (paragraphs separated by a blank line).
- `list`: `items` (strings).
- `columns`: `columns` = [{`title`, `items`}].
- `callout`: `tone` (idea | warn | tip), optional `title`, `body`.
- `table`: `columns` (strings), `rows` (lists of strings, same length as columns).
- `tradeoff`: `decision`, `options` = [{`name`, `pros`, `cons`}] (2 to 4), optional `pick` (an option name), optional `why`.
- `qa`: `items` = [{`q`, `a`}]. Put the real follow-up questions an interviewer asks, with crisp answers.
- `flashcards`: `items` = [{`front`, `back`}].
- `code`: `code`, optional `caption`.
- `calc`: `inputs` = [{`id`, `label`, `value`, optional `unit`}], `outputs` = [{optional `id`, `label`, `formula`, optional `fmt` ("bytes" or "num"), optional `unit`, optional `note`}]. Formulas use only numbers, + - * / ( ) and input or earlier output ids (lowercase letters, digits, underscore).
- `widget`: `name` from the list below, optional `props`, optional `caption`.
- `diagram`: animated architecture or flow picture played step by step.
  - `nodes`: [{`id`, `kind`, `label` (max 15 chars), optional `sub` (max 18), `x`, `y`}]. `x`, `y` are the box centre. Boxes are 144 by 52, so keep centres at least 160 apart horizontally or 70 apart vertically. Use a canvas of roughly x 70 to 800 and y 50 to 320; 3 to 8 nodes reads best.
  - `kind`: client | service | db | cache | queue | lb | cdn | blob | ml | external | worker (picks the icon).
  - `edges`: [{`id`, `from`, `to`, optional `label` (short)}]. A pair of opposite edges between the same nodes is drawn side by side.
  - `steps`: [{`title`, `text`, `nodes` (ids that appear at this step), `edges` (ids that appear), optional `flow` (edge ids a packet travels now), optional `focus`}]. Cumulative: things stay once shown. Every node and every edge must be introduced by some step. 3 to 7 steps, each explaining one idea.
  - Optional `caption`, `alt`.

## Widgets available (interactive, animated)

`lru-cache` (cache eviction, hits and misses), `load-balancer` (round robin, least connections, random), `consistent-hash` (ring, adding servers), `token-bucket` (rate limiting), `gradient-descent` (learning rate, momentum), `softmax-temp` (temperature, top-k, top-p), `bpe-merge` (tokenizer merges), `embedding-space` (cosine vs distance), `attention-heatmap` (self-attention weights), `bias-variance` (under and overfitting curve), `kmeans` (clustering rounds), `replication-lag` (async vs sync replication, stale reads), `btree-index` (index lookup and range scan), `queue-backlog` (producer rate vs worker rate), `hash-table` (collisions, resize), `sorting` (bubble, insertion, selection, merge, quick).

## What good looks like

Every lesson answers: what is it, why does it exist, how does it work (shown, not only told), when to use or avoid it, the trade-offs, the numbers, the pitfalls, and the follow-up questions an interviewer asks. Each lesson needs: a visual (diagram or widget) for the core idea, a `qa` block of the real interview follow-ups (4 to 8), and a `flashcards` block (3 to 6). Add a `tradeoff` or `table` wherever a choice exists, and a `callout` for a common mistake. Aim for 7 to 12 blocks. Facts must be correct; if unsure, leave it out.
