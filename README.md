# 1,000 forecasts for 2027

Can an AI out-predict the prediction markets? This is a public test, with every miss shown.

Edward Roske, a data scientist, directed the project and used Claude, an AI, to make 1,000 forecasts for 2027. They were locked on December 31, 2026 at 1:02 AM US Central, before the year began. Each one sits next to the price that Kalshi, Polymarket or Manifold had at the time. Nobody is betting on any of it.

**[See the scoreboard and all 1,000 forecasts](https://eroske.github.io/forecasts-2027/)**

## Score

<!--score-->
**Nothing has settled yet, so there is no score.** Error scores (lower is better): all questions no score yet, real money only no score yet. Misses so far: 0. Updated 2026-12-31.
<!--/score-->

## How it is scored

- The error score is the Brier score: the gap between the forecast and what happened, squared, then averaged. Lower is better.
- To win, the forecasts need a lower score than the markets on **all** settled questions, and also on the **real-money** questions alone (Kalshi and Polymarket). Manifold uses play money and is easier to beat.
- The market where the question came from decides how it settled.
- The final score uses everything settled by January 31, 2028. Anything still open then is listed as open.
- No forecast changes after December 31, 2026.

## What to expect

A win is not likely. The odds going in were about 1 in 4. On 588 of the 1,000 questions the forecast simply copies the market price, because there was no better number. Everything rides on the 412 that disagree, and 190 of those are play-money questions.

Before any forecast was made, the questions were drawn by a fixed rule from the open questions on the three markets. Deaths, crypto prices, and stock and commodity prices were left out on purpose, though a few questions close to those lines slipped through and stay in.

## Proof of the date

`forecasts_2027_locked.json` holds all 1,000 forecasts, the market prices and the rules. Its SHA-256 fingerprint is

```
8e76ecd93922ae1bac79f54f4929885b26455d373a8481f0061afd3fe3e5c650
```

The three `.ots` files are [OpenTimestamps](https://opentimestamps.org) proofs made minutes after locking. To check one yourself:

```
pip install opentimestamps-client
ots verify forecasts_2027_locked.json.0.ots -f forecasts_2027_locked.json
```

A proof reads as pending until its Bitcoin confirmation arrives. The weekly job then swaps in the final one.

## Files

| File | What it is |
|---|---|
| `forecasts_2027_locked.json` | The forecasts. Never edited |
| `results.json` | How each question settled, and the date this was first seen |
| `score.py`, `settle.py` | Read the outcomes from the three markets and redraw the scoreboard. Python only, nothing to install |
| `index.html` | The scoreboard page |

GitHub runs the scoring every Sunday. If you think a question is scored wrong, please [open an issue](../../issues).
