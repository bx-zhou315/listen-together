# Listen Together · 同听一道

A mobile-friendly listening app for the Sunday Mandarin talks of St Helen's Bishopsgate (福音之家). I built it so that my family, a few friends from church and their parents in China can listen to the same talks each week, wherever they are.

**Live site:** https://bx-zhou315.github.io/listen-together/

## Features

- 200+ Mandarin talks from November 2022 onwards, browsable by date or by Bible book, with search
- In-page player with playback speed, previous/next talk, series playback, single-talk repeat, archive shuffle, and resume from where you stopped
- Lock-screen controls, plus automatic reconnection when the network drops mid-talk (useful when listening on a walk)
- Bible passages in a large Kaiti font, with links to the church’s original PDF handouts where available
- Listening history, download to phone, and offline playback of downloaded recordings
- Adjustable text size and light/dark themes; works in any phone browser
- A built-in guide to keeping playback going on a locked screen, for iPhone and the main Android brands used in China (Xiaomi, Huawei/Honor, OPPO, vivo)
- Daily auto-update: a scheduled GitHub Actions job checks for new Sunday talks and adds them automatically

## How it works

| File | Purpose |
|---|---|
| `index.html` | App, archived talk list and links to church handouts |
| `assets/` | Botanical styles, paper texture, supplied lily collage, olive branches and gold brushstroke, plus six covers reused by sermon series |
| `scripture.js`, `occ-bible.json` | Shared OCCB passage lookup for archived and newly added talks |
| `build_occ_bible.py` | Rebuilds the verse index from the eBible OCCB Simplified USFX archive |
| `latest.json` | Talks published since the archive snapshot; the live site also checks the main-branch feed between Pages builds |
| `update.py` | Fetches new talks from the church's public resource library and writes `latest.json` |
| `.github/workflows/update.yml` | Runs `update.py` every Sunday evening and every morning, so talks uploaded late in the week are still picked up |

## Sources and copyright

A personal, non-commercial project shared privately with a small group; it is not an official St Helen's Bishopsgate resource and is not indexed by search engines.

- Talk recordings and handouts belong to St Helen's Bishopsgate ([st-helens.org.uk](https://www.st-helens.org.uk)). Audio streams directly from the church's servers and is not re-hosted here.
- Scripture: OCCB Simplified (2022), © 1979, 2005, 2007, 2011, 2022 Biblica, Inc., CC BY-SA 4.0. See [copyright and trademark notice](scripture-copyright.html) and the [original eBible resource](https://www.ebible.org/find/details.php?id=cmncbs).
- Font: LXGW WenKai (SIL Open Font Licence).
