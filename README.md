# Know That Beat (repo name: songdeck)

Called Track Record until v1.1 (Dec 30, 2026), so older notes below use that name. The printed-card site (`cards.html`) still does: see `NAME` in `index.html`.

Know That Beat is a music trivia game: guess the year, the streams or the song.
Tagline: **You know the songs. Prove it.** (since `songdeck-v157`)
It has two halves that belong together:

- **A printed deck of 963 cards.** Each card has its own QR code.
- **This website**, https://zachzc3.github.io/songdeck/. Scanning a card opens it with
  that card's number (`?s=s001` to `?s=s963`) and gets that card's song ready to play
  from YouTube. The video stays covered until you flip the card and see the answer.

You can also play without the cards, since the site can pick songs at random.

| Game | How it works |
| --- | --- |
| Timeline | The original game, called Track Record until v157. Build a timeline, on the phone or with the real cards. Place each song by when it came out. |
| Higher or Lower | Place each song by Spotify streams or Billboard peak. |
| Closest year | Everyone guesses the year at once. |
| Human Shazam | Hear a few seconds. First to name the song wins the card. |
| Play solo | The same games on your own, for a set number of songs or a race to a score. |
| Free play | Just play songs, no scores. |

## Two sites, one game (since `songdeck-v1.0.3`)

Since v1.2.0 the game is `game.html`. Notes below from before that call it `index.html`, which now only sorts visitors: `?s=` goes to `cards.html`, `?c=` and new visitors go to knowthatbeat.com, and players with saved scores choose to bring them.

| Site | For | What's different |
| --- | --- | --- |
| https://knowthatbeat.com/ | Everyone. This is the link to share. | Nothing about printed cards, QR codes or bonus songs. Every game uses all the songs. |
| https://zachzc3.github.io/songdeck/cards.html | Zach, with the printed deck | Scanner, Real cards, chips, card numbers, Original Deck / Expanded Library |

- `cards.html` is a small page that loads `game.html` at its own address. In `game.html`, `CARDS` is true there.
  Change the game here once and both sites get it. The [knowthatbeat](https://github.com/zachzc3/knowthatbeat) repo copies it every day; run **Sync and publish** there to do it right away. Anything about the printed cards goes behind `CARDS`.
- The printed QR codes still open the first address with `?s=`. `index.html` sends those straight to `cards.html`.
- The public site never links to `cards.html`, and search engines are asked to skip it. It isn't private: anyone with
  the link, or who scans a card, can open it.
- The two sites have separate storage, so scores aren’t shared between them. `transfer.html` copies them from the old address to the new one.
- Links and scores shared from either site point to the public one.

## Stealing and progress bars (`songdeck-v1.3.0`)

- **Stealing** is a setting (Bonuses, off by default) for group Timeline and Higher or Lower on the phone. `game.steals` turns it on and `p.steals` is what each player has left. Start with 2, hold up to 3 (`STEALS_START`, `STEALS_MAX`).
- After Lock in, the turn waits (`judge.locked`) for one other player to steal (`judge.thief`, `thiefGap`, `took`). It costs one steal, hit or miss. If nobody has a steal, the card flips right away.
- It replaces the Challenge card option while it's on. Real-card games keep their own steals, paid for with chips.
- **Progress bars** (`goalBar()`) show points toward the target in group games that have one.

## THE RULE: every QR code must always open its own card

**The physical cards are already printed and can't be reprinted.** The website can change;
the cards can't. Scanning any card, today or years from now, must bring up the same song
that is printed on it. No feature, cleanup or redesign is worth breaking that.

Never:

- change, reuse, swap, renumber or remove a card number (`s001` to `s963`)
- point a card number at a different song, or change its title or artist
- set a custom domain on this repo (knowthatbeat.com belongs to the `knowthatbeat` repo)
- change the web address: the GitHub username, the repo name `songdeck`, or the `?s=` link format
- rename or remove `cards.html`, or the line in `index.html` that sends `?s=` links to it
- make the repo private, turn off GitHub Pages, or otherwise take the site down

Fine to change:

- **A card's video**, if the old one is gone, as long as it's the same song by the same artist.
- **A wrong year**, only with Zach's approval and an entry in `build/approved-years.json`.
  85 cards have one. They still show the old year in print, and the site uses the corrected year.
- **Design, games, scoring and settings**, as long as a scanned card still opens its own song.
- **New songs**, only in `extras.json` with `x` numbers. They never get a card number.

Before every publish, run `python build/check_deck.py` and don't push unless it passes.
The same check runs on GitHub after a push, but it only reports a problem. It does **not**
stop a bad version from going live. It also can't tell whether a new video is the right
song, or whether the `?s=` links still work, so listen to new videos and open a few card
links (say `?s=s001`, `?s=s500` and `?s=s963`) after changing the page.

## The printed cards are locked

`build/card-lock.json` is a snapshot of all 963 cards (id, year, title, artist).
`build/check_deck.py` runs on every push (`.github/workflows/check-deck.yml`) and
fails if songs.json drifts from it: a card added, removed or renumbered, or a
card's year, title or artist changed. A changed YouTube id only warns, so you
can swap a dead video. The Monday job only touches stream and chart numbers, so it
always passes, and it runs this check before saving. Run it yourself with `python build/check_deck.py`.

## Weekly numbers (streams and Billboard)

`.github/workflows/refresh-streams.yml` runs on GitHub every Monday, so no computer has
to be on. Run it any time from the Actions tab: **Refresh streams and Billboard**.

| Numbers | File | Source |
| --- | --- | --- |
| Spotify all-time streams | `songs.json`, `extras.json` | [kworb.net](https://kworb.net/spotify/) |
| Billboard Hot 100 peak and weeks | `charts.json` | [UT Data](https://github.com/utdata/rwd-billboard-data) (MIT License) |

- Both cover the cards and the Buckhouse songs. A new Buckhouse song gets its numbers at the
  next Monday run; until then it sits out of Higher or Lower.
- If one source is down, the other is still saved and the run is marked failed.
- **Streams** use the main recording: live takes, remixes and re-recordings are skipped
  unless the card is one. If a count drops by more than 10%, the script assumes it found
  the wrong recording and keeps the old number. A song with no match keeps its last number
  and its date. If under 85% of cards match, nothing is saved.
- **Billboard** isn't saved if the file looks incomplete, the newest chart is over four
  weeks old, or a card's chart history shrank.

## How it was built (older notes)

From here down is the build history, oldest first. Where it disagrees with a later section or
with the top of this page, the newer one is right. The beta became the main page on Dec 11, 2026.

### Beta: what's in it

| Piece | File |
| --- | --- |
| Page (mode toggle, Buckhouse, scanner buttons) | `beta.html` |
| Saved settings and game events | `js/store.js` |
| In-page camera scanner | `js/scanner.js` |
| QR decoder for iPhone (jsQR 1.4.0, Apache-2.0) | `vendor/jsQR.js` |
| Save and restore stats | `js/backup.js` |
| Vinny, the guide (was DJ Z) | `js/djz.js` |
| **Your local-save layer** | `js/local-save.js` |
| Bonus songs for Buckhouse | `extras.json` (built from `build/extras.csv`) |
| Home screen icons and beta manifest | `icons/`, `manifest-beta.webmanifest` |

**Track Record** is the game's name on the beta: the title (all CSS, the O in
RECORD is a record that spins while a song plays, with a timeline of years under
it) is big on the home page, on setup and the winner screen, and small in the top
bar. The beta's page title and phone app name are Track Record; the live Song
Deck page and the repo keep their names.

**Home page** is the first screen (unless a game is in progress, which reopens
where it was). It lists the game modes (Classic, Buckhouse; add more in `MODES`
in beta.html), Resume game when one is going, and Free play. The house button in
the top bar goes home from any screen without losing the game. Menu has
Restart with the same players (scores back to zero, after a confirm).

**The video is covered** while a song plays: a card in the player's color with
their icon and the timer, so nobody sees the title. Flip card lifts it. Peek at
video lifts it early for that song only.

**Game setup** comes after picking a mode. Pick Classic or Buckhouse, a default song
length (starts at 1 min), and points to win (5, 8, 10, 15 or 20). Add up to 8
players, each with a name, a color, a music icon and a song length: Default,
15s, 30s, 1 min, Full song, or Custom (any number of seconds, 5 to 600). Press Go.

**Turns:** the screen says "Kai's turn" in Kai's color. Scan a card (or Random,
or type a number), Play plays Kai's length, Flip card shows the answer. Then tap
what Kai got: placed it right on the timeline (+1 point), title (+1 chip),
artist (+1 chip), or "Stolen?" if another player pays 3 chips to take the
point. 7 chips turn into a point at the end of each turn. Next passes to the next
player; the first to the target wins, with a Rematch button. Tap any player on
the scoreboard to fix their points, chips or song length. Menu has Change
players, Free play (the game stays saved) and End game. The game survives a
reload (`sd_game`). No typing answers: players judge out loud.

**Light or dark:** the page follows the phone's setting until someone taps the
sun / moon switch at the top (on every screen). Each phone remembers its own
pick (`sd_theme`). The video box stays hidden until a song is up.

**Free play** is the old one-screen DJ page, with no players or scores. A link
with `?s=` opens straight into free play on that card.

**Classic** plays exactly the song on the card, the same as the live page.

**Buckhouse** is Classic with more songs: Random can also play the songs in
`extras.json`, which have no card. A scanned card always plays its own song.
**New game** clears the played list; it also clears after 8 hours without a pick.
The mode is saved per phone (`sd_mode`) and applies from the next card.

**Scan card** opens the camera inside the page, so a whole game stays in one tab.
It reads the full card URL, `s042`, or `42`, and ignores QR codes that aren't
cards. The camera turns off as soon as it reads a card, on Cancel, and when you
leave the page. You still tap Play, so the phone never blocks the sound.

## Try the beta on your phone

Open `https://zachzc3.github.io/songdeck/beta.html` (same folder as the live
page; the camera only works over https, which GitHub Pages gives you).

1. Set up two players and press Go. On the turn screen tap **Scan card**, allow
   the camera, point it at a card. Tap Play, then Flip card and score it.
2. Try a Buckhouse game and tap Random a few times: some songs have no card.
3. A printed card scanned with the phone's own camera still opens the **live** page,
   as before. The beta only reads cards through its own Scan button (or the number box).
4. To add the beta to your home screen: Safari Share > Add to Home Screen.
   On iPhone the home screen app and Safari keep separate settings, so pick the
   mode in the one you play from.

If Safari asks for the camera every time: aA menu > Website Settings > Camera > Allow.

## Bonus songs (extras.json)

`build/extras.csv` holds the 491 songs Zach approved (last added Dec 19, 2026), with their videos. To add more, add rows
with an `x` number that has never been used (next: `x0634`), then run
`python build/build_extras.py --no-search` and `python build/check_deck.py`.
Rows marked `check` in `confidence` stay out of the game.

To look up a missing YouTube id instead of pasting one:

```
python -m pip install yt-dlp
python build/build_extras.py --limit 10   # try 10 first
python build/build_extras.py              # then the rest
python build/check_deck.py
```

The script searches YouTube for each row, prefers official uploads, checks each
video can be embedded, writes the id and length back into the CSV, and writes
`extras.json`. You can also run it from GitHub: Actions > Build Buckhouse extras >
Run workflow (YouTube sometimes refuses GitHub's servers; if most rows come back
empty, run it on your computer). Listen to a few per decade before you push.

Until extras.json has songs, the game doesn't offer Buckhouse in setup.

## Your local-save layer

Put it in `js/local-save.js`. beta.html loads it after `js/store.js` and before
the game starts. Listen for game events with `SongDeckStore.on(name, fn)`:
`pick`, `play`, `reveal`, `newgame`, `mode`, `deadvideo`, `ready` (what each
sends is listed at the top of `js/store.js`). Read and write with
`SongDeckStore.getJSON(key, fallback)` / `SongDeckStore.setJSON(key, value)`,
using your own `sd_` keys. Don't reuse `sd_cliplen`, `sd_video`, `sd_mode`,
`sd_played`, `sd_game` or `sd_theme`. Game events: `game:start`, `turn`, `score`, `game:end`, `theme`.

## Checking that every card's video plays on the page

Some YouTube videos won't play inside another site: the owner turned that off,
the video was removed or made private, it's age-restricted, or it's blocked in
the US or kept for Music Premium members. The page then can only offer Open in YouTube.

1. **Check:** Actions tab > **Check card videos** > Run workflow. It tests every
   card (and bonus song) and shows the list of blocked ones on the run's summary
   page. The full list is saved to `build/video-report.md`. It also runs weekly, and
   the run is marked failed if any song is blocked, so GitHub can email you.
2. **Suggestions:** with "suggest" ticked (the default) it looks for another
   upload of the same song for each blocked card that does play, and writes them
   to `build/video-swaps.csv`. Nothing is changed yet.
3. **Approve:** open `build/video-swaps.csv` on GitHub, check the new videos, and
   put `yes` in the apply column for the ones you want (pencil icon to edit).
4. **Apply:** Actions tab > **Apply video swaps** > Run workflow ("rows marked yes",
   or "every proposal" to take them all). Each new video is checked again, only the
   video id changes, and the card guard runs before it commits. Card numbers,
   titles, artists and years never change, so the printed cards keep working.

How sure it is: "removed", "owner turned off playing on other sites", "blocked in this
country" and "Music Premium" are YouTube's own answers and are reliable. A good video
usually shows as *public, and YouTube reports no block*: YouTube's bot check stops the checker
from pressing play, so it can't promise the sound works or rule out an age limit.
Each run tests itself, before and after, on 13 videos known to be blocked and 5 known to be good. If it
can't tell them apart it fails and saves nothing (until Dec 27, 2026 it missed all 13).
The replacement search stops after 35 minutes and the next run carries on.

Locally: `python build/check_videos.py`, `python build/suggest_swaps.py` (needs
`pip install yt-dlp`), `python build/apply_swaps.py`.

## Main page and backup (Dec 11, 2026)

Track Record is now the main page (`index.html`), so every printed card's QR code
(`?s=` + card number) opens it with that card loaded. Card numbers, songs.json and
the QR addresses didn't change.

- `classic.html` is the old Song Deck page, kept as a backup (same cards, same `?s=`).
- `beta.html` now just forwards to the main page, keeping `?s=`.
- `sw.js` (cache `songdeck-v8`) is network-first: phones get the newest page when
  they're online and use the saved copy offline. A phone that had the old page
  saved may show it once more; the next open shows Track Record.

## Streams mode (live Dec 11)

The main page has a third mode, **Streams**. The game in progress is saved in
`sd_game` like the others; the Streams choice itself is kept in `sd_mode_streams`,
so `classic.html` and `beta.html` (which read `sd_mode`) never see an unknown mode.

- Everyone starts with one face-up song in their row, sorted by all-time Spotify streams.
- On your turn, play the song, tap the gap in your row where you think it goes,
  then **Lock it in and flip**. Right spot: +1 point and the song joins your row.
  Wrong: the row shows where it really goes, and another player can spend 3 chips
  to take the point and the song.
- Title and artist still earn a chip each; 7 chips trade for a point.
- Stream numbers show 3 significant figures (1.02B, 845M) so close songs don't look equal.

The page before Streams is commit `e6528e0`'s `index.html` if it ever needs to go back.

**Right, wrong and streak (Dec 11):** each player's turn screen shows how many songs
they've placed right and wrong and their current streak in a row (🔥 from 3). The flip
shows the new tally, or "Streak ends at N". The scoreboard shows wrong and streak, and
the final standings show wrong and best streak. It's read from the game log, so games
already in progress get it too. The page before this is commit `ad08fad`'s `index.html`.

## Years picker, Closest year, Human Shazam (live Dec 11)

Three additions on the main page (`index.html`). Closest year and Human Shazam are
stored under the same own mode key as Streams (`sd_mode_streams`), so `classic.html`
and `beta.html` never see them. `songs.json` and the printed cards are unchanged;
`dates.json` is cached by the service worker (cache `songdeck-v10`).

- **Years** (on every game's setup): All years, Pick decades (tap any mix, each shows
  its song count), or Exact dates (from / to, to split a decade any way you like).
  Random only picks songs inside the range and won't repeat a song in a game. A
  scanned card outside the range asks "Play it anyway?". Buckhouse keeps its surprise
  song inside the range; Streams deals starters from it.
- **How dates work:** a range goes by the card's printed year. Inside that year the
  first release date in `dates.json` places the song. A song with only a month counts
  as the 15th; only a year, or a found date in a different year from its card (the
  cards still being checked), counts as July 1 of the card's year. When a card's year
  is fixed to match its found date, the exact day kicks in by itself.
  Rebuild with `python build/make_dates.py release-dates-all-963.csv`.
- **Closest year:** one player picks the song (turns rotate), everyone hears it and says
  a year at once, then the years go in (type or +/-). Closest to the card's year gets
  the point; ties all score. Title and artist each earn a chip for whoever named them.
- **Human Shazam:** a 3, 5 or 10 second clip from the top of the song, video covered.
  First to name the song wins the card (1 point); artist earns a chip. Nobody?
  "Play N more seconds" carries on from where it stopped.
- 7 chips still trade for a point. Steals aren't used in these two modes, since
  everyone is already guessing.

The page before these three additions is commit `5fb6222`'s `index.html` if it ever needs to go back.

## Solo, 10 songs (live Dec 11)

The home screen has a "Play solo · 10 songs" row at the top. Solo games save like any
game (`sd_game`); best scores are kept on the phone in `sd_solo_best`.

- Solo fits the modes the phone can judge by itself: **Streams** (your row, right or
  wrong spot), **Closest year** (type a year; counts if exact, or within 1, 2 or 3
  years, your pick, default 2) and **Human Shazam** (clip plays, you tap "I named it").
  Classic and Buckhouse aren't offered solo, since they're judged on a table timeline.
- Short setup: mode, song or clip length, years. No players or points to win.
- Ten songs, no repeats, no skips. Then "7 out of 10", the list of songs with ✓/✗,
  and your best score per mode (Closest year keeps one best per "counts as right").
- Chips and steals are off in solo.

The page before solo is commit `05a02e3`'s `index.html` if it ever needs to go back.

### Solo Track Record (live Dec 11)

The first solo game is **Track Record** (code name `timeline`): the real game on the screen. You start
with one song in your row; each new song you hear, you tap where it goes by release
year, oldest at the top. Right spot keeps the song in your row and counts toward your
score out of 10. Two songs from the same year count as right either way round (the
card's printed year decides). It only shows in solo, not in the group game list.

The page before solo Timeline is commit `3c101f4`'s `index.html` if it ever needs to go back.

### One Play solo button, then a round (live Dec 11)

Home has one **Play solo** button. It opens a screen to pick the game (Track Record,
Streams, Closest year, Human Shazam) and the round:

- **Set number of songs:** 5, 10 or 20. Score is right out of N.
- **Race to a score:** 5, 10 or 20 right. Score is how many songs it took (fewer is
  better).
- **Custom…** next to either one lets you type any number from 1 to 100 (say, first
  to 25). A race stops at 100 songs, or 5 times its goal if that's more.

Bests are kept per game and round in `sd_solo_best`. The old 10-song keys (`streams`,
`closest:2`, ...) are still the 10-song bests; other rounds add `|songs:5` or `|race:10`.

The page before this change is commit `ae18d9b`'s `index.html` if it ever needs to go back.

Custom round sizes were added after commit `033ad35`; that commit's `index.html` is the page without them.

### Billboard mode (live Dec 11)

The main page has a **Billboard** mode, for party and solo. It plays like Streams, but
your row is sorted by how high each song got on the Billboard Hot 100:

1. Best peak at the top (#1 beats #2).
2. Same peak: more weeks at that peak ranks higher.
3. Still tied: more weeks on the chart ranks higher. A full tie fits either side.

The numbers are in `charts.json`, built by `build/build_charts.py` from UT Data's weekly
Hot 100 file and refreshed every Monday (see "Weekly numbers"). 819 of the 963 cards have a chart run. Songs that never made the
Hot 100, and songs released before it began on 4 Aug 1958, are left out of Billboard
mode (it won't deal them, and scanning one asks for a different card).

The page before Billboard mode is commit `df1a46e`'s `index.html` if it ever needs to go back.

### Track Record for party games (live Dec 12)

Track Record is now a group game too. Each player or team keeps its own timeline:
everyone starts with one song, and on your turn you place the new song by year among
the songs on your timeline. Right spot = 1 point and the song stays on your timeline;
the same year counts on either side. Chips, steals and points to win work as in Streams.

The page before this change is commit `f76348b`'s `index.html` if it ever needs to go back.

### Lock button fix (Dec 12)

In the row games (Track Record, Streams, Billboard) the "Lock it in and flip" bar used to
stick to the bottom of the screen and cover the lowest spots in a long row, so a tap
meant for a spot could lock in an earlier pick instead. Now the lock button shows right
under the spot you picked, the bottom one no longer floats over the row, and a wrong
answer shows "You put it here" next to the "Right spot" card. Prior page: `24159f8`.

### Song count after the flip (Dec 12)
After a right answer the header counts the new song too, so it matches what's shown. On a wrong answer the right spot reads "Right spot · not added". Prior page: commit 021f84e (`git checkout 021f84e -- index.html sw.js`).

### Final release dates and year corrections (Dec 14, 2026)
- Zach's final workbook (Name-That-Song-Final) is now the source for years and dates.
- songs.json: 85 card years corrected. The printed card still shows its old year; the site
  (flip, timelines, Closest year, years picker) uses the corrected year.
  build/approved-years.json lists each one (printed year and new year), and
  build/check_deck.py allows exactly those changes and still fails on any other.
- dates.json: all 963 release dates at their real precision (849 exact day, 97 month,
  17 year only). The page makes its own sort date from these; nothing invented is stored.
- s001 We'll Meet Again now plays the 1939 Novachord recording (YouTube h1xrofiEa4w,
  start 0) instead of the 1953 orchestral remake (HsM_VmN6ytk).
- Card ids, ?s= links and every other video and start time are unchanged.
- Backup: backups/2026-12-14-before-final-dates/ (songs.json and dates.json as they were).
  To roll back, copy both files back over the top and delete build/approved-years.json.

### Release dates, version 2 (Dec 15, 2026)
- dates.json now matches SongDeck-Release-Dates-v2.xlsx: 24 dates changed, no years changed.
  Precision is now 872 exact day, 78 month only, 13 year only.

### Timeline by month + year (Dec 15, 2026)
- Track Record (solo and group) has a "Place songs by" choice: Year (default, as before) or
  Month + year. The same month counts on either side. Exact days are never shown or judged.
- Songs whose month is in doubt are listed under `noMonth` in dates.json, with the reason. They sit
  out of Month + year only, as do songs with just a year. Delete a line there to bring a song back.
  946 songs can be played by month.
- `playMonth` in dates.json holds the most likely month (an estimate) for 10 songs where it differs
  from the workbook. The game uses it for Month + year and for Exact dates ranges; `dates` is untouched.
  build/make_dates.py keeps both lists when it rebuilds.
- Solo best scores for Month + year are kept apart from the Year ones. Cache: `songdeck-v22`.

### Decades are a rule, not a game (Dec 15, 2026)
- Decades was briefly its own game. It's now only the Years setting (Pick decades), in every game.
  A Decades game saved on a phone carries on as Track Record by month + year.
- Counts in the years picker only include songs the chosen game can use (Billboard: Hot 100 songs).
- Row games: if every song in the chosen years has come up, songs nobody kept come back around.
  Before, Random would pick from outside the chosen years. Cache: `songdeck-v25`.

### Date range dropdowns (Dec 15, 2026)
- The years picker's Exact dates is now Date range: month and year dropdowns for From and To.
  Both months are included in full, and the ends swap if they're back to front. Cache: `songdeck-v24`.

### Higher or Lower (Dec 15, 2026)
- Streams and Billboard are now one game, Higher or Lower, with a "Rank songs by" choice in setup.
  The rules haven't changed. Inside, the modes are still `streams` and `billboard`, so saved games and
  solo best scores carry over. Cache: `songdeck-v26`.

### Half points, and drawing your first card (Dec 15, 2026)
- Group setup has a bonus choice for naming the title or artist: Chips (default, as before) or Half
  points: ½ each, so a song is worth up to 2 points. Half points has no chips and no steals.
- Group games no longer deal a starter song. Each player's first card is a draw: they can name it for
  the bonus, then it starts their timeline or row. No placement point, and it isn't counted as right or
  wrong. This covers Classic, Buckhouse, Higher or Lower and Track Record. Solo still deals a starter.
  Cache: `songdeck-v27`.

### Half points in solo (Dec 15, 2026)
- Solo setup has the same bonus choice: Off (default, as before) or Half points. ½ each for title and
  artist, tapped after the flip, so 10 songs are out of 20 (Human Shazam: artist only, out of 15).
- Track Record and Higher or Lower then start with a warm-up card you draw and name. It isn't one of
  the round's songs; its bonus (up to 1) counts on top. With the bonus off, a starter is still dealt.
- A race counts points instead of songs right. Best scores are kept apart (`|half`). Cache: `songdeck-v28`.

### Buckhouse = Classic with more songs (Dec 15, 2026)
- Classic and Buckhouse are no longer games. A card always plays its own song. "Songs" is a choice in
  setup, solo and group: Classic (songs with a card, default) or Buckhouse (those plus `extras.json`,
  which have no card and come up with Random). `game.pick` is `card` or `more`.
- Extras have no month or card, so the choice is hidden for Month + year and Track Record with real
  cards. Higher or Lower offers it since `songdeck-v47` (Dec 21, 2026), using only the extras that have
  streams or a Hot 100 peak.
- The old Classic game, with the real cards on the table, is now Track Record > With real cards (mode
  key still `classic`). Saved Buckhouse games carry on there. Cache: `songdeck-v29`.
- The first 87 videos came from Wikidata's YouTube links, each picked by hand (YouTube blocks the search
  script as a bot). Rows marked `check` (year in doubt) are left out of the game even with a video.
- Switched off for now: `BUCKHOUSE = false` in index.html hides the choice (setup and free play) and skips
  `extras.json`. Set it to `true` once the songs marked Yes in the confirm sheet are in.

### Closest year: years off (Dec 15, 2026)
- Misses add up (`p.off`). Go past `game.limit` (25, 50, 100 or custom; exactly on it is still in) and you're out.
- Solo: a third round type, and the default for Closest year. Score = songs lasted. Bests: `closest|limit:50`.
- Group: "How to win: Fewest years off". Last one in wins. If the last ones go out on the same song, the lowest
  total of those wins; ties share. No chips or bonuses. Everyone still in needs a year before the flip.
- If every song in the chosen years has been played, the game ends there. Cache: `songdeck-v30`.

### Fair finishes, undo, and videos that won't play (Dec 15, 2026)
- Turn games (Track Record, Higher or Lower) finish the round before naming a winner, so everyone gets the
  same number of turns in regulation. In points games, tied leaders at or above the target trigger overtime.
  Overtime is whole rounds too: a lead of at least one full point at the end of the round wins, else another round.
  Where everyone plays every song (Closest year, Name That Track), it is checked after each song.
  In the on-screen group timeline, Win also offers Sudden Death. The tied leaders hear one song and must
  enter distinct years. The closest guess wins, with the earlier guess winning an equal-distance tie.
  Solo, Survival and years-off games keep their own rules.
- Undo last turn (group games): on the turn screen, the winner screen and in the menu. Goes back to the flipped
  card so the taps can be fixed; "Change the spot or the song" takes the flip back too. One step, kept in
  `sd_undo`. Scores fixed by hand since then are kept.
- A video that errors, or hasn't started after 12 seconds, says so and offers "Try another song", which
  doesn't use up a turn. Random skips videos that failed for good.
- New videos for s181 Voodoo Child and s295 The Logical Song (the old ones were removed from YouTube).
  Cache: `songdeck-v31`. Prior page: commit `edb7e73`.

### Phone play and saved games (cache `songdeck-v33`)

Printed links open in Free play even with a month timeline saved. A failed deck download can be
retried from the same link. Flipping cancels pending playback. Solo races keep scores beyond
300 songs, and starting a replacement game asks first. Phone controls and group setup are clearer.

### Track Record party preview (cache `songdeck-v34`)

Choose **Start a game** for a phone timeline or **Classic · real cards** for the table.
Only Classic uses the in-app camera. Printed `?s=` links still open directly in Free play.
Tap the record to play or pause, tap a gap, then lock in. Unfinished turns resume silently.
Open **Ready? → Rules** for optional group rules (off by default), or **Preferences**
on the home screen for shuffle, appearance, the card collection and screen wake lock.
The final recap includes a playlist and optional sharing. No server or build step is required.

Cache `songdeck-v35` removes manual card-number entry throughout the game. Classic still
scans printed cards, and phone-camera QR links still open their exact songs in Free play.

### Buckhouse is on (Dec 16, 2026, cache `songdeck-v37`)

`BUCKHOUSE = true`. `extras.json` was replaced by the songs marked Yes in "Buckhouse Songs - Confirm v3.xlsx"
(377 of 379; Mickey and Flashdance are already cards s455 and s466) plus Classical Gas from its Maybe Add tab.
Years follow the album when a song came out there first: Rock the Boat 1973, Patience 1988, Only Wanna Be with You
1994, Old Town Road 2018 (solo version), Because I Got High 2000. Rock Lobster is 1979, the recording that plays.
All 378 videos started in the embedded player; nobody has checked them by ear here.

### Song types, and 113 more Buckhouse songs (Dec 19, 2026, cache `songdeck-v38`)

- **Song types** in setup (group and solo) and free play: All songs, Leave some out, or Only these. The types are
  Christmas, Movie & TV, Other languages and 14 genres. Any mix can be picked; a song that fits one picked type counts.
  It works together with Years and Classic / Buckhouse. Saved as `game.mix`; free play keeps its own in `tr_mix`.
- Printed `?s=` links ignore it, so a card always opens. In a real-cards game, scanning a card of another type asks first.
- The types live in `tags.json`, built from `build/tags.csv` by `python build/make_tags.py`. Edit the CSV to move a song.
  New Buckhouse songs need a row there too; `check_deck.py` warns if one is missing. Genres and types are judgment calls.
  "Movie & TV" = made for, or made famous by, a movie, show or musical. "Other languages" = a big part isn't in English.
- The genre shown after a flip now comes from tags.json (no more OLDIES or WORLD). `songs.json` is unchanged.
- In current setup, open **Ready? → Rules** for **Song types** and, when enabled, **Songs**.
- Added x0521 to x0633 from "Track Record - Song Additions v2.xlsx" (all rows left in it except "In set"). 33 use the
  plain audio upload instead of the sheet's video, where the video ran longer or the link was Apple Music. Start times
  for videos with an intro come from [SponsorBlock](https://sponsor.ajay.app/) (CC BY-NC-SA 4.0).
  All 113 started in the embedded player; nobody has checked them by ear here.

### Songs discovered (Dec 19, 2026, cache `songdeck-v39`)
- The home screen counter covers Buckhouse songs as well as cards. They also count for the Fresh songs, Artist variety
  and Balanced decades shuffles now. Buckhouse songs heard before this weren't saved, so they start uncounted.

### "Something's wrong" button (Dec 20, 2026, cache `songdeck-v40`)

- After a flip, in every mode, a small link under the answer opens a sheet: pick what's wrong and/or type a note.
- Saved on that phone only, in `tr_reports` (song id → reasons, note, time, video at the time). Nothing is sent by itself. Since v1.0.2, "Save and send" opens a filled-in report (see REPORT in index.html).
- The home screen shows "Song problems" once there's at least one, with Copy, Share, Change and Clear.
  Each copied line has the song id, title, artist, year, problem and video, so it can be fixed from the list.
- Fixing a card song still follows THE RULE above: its video or an approved year can change, never the song. "Take it out" is for Buckhouse songs.

### Daily 10, and a better results page (Dec 20, 2026, cache `songdeck-v41`)

**Daily 10** is on the home screen: the same starter and 10 songs for everyone each day, in the same order, one try, placed by year. At the end you can share a row of ticks and crosses with no song names in it.

- No accounts or database. The phone's date picks the songs (`dailySongs()` in `index.html`). Day 1 is December 20, 2026 (`DAILY_FIRST`).
- It only uses the 963 printed cards. Those are locked, so every phone gets the same list even when Buckhouse grows. **Don't change the shuffle in `dailySongs()` or the card numbers**, or people on different versions would get different songs.
- Each day takes 14 cards: a starter, 10 songs and 3 spares. A spare only comes in when YouTube says a video can't be played. Nothing repeats for 68 days.
- It has its own save (`tr_daily_game`), so it never touches a game in progress. Scores by day are in `tr_daily`. One try is per phone.

**Results page:** tap any song to hear it again, open it in YouTube or report a problem. In Track Record and Higher or Lower, a miss also says where you put it and how far off it was. The playlist after a group game works the same way.

### Your stats, and Practice my misses (Dec 20, 2026, cache `songdeck-v42`)

**Your stats** (home screen): how often you place songs right, overall and by decade, plus titles and artists named, the other solo games, the Daily 10 and the songs you've missed.

- Only solo games and the Daily 10 count. In a group game the phone can't tell which player is you. It's all kept on the phone: totals in `tr_stats`, missed songs in `tr_misses`.
- The decade numbers come from Track Record (placing songs). Titles and artists only count in games that ask for them (half points).
- The first time this version opens, it counts the last solo game and Daily 10 still saved on the phone. Older games weren't kept.

**Practice my misses:** a solo round of up to 10 songs whose year you got wrong. You start with three songs from different times, so it isn't a coin flip.

- A song joins the list when you place it wrong in Track Record or the Daily 10, or miss it in Closest year (in the years off version, by more than 5 years). It leaves when you get it right, in practice or any other solo game.
- In games by month, the right year with the wrong month doesn't join the list.
- Practice rounds don't change your stats or best scores.

### Scores by round, and fixing a round (Dec 21, 2026, cache `songdeck-v43`)

- Group games stop after each round to show what everyone gained, a graph of the running totals and a table of every round. It's also under **Scores by round** on the turn screen, and on the game over screen.
- **Fix** opens a round. Turn off or on what a player got (placed right, title, artist), or change the numbers. Totals, chips, the timeline and the winner all follow. A finished game carries on if the fix means nobody has won.
- In Closest year and Human Shazam everyone plays every song, so each song has its own line.
- `game.rounds` holds one line per song, skipped turn or change by hand, with each player's points, chips and years off. The totals are always the sum of it. A game saved before this starts with one line called Before.
- Things that made scores look wrong, also changed: Title and Artist now sit above the Next button, with what the song will score. Skipping a turn asks first. New group games start with your last bonus choice (Chips or Half points) instead of always Chips.
- Moving a song on or off a timeline in an earlier round clears "Undo last turn", since the old copy no longer matches.

### Timers, and Time attack (Dec 21, 2026, cache `songdeck-v44`)

Three checked options in group setup, for games where songs are placed on the phone (Track Record on the phone, Higher or Lower). They can be mixed, and new games start from your last choice.

- **Speed bonus:** a right spot locked in within 10 seconds is worth ½ point more.
- **Shot clock:** once the music stops, 20 seconds to lock in. A spot already tapped is locked in; no spot is a miss.
- **Chess clock:** 2, 3 or 5 minutes each for the whole game. After that, 5 seconds a song.

**Time attack** is a solo round for the same two games: 1, 2 or 3 minutes, right adds 5 seconds, wrong takes 10. Tapping a gap counts right away and the next song starts by itself. Best scores are kept by length (`|attack:120`).

- Clocks start when music is first heard. Loading and ads don't count, and opening the menu pauses them. First cards, shared rounds and a turn you've undone aren't timed.
- In a group game, pausing the song doesn't stop your clock. In Time attack it does, so the gaps are hidden while it's paused.
- The numbers are at the top of the timers section in `index.html`: `FAST_SECS`, `SHOT_SECS`, `OVER_SECS`, `BANKS`, `ATTACK_TIMES`, `ATTACK_UP`, `ATTACK_DOWN`.
- **Ads in Time attack** (cache `songdeck-v45`): if YouTube hasn't started the song after 2 seconds (`HELD_MS`), the video is uncovered so Skip can be tapped, and covered again when the song loads. The gaps stay locked until the song is heard.

### Chips are only for the real cards (Dec 21, 2026, cache `songdeck-v46`)

Group games played on the phone (Track Record, Higher or Lower, Closest year, Human Shazam) no longer use chips or steals. Naming the title or artist scores half a point. This replaces the older notes above about chips in those games. Classic, with the printed cards, still has the choice of Chips or Half points.

A phone game already in progress changes over if nobody has a chip yet; otherwise it finishes with chips. The player boxes now share the width and wrap onto new rows.

### A fairer Daily 10 (Dec 24, 2026, cache `songdeck-v48`)

- **Everyone gets the same timeline.** A missed song now joins the timeline in its right spot, marked ✗. Before, misses were left out, so a wrong answer left fewer gaps and made the next song easier. Only the Daily 10 works this way.
- **Near misses.** 🟨 is a wrong spot within 3 years (`NEAR_YEARS`). It still doesn't count as right. The score stays out of 10, and the total years off is shown and shared as a tiebreaker. Years off is measured from the edge of the gap you chose.
- **Peeking is marked.** The peek button says so, and a right answer after peeking counts but shows as 👁️. Before the song starts the video can be shown for free, to skip an ad, and it's covered again when the song plays. The YouTube link is hidden until you finish.
- The songs, their order and past scores are unchanged. A Daily 10 already under way finishes with the old timeline (`daily.keep` is only on new ones). In `tr_daily`, `marks` can now hold 2 (near miss) and 3 (peeked), and `off` is the years off.
- The page before this is commit `7ab2a12`'s `index.html` if it ever needs to go back.

### Shorter solo setup, and plainer names (Dec 24, 2026, cache `songdeck-v49`)

- **Play solo** takes you through game and round selection to **Ready?**. Open **Rules** there to change the remaining settings.
- **New names.** "Classic" meant three different things: the songs with a card are now **Card songs**, a timeline kept on the table is **Real cards**, and the middle game length is **Standard**. "Buckhouse" is now **More songs**. Older notes on this page use the old names.
- Only the words on screen changed. The code and saved games still use `classic`, `buckhouse`, `card` and `more`, so games in progress and best scores carry on.
- The page before this is commit `309c32e`'s `index.html` if it ever needs to go back.

### A clearer home page, and a practice turn (Dec 24, 2026, cache `songdeck-v50`)

- The home page says what the game is, under the logo: "Hear a song. Guess where it fits in time."
- **Practice turn:** one famous song placed between two others, with a three-step prompt. It ends at the answer, with buttons to the Daily 10, solo and group games.
- People who haven't played on this phone see it at the top of the home page until they finish it (`tr_tried`). It's always under **How to play Track Record**, which is now three short steps.
- It's never saved or counted: not in stats, misses, songs discovered or best scores. A game in progress is put back when you leave.
- The songs are `TRY_ROW` and `TRY_SONGS` in `index.html`. The second and third in `TRY_SONGS` are spares for a video that won't play.
- The page before this is commit `33565fa`'s `index.html` if it ever needs to go back.

### Challenge a friend (Dec 24, 2026, cache `songdeck-v51`)

- After a solo round with a set number of songs, **Challenge a friend with these songs** shares your score and a link. The friend plays the same songs in the same order by the same rules, then sees who won and can send their score back.
- It works for all four solo games. Race, Time attack, years off limit, practice and the Daily 10 don't have it.
- Everything is in the link (`?c=`): the rules, your score and the card numbers. No song names and no server. `readChallenge()` checks every part, and a link that's cut off or changed shows a message instead. **The card links (`?s=`) are separate and unchanged.** Links already sent need those card and `x` numbers to keep meaning the same song.
- An opened link waits on the home page (`tr_invite`) until it's started or turned down. Starting one asks before replacing a saved game.
- In a challenge you can't pick a different song unless its video won't play. Challenges count in stats and misses but not best scores. Nothing stops someone opening the same link twice, so it runs on trust.
- The page before this is commit `5142a68`'s `index.html` if it ever needs to go back.

### The winner screen fits a TV (Dec 28, 2026, cache `songdeck-v74`)

- On a computer or TV the last screen no longer scrolls. Winner, scores and highlights are at the left, the chart and rounds (or the songs, in solo and Daily 10) at the right, and Rematch is always in view. Long lists scroll in their own box. Phones are unchanged.
- `layoutOver()` moves what `renderWinner()` and `renderSoloScore()` drew into two columns, in an order that leaves Share's words the same. `fitTv()` now runs there too: the zoom from the last turn used to carry over and make everything bigger.
- With more than three players tied, notes and highlights say "8 players" instead of every name. On TVs that note used to cover Menu.

### Free play footer label and score chart padding (Dec 28, 2026, cache `songdeck-v114`)

- The **Free play** footer now displays `Free play · 963 deck cards` instead of inheriting the last selected game mode's name.
- Gave the between-rounds and winner score chart extra right margin (`R`) and a 4px floor lift so player avatars stay cleanly inside the card border and clear of the last X-axis label.

### Wrong guesses keep the answer on screen (Dec 28, 2026, cache `songdeck-v115`)

- After a wrong guess on a phone, the page no longer scrolls down to the song's right spot. The result, year and title stay in view; the right spot is still marked in the timeline below.

### Settings panel, Quick Play and fuller backups (Dec 28, 2026, cache `songdeck-v116`)

- The gear on home opens **Settings** as a panel (`openPrefs()`) instead of scrolling to the bottom of the page. The count of songs discovered is now on **Record collection** in Your stats.
- **Quick Play** sits beside **Next** in the bar at the bottom of Player select (`.gobar`). Band outfits moved below the characters, and the tools and cards are shorter so more of the band shows on a phone.
- Backups now include `tr_favorites` (player names and the character each last used) and `tr_costume`. Restoring keeps what's already on the device and adds what's missing. It's still `TR1`: older backups work, and an older page ignores the new parts.

### Accessories for each character (Dec 28, 2026, cache `songdeck-v117`)

- Every character on Player select has a bow tie button in its corner that opens its own accessories page (`openWear()`): a preview, each accessory, and what unlocks the locked ones. **Give the whole band this look** copies it to everyone. This replaces the three outfit buttons under the characters.
- Choices are kept in `tr_costumes` by character number. An outfit picked before this (`tr_costume`) stays on the whole band until something is changed. Backups hold `tr_costumes`, and v116 backups still work.
- **Random starter** is now **Who goes first?**, which is what it does: it picks a random player to take the first turn.

### Hats, glasses and gold chains (Dec 28, 2026, cache `songdeck-v118`)

- New accessories: party hat, beanie, top hat, sunglasses, heart glasses and gold chain. A character can wear one on the head, one on the face and one around the neck at once.
- Each is unlocked by a trophy (`WEAR` in `index.html`), and the trophy cabinet says which.
- Not everything suits everyone. Jazzy, Bass and Buck keep their own hats, Riff already has sunglasses, and so on. `heads`, `chains` and `skip` in `js/band.js` hold where things sit and who doesn't get them. The winner's crown takes the place of a hat.
- To add an accessory: draw it and give it a slot in `js/band.js`, add it to `WEAR`, and add its name to `WEARS` in `js/backup.js`.

### Mobile sheet scroll-lock and roomier accessories grid (Dec 28, 2026, cache `songdeck-v120`)

- Locked document scrolling while a `.sheet` modal is open so mobile dialogs no longer show nested vertical scrollbars.
- Switched the `.wears` accessories grid to two columns on narrow phones (`max-width: 480px`) with slightly roomier card padding.

### Keep character preview always visible in Accessories (Dec 28, 2026, cache `songdeck-v121`)

- Changed `.sheet .inner` from `max-height: 92dvh` to `max-height: 92%` so modals no longer overflow past the top of zoomed desktop screens (`1920×1080`+), and centered sheets cleanly on wide screens.
- Pinned the live character preview (`.wearbig`) at the top of the Accessories modal above a dedicated scrollable `.wearscroll` list (preserving scroll position on toggle), and switched selected-item outlines to `var(--accent)` so active accessories stand out clearly in Dark and Party modes.

### Disco Ball Party toggle and bowling-alley winner celebrations (Dec 28, 2026, cache `songdeck-v126`)

- Turned the top-right `#themebtn` into a 3-way **Light / Dark / Party** pill with a custom Disco Ball icon so Party mode can be turned on or off in one tap from any screen.
- Added 5 randomized bowling-alley-style full-screen winner celebration animations (`showCelebration()`): **Platinum Hit!** (vinyl roll-in), **Disco Fever!** (disco ball drop & sweeping beams), **Drop the Mic!** (slam + shockwave), **Encore!** (concert spotlights), and **Chart Topper!** (flashing `#1` swoop), starring the crowned winning bandmate(s) with their accessories, tap/key-to-skip, reduced-motion respect, a **Replay celebration** button to cycle scenes, and confetti on Game Night champion reveals.

### Clearer disco icon, visible legs and Bass on results (Dec 28, 2026, cache `songdeck-v127`)

- The disco theme button is a plain mirror ball on a string.
- Accessory tiles have the character's own colour behind them, so dark arms and legs show in the dark and disco themes.
- **Replay celebration** is hidden for people who ask for less motion, since the celebration doesn't play for them.
- Solo and Daily 10 results show your character, in their outfit, instead of an emoji: crowned at 80% or a new best, cheering at 50%.

### Polish for Tonight’s standings, Game Night Recap, TV highlights and copy (Dec 28, 2026, cache `songdeck-v129`)

- Widened horizontal column spacing in `.night section` so two-player **Tonight’s standings** rows don't crowd each other.
- Pinned the action footer (`Share Game Night recap`, `Keep playing this night`, `Close`) in **Game Night recap** below a scrollable `.night-scroll` body so Share and Close stay reachable even when long game logs or playlists are expanded.
- Balanced odd last highlight cards across both columns on the TV view Winner screen (`html.tvover .recap .highlight:last-child:nth-child(odd)`).
- Clarified Dressing Room's subtitle (`X of 8 accessories unlocked · Pick a bandmate`), made the Settings **Chart banter** helper text update dynamically per selected mode, and added slightly more right padding on narrow-phone `LET’S PLAY!` buttons to stay clear of Vinny.

### No empty score chart, and player select sideways (Dec 28, 2026, cache `songdeck-v130`)

- When a round ends and nobody has a point or chip yet (usually Round 1, when everyone only draws a first card), the game goes straight to the next round (`scoreless()`). **Scores by round** still opens the chart. Years off and Survival always show it.
- Player select is slimmer on a phone held sideways, so characters show without scrolling.

### Song packs, weak spots and a playlist link (Dec 29, 2026, cache `songdeck-v131`)

- **Song packs** (home): ten themes in `PACKS`, played solo (10 songs, with a best score for each) or with a group. The pack is `mix.pack`, so `mixOk()` applies it wherever song types apply. Packs use the Expanded Library. Best scores are saved as `timeline|pack:90s`, so don't rename a pack's `k`.
- **One-hit wonders** is a hand-picked list (`ONE_HIT`): artists with one big US hit. It's a judgment call, so edit it freely.
- **Weak spots** (home, stats and after practice): up to 10 songs from the one or two decades or genres you get right least, once each has at least 5 songs (`WEAK_MIN`). It leaves out your misses, which have their own practice. These are new songs, so unlike Practice my misses they count in your stats.
- Stats now count genres too (`tr_stats.gen`), from this version on. Backups carry genres and pack scores; older backups still restore.
- **Play all on YouTube** and **Share playlist link** are in Tonight's playlist and the Game Night recap. They use YouTube's `watch_videos?video_ids=` address, 50 songs a link. YouTube doesn't document it, so it could stop working.
- Songs in the Game Night recap's playlist can be tapped to hear them. Before, taps did nothing.
- On a TV, the last screen is fitted a second time once it settles. Solo results used to hide songs there was room for.

### No video in Name That Track (Dec 29, 2026, cache `songdeck-v132`)

- After the answer the video is gone, so nothing covers the card. **Play the whole song** still plays it, and **Open in YouTube** opens it there.
- **Peek at video** is gone from this game, since the video gives the answer away. If an ad holds the song back, the video still uncovers so Skip can be tapped.

### Post-game timeline view, solo scorecards, more song packs and polish (Dec 29, 2026, cache `songdeck-v133`)

- **Your timeline view** on Track Record solo finish screens: toggle between `Play order` and `Your timeline` to see the starter card, nailed placements and misses sorted chronologically with where misses were placed.
- **1080×1080 solo & Song Pack scorecard PNG** (`soloImage()`, `shareSolo()`): tapping **Share results** after a solo or Song Pack run now draws a shareable image card with your bandmate, score, pack colour, mini timeline bar and song summary alongside **Share text**.
- **Five more Song packs** (`70s only`, `2010s hits`, `2020s so far`, `Indie & alt`, `Dance floor` — 15 packs total, keeping all existing keys unchanged) plus a progress header (`X of 15 packs played · Y perfected ★`) once you finish a pack.
- **Song pack challenge links:** `?c=` challenge links now preserve an optional trailing pack key so friends see the pack name (e.g. `Challenge · 90s only`) while staying backwards-compatible with existing links.
- **Home & celebration polish:** paired **Song packs** and **Dressing Room** side-by-side on desktop Home to keep the landing page tighter above the fold, and cleared any lingering `.confetti` overlay when navigating away from the Winner screen (`clearConfetti()`).

### One Practice button (Dec 29, 2026, cache `songdeck-v134`)

- Practice my misses and Weak spots share one **Practice** card on home, and one button on stats and results. It opens a sheet with **My misses** and **Weak spots** (`openPractice()`). One that can't be played yet says why.
- A decade or genre now needs 10 songs (`WEAK_MIN`, was 5) before it can be a weak spot.

### Quick Play keeps your group, shorter home (Dec 29, 2026, cache `songdeck-v136`)

- **Quick Play** on home (`quickPlay()`, added in v135) uses the players from your last group game, or two new ones if there wasn't one. It asks about replacing a saved game before it leaves home, so Cancel stays there.
- Home: Practice sits with Song packs, Dressing Room and Your stats share a row, and How to play is a link at the bottom once you've played.
- Results say "9-year span" and "You put it in 1975".

### Moving art on the game tiles (Dec 29, 2026, cache `songdeck-v137`)

- Survival's record spins, Higher or Lower's bars bounce, Closest year's calendar flips and Name That Track's microphone wiggles while you point at the tile, on home and in setup. Opening **More ways to play** runs each one once, which is what phones get. Reduced motion keeps them still.
- Dressing Room and Your stats line up with the cards above on computers.

### New tile animations, smooth record (Dec 29, 2026, cache `songdeck-v138`)

- Survival is now a heart that beats and pops, Closest year's calendar flips to a new page, and Name That Track's microphone has talking lines.
- The big record on home turned 330° and jumped back 30° every 14 seconds. It now makes a whole turn (`sleeve-spin`), and its shadow is even all round so it doesn't swing.

### More trophies, and a new year on every flip (Dec 29, 2026, cache `songdeck-v139`)

- 16 new trophies, 27 in all, in two groups: songs to discover (Beatlemania, Mr. Worldwide, Swiftie, Superfan...) and scores to beat. They're worked out from songs heard, stats and best scores, so anything already done counts and backups cover them.
- Mr. Worldwide and British Invasion use `FROM`, a list of where artists outside the US are from. An artist who isn't on it doesn't count.
- Closest year's calendar shows a different year each time it flips.

### Polish for mobile hero, desktop Trophy cabinet, Dressing Room preview and artist parsing (Dec 29, 2026, cache `songdeck-v141`)

- Kept the Home hero subtitle (`2 returning players · First to 5 · 30s`) clear of the spinning vinyl edge on narrow phones (`390px`).
- Expanded **Trophy cabinet** now spans full width (`column-span: all`) on desktop **Your stats** with a balanced 2-column trophy grid.
- Vertically centered the desktop **Dressing Room** bandmate preview (`56px`) so characters' shoes aren't clipped at the bottom edge of the card.
- Trimmed trailing `)` from parenthesized featured artists in `namesOn()` so international/artist trophies match properly, and added a color fallback in `quickPlay()` and `useLast()`.

### Line endings (Dec 29, 2026, cache `songdeck-v142`)

- v141's upload switched `index.html`, `sw.js` and this file to Windows line endings. They're back to normal, and `.gitattributes` keeps every text file that way on any computer. Nothing on the site changed.

### Roomier accessories list and even Daily 10 bars (Dec 28, 2026, cache `songdeck-v123`)

- On short screens the accessories page has a smaller preview, slimmer buttons and three across, so more of the list shows.
- The Daily 10 week chart on Your stats has seven equal columns.

### Game Night Recap and party superlatives (Dec 28, 2026, cache `songdeck-v111`)

- **Finish Game Night** now opens a full **Game Night Recap** (`celebrateNight()`, `nightSummary()`) with crowned champion(s), full standings, night-wide highlights (songs heard, time played, top decade, oldest & newest song), a collapsible game-by-game log, a combined full-night playable playlist, and a **Share Game Night recap** button that renders a 1080×1080 shareable PNG card (`nightImage()`, `shareNightRecap()`).
- Added a **View Game Night recap** button alongside **Keep tonight’s standings** after finishing a night so the recap can be reopened or shared anytime.
- Upgraded single-game winner highlights (`endStats()`) with party superlative titles (**Sharp Shooter**, **Hot Streak**, **Walking Jukebox**, **Comeback Kid**, **Wire-to-Wire**, **Time Traveler**, **Quick Draw**, **Bullseye**).

### Mobile round buttons, Menu standings cleanup, and solo trophy unlocks (Dec 28, 2026, cache `songdeck-v109`)

- On narrow phones (`max-width: 520px`), the **Undo** link on the between-rounds screen wraps cleanly centered below **Start round →** and **All rounds · Fix** so both main buttons stay single-line.
- In the in-game **Menu**, **Tonight’s standings** now shows the game number right on the disclosure summary (`Tonight’s standings · Game 1`) without repeating the heading inside the card.
- Added **Timekeeper** (10 Closest year guesses, derived from `stats.closest[1]`) as the 8th trophy in the Trophy cabinet, and added a **🏆 New trophy** unlock callout pill on the solo / Daily 10 finish screen whenever a new trophy is earned.

### Lock in says what you picked (Dec 28, 2026, cache `songdeck-v107`)

- **Lock in & reveal** names the spot under it ("Between Jun 1992 and Jun 1999"), on phones and TVs, and for streams and Billboard too.

### Bigger songs on the timeline, calmer taunts, and 0.5 everywhere (Dec 28, 2026, cache `songdeck-v106`)

- A taunt goes in the nearest empty part of the chart and never covers a line or a dot (`tauntSpot()`). If that's far from the character, their picture is in the bubble. If there's no room, there's no taunt.
- Match point and a new leader always get a line. Everything else waits for every third round (`TAUNT_EVERY`).
- Taunts are bigger on a TV. Tied players take turns and have their own lines.
- On the timeline (phones and Phone view), songs and years are bigger and the "Between" spots are a slim labelled line. They're still 40px high to tap. **Tap a spot on your timeline** is solid, so the row doesn't show through it.
- Setup, the rules and the tips say 0.5 like the scores do, not ½.

### Scoreboard polish, clean decimals, and round chart taunts (Dec 28, 2026, cache `songdeck-v105`)

- Half-point scores now display as crisp decimals (`2.5 pt`, `6.5 pt`, `+0.5 pt`) instead of `½`, and `.sc` uses DM Sans with `tabular-nums` rather than monospace.
- Separated skips, streaks and chess clocks into a smaller muted `.meta` line under the score so skips don't wrap onto two lines in TV view, and gave active phone scoreboard cards a soft team-colored tint and left stripe.
- Eliminated the subpixel black halo around the tinted `#ytcover` player card by matching `#ytbox`'s background to the cover tint while covered and extending `#ytcover.tinted` by `1px`.
- Between-rounds score charts now show intermediate round ticks (`R1`, `R2`, …), leader/trailing character expressions, occasional playful speech-bubble taunts (big lead, match point, comeback, hot round, ties, and trailing clapbacks), and a smooth draw-in animation for the newest round segment.

### TV button fit and lineup recall cue (Dec 28, 2026, cache `songdeck-v104`)

- On the TV view between-rounds screen, **Start round →** and **All rounds · Fix** no longer shrink below their labels (`flex-shrink: 0`), while **Undo** absorbs any extra squeeze cleanly.
- On **Player select**, **Bring back last group** now notes when restoring the group keeps tonight's standings, and stays hidden when there's no active night and the slots already match that exact lineup.

### The night's standings last between games (Dec 28, 2026, cache `songdeck-v103`)

- **Tonight's standings** carry on when at least two of the same players start another game, not just on Rematch. They're saved in `tr_night` and end 12 hours after the last game (`NIGHT_HOURS`). Players are matched by id, so **Bring back last group** keeps the night but typing the names in again doesn't.
- **Start a new night**, under the standings from the second game on, makes the next game Game 1. It can be taken back until then.
- In the shared podium picture, the record on third place no longer covers the points.
- On the score chart, a crowd of low scores no longer pushes the winner off the top.

### Named games, folded rounds and fair ties (Dec 28, 2026, cache `songdeck-v101`)

- **More ways to play** on home names the games inside it while it's closed.
- On the phone winner screen the round-by-round table is behind **Scores by round**. It stays open after you press Fix. TVs already had a button for it.
- Players who tie for a place stand on the podium together, up to five in all. With more than that, everyone in that tie is listed under the podium instead, so nobody is singled out.

### Learn to play stays longer, Share moves up (Dec 28, 2026, cache `songdeck-v100`)

- The big **Learn to play** button stays on home for the first three visits (`LEARN_VISITS`, counted in `tr_home_seen`), or until they finish the lesson or play a song. It used to shrink after one visit.
- On phones, **Share** sits beside **Rematch** at the top of the winner screen instead of under every round. TVs keep it in the bottom row, and solo games are unchanged.
- The shared message no longer includes the Rematch button's words or Vinny's music notes, which had crept in since v98.

### Vinny's words keep up in the lesson (Dec 28, 2026, cache `songdeck-v99`)

- On computers and TVs, Vinny's bubble now changes as he points at each spot. It used to stay on his first question (`js/djz.js`).
- A wrong guess in the Track Record lesson says which way to go ("Try newer!"). Finding the spot after a miss says "You found it" instead of "+1 point".
- The lesson says again that a real game gives you one guess, and that a miss doesn't stay on your timeline.

### Vinny stays in view and UI polish (Dec 28, 2026, cache `songdeck-v95`)

- Vinny and his speech bubble stay clamped inside the right edge on desktop setup screens, and his entrance slides in at target height instead of sweeping across the top-right controls (`js/djz.js`).
- The Home/hub footer now shows both the card deck and total library (`963 cards · 1,454 songs total`), and the `About Track Record` footer details center cleanly underneath.
- In TV view between rounds, **Undo** stays on the same action row as **Start round** and **All rounds · Fix**; Dark and Party theme-toggle icons have higher inactive contrast; and the covered YouTube iframe hides its song title from screen readers before reveal.

### Podium numbers (Dec 28, 2026, cache `songdeck-v93`)

- Each place on the podium is a number on a little record, with the points under it on every step.

### Fair overtime, sad faces and a podium (Dec 28, 2026, cache `songdeck-v92`)

- Overtime is decided only at the end of a round, so every team gets its turn (`winnerIfAny()`, `otNote()`).
- The winner screen is a podium: the winner crowned in the middle, 2nd and 3rd sad beside them (`podium()`).
- Sad characters have heavy lids, tears and a frown (`expression()` in `js/band.js`).

### Vinny joins the band (Dec 28, 2026, cache `songdeck-v91`)

- Vinny is drawn like the band now: a record with legs, sunglasses, headphones and a gold star chain. His name is no longer on him. The drawing is in `js/djz.js`.

### Round scores fit the screen (Dec 28, 2026, cache `songdeck-v90`)

- The scores between rounds no longer scroll, in TV view or Phone view: the chart takes the height that's left (`fillRounds()`), and **All rounds · Fix** opens the full table.

### Vinny at the button, all twelve in view, and character names (Dec 28, 2026, cache `songdeck-v89`)

- In setup Vinny stands beside **Next** and **Let's Play** and points at them (`hintGuide()`), instead of sitting among the settings. With no room at the side he stands on the button's right end and the page shows his hint (`.hint`).
- On a computer all twelve characters fit above Next, with up to eight players.
- **Learn to play** is big and first on home again for people who haven't played or finished the tutorial.
- A player who types no name goes by their character's: "Riff wins!" (`playerName()`). Back in setup that name is blank again (`typedName()`), so it follows a change of character.

### Vinny, custom numbers and a party for the winner (Dec 28, 2026, cache `songdeck-v79`)

- DJ Z is now called **Vinny**. The name is `NAME` in `js/djz.js`, once, for his shirt and every line that says it. The code still says `djz`.
- **Song length** and **Points to win** (1 to 50) have Custom. A player with no length of their own follows the game's length, and that one is lit, so there's no "Default" (`p.clip` is still null then).
- **Shot clock**: 20s, 30s, 1 min, 2 min or Custom, from when the song starts (new, and the default) or once it stops. Out of time with no spot tapped is a lost turn; a tapped spot is locked in. `timers.shot` is seconds and `timers.from` is `start` or `stop`. `shot: true` in older games means 20 seconds once the music stops.
- **Winner**: once for each win, the trophy lands, Vinny jumps in a crown and confetti falls in the winner's colour (`party()`). A fanfare plays if "Chime & vibrate" is on. People who ask for less motion get no movement.
- On a TV the last screen's buttons stay on one row, with Undo too.

### DJ Z's new look (Dec 28, 2026, cache `songdeck-v78`)

- DJ Z is now a record with a face, like the one in the logo, in purple headphones. His drawing is `ART` in `js/djz.js`. Where he stands, what he says and how he points are unchanged.
- Pale edges keep him clear of the dark theme and of the purple Learn to play button. Only the shine on his record turns, slowly, and it stops for people who ask for less motion.

### Setup on one page, and an ending that fits (Dec 28, 2026, cache `songdeck-v77`)

- After **Pick a game**, setup is one page: ready-made games at the top (or the rounds, in solo), a character select with colours and icons always open, and every setting in four tabs: **Rules**, **Songs**, **Win** (group only) and **Bonuses** (skips, naming bonus, timers, optional rules). It replaces the players, length, Ready and Rules screens from v73. No setting was removed.
- `setupTabs()` holds the settings and the few words under each tab. `presetCards()`, `roundCards()` and `playerCards()` draw the rest. Steps are now just `game` and `main`. Coming from a running game, Back returns to it.
- DJ Z points at the thing to press: the games, then Start.
- On a computer or TV the last screen has no scrolling at all: `fitOver()` sizes each side to its room. The rounds table (with Fix), playlist and Share are buttons.
- `endStats()` makes the highlights: accuracy, streak, lead for good, lead changes, widest timeline, titles and artists named, toughest decade, oldest and newest song, time played, and for Closest year and Human Shazam the sharpest and fastest ear. A TV shows the first eight, a phone all of them.
- The menus' `.pick` class is now `.picks`. It clashed with `.gap.pick` and pushed "Between 1977 and 1996" to the top of its box.

### Dialogs, footer, accessibility and mobile polish (cache `songdeck-v76`)

- Footer stays in sync with the current screen and setup mode, clarifies bonus songs, and shows the active build version (`v76`).
- End-of-round score screens now show the completed round number in the header (instead of advancing early).
- All in-game and backup sheets support `Escape` to close and restore focus to the triggering control.
- TV / Phone view toggle uses an unambiguous action label without an inverted `aria-pressed` state.
- Custom numeric inputs (song length, years-off limit, solo round counts) and game overwrite/restart/undo/end confirmations now use built-in sheet dialogs instead of native browser popups.
- Added a quick **How to play** rules summary inside the in-game Menu.
- Polished mobile Setup Step 1 color swatches (balanced 4×2 grid on phones) and sticky button spacing, balanced 2-card Solo round grids, prevented `0 pt` sidebar line splits, unified "player or team" skip wording, and improved `onAutoplayBlocked` handling for mobile Safari.

### Setup fixes (cache `songdeck-v75`)

- **Same as last time** restores names from the saved game. Invalid presets are skipped.
- Survival defaults to two skips per team even when you go straight to Start.
- Changing the solo game from **Ready?** keeps compatible rounds. For an incompatible round, pick a new one before returning to **Ready?**.
- **Rules** opens with focus on its heading. Use Tab to reach choices and Enter or Space to select them.

### Setup as menus, one choice a screen (Dec 28, 2026, cache `songdeck-v73`)

- Setup used to be one long page. Now it's a few screens with one question each. Solo: **Pick a game**, **Pick your round**, **Ready?** Group: **Pick a game**, **Who's playing?**, **Pick a length** (extra lives in Survival), **Ready?** A tap picks and moves on.
- Starting from a game's tile on home, the game is already picked, so that screen is left out (`draft.entry`). A scanned card's **Start with this card** opens on the players screen.
- **Ready?** lists every choice with **Change** beside it. **Rules** there opens everything else in one place: years, song types, song length, skips, timers, bonus and the optional rules. No setting was removed. "Change players or settings" in a game's menu opens on Ready.
- **Same as last time** goes straight to Ready with the last game's settings, players included. It's kept on the phone in `tr_last_solo` and `tr_last_group`, and isn't offered when a scanned card goes first.
- Arrow keys and Enter work on every screen but the rules, for a TV remote or a computer, and Escape goes back.
- DJ Z stands by the heading and says one line a screen. On phones he goes when you scroll past the heading.
- `setupSteps()` is the order, `goStep()` / `stepNext()` / `stepBack()` move, `choose()` handles the big buttons. Game rules and saved games are unchanged.

### Pages update themselves (Dec 28, 2026, cache `songdeck-v63`)

- For every change to the page, raise the version in three places: `CACHE` in `sw.js` and `<meta name="build">` in `game.html` and `index.html`. `build/check_deck.py` fails if they differ.
- A tab left open looks for a new version when you come back to it or go home, and switches on the home screen only, so a turn is never cut off. Loading the page always asks for the newest one.

### Save and restore stats (Dec 28, 2026, cache `songdeck-v58`)

- **Your stats** has **Save a backup** (a file, or a code to copy) and **Restore a backup**. The file and the code are the same text. Nothing is sent to a server.
- It holds solo stats, best scores, Daily 10 history, misses, songs heard and the shuffled deck. It doesn't hold a game in progress, group games or settings. Since v116 it also holds player names with their characters and the band outfit.
- Restoring replaces the song totals and misses, since adding them could count a game twice. Best scores, Daily 10 days and songs heard are combined. **Undo the last restore** puts back what was there before (`tr_before`).
- `js/backup.js` writes and checks the text, which starts with `TR1.`. If the format changes, use `TR2` and keep reading `TR1`, because people will have old files. A new kind of stat or best-score name must be added to `clean()` there, or restoring drops it.

### Phone, computer and TV (Dec 28, 2026, cache `songdeck-v57`)

- From 960 pixels wide, home, setup, stats, Free play and scanned cards use two columns, and solo games get the big-screen layout without the scoreboard. From 1500 pixels everything is enlarged in steps, to read from further away.
- **Full screen** shows on every page at that size. TV view / Phone view shows in games.
- On phones, Start stays at the bottom of the screen while you scroll through setup.

### Welcome for a scanned card (Dec 28, 2026, cache `songdeck-v57`)

- Someone new who scans a card gets a short welcome above their song: what to do, **Learn to play** and **Start with this card**. **The card still opens its own song, covered and ready to play, exactly as before.** `openCard()` handles `?s=`.
- After the flip it asks if they got the year and offers a game. The title never shows before the flip.
- **Start with this card** opens setup on Real cards, and that card is the first one played (`draft.first`). Once it's been flipped, the button is just Start a game.
- The tutorial goes back to their card, whether they finish or skip.
- It stops showing once they close it (`tr_hello_off`), finish the tutorial or start a game. Anyone who has already heard a song on this device never sees it.
- `tr_newscan` marks someone who has only scanned, so home still offers "New here? Learn to play". Before, one scan hid it.
- The page before this is commit `66ad267`'s `index.html` if it ever needs to go back.

### Big screen (Dec 28, 2026, cache `songdeck-v56`)

- Group games fill the window when it's 960 pixels wide or more (a TV, laptop or landscape tablet): scoreboard at the left, song and answer on top, and the timeline running left to right. Solo games and the other pages have wide layouts too (see Phone, computer and TV).
- On that wide timeline each song is just its year (or streams, or chart peak) since `songdeck-v67`. Click one to see its title and artist. The song just flipped works the same way, since its name is in big letters above. Phones still list every song.
- The answer and the timeline fit on one screen since `songdeck-v68`. `fitTv()` shrinks the year cards in two steps, only when the page is taller than the window. Since `songdeck-v70` it also fills empty space: the cards grow up to 2.2 times while the timeline is short, and with no timeline up the song and buttons grow up to 1.5 times.
- The top bar gets **Full screen** and **Phone view / TV view**. The choice is kept on the device in `tr_tv`.
- Keys: Space plays or pauses, the left and right arrows pick a spot, Enter locks it in.
- It's the same game underneath. The normal screen is drawn first, then `layoutTv()` moves its pieces, so a new button in a game shows up here too. All the styles start with `html.tv`, sized in rem from the window.
- While a song is hidden, the Open in YouTube button is left out here unless the video won't play, since the room would see the title.
- Tutorial step 4 now says ½ point for the title or artist. Chips are only for games with real cards.
- The page before this is commit `11fd4ed`'s `index.html` if it ever needs to go back.

### A livelier home page and a tutorial (Dec 28, 2026, cache `songdeck-v55`)

- **Home** is shorter: Track Record first, then Daily 10 and Play solo side by side, and a colour tile for each other game (`short` in `MODES` is the tile's line). The full descriptions are still in setup.
- Setup's title now shows any limit on years or song types, such as "New game · 1980s".
- **Tutorial** ("Learn to play", then "How to play" once finished): two easy turns with real songs, how to win, and ways to play (this version since `songdeck-v60`). In the Mood and Hey Jude are on the timeline. Blinding Lights goes at the newest end, then Thriller goes between Hey Jude and Blinding Lights. Zach chose these so it's obvious, and doesn't want written clues. Each gap says what to press, such as "Older than 1939? Tap here" ("Click" with a mouse).
- **Other games in the tutorial** (since `songdeck-v66`): the row at the top (all five show at once, as icon tiles on a phone) switches between Track Record, Survival, Higher or Lower, Closest year and Human Shazam. Each of the last four is one turn with a real song, the answer, and how to win. Songs are in `LEARN`, words in `LEARN_SAY`. If a game's rules change, change its words there too. Locking in stops the music.
- **Head start** (since `songdeck-v72`): each tutorial song starts loading, muted, as soon as its step opens, then waits paused at its start until Play (`headStart()`). An ad still shows, uncovered, so Skip can be pressed. Games don't do this. `tr_muted` makes sure a tab closed mid-load doesn't leave YouTube muted.
- **DJ Z** (`js/djz.js`) is the tutorial's guide: a DJ in headphones on a flying record (a record with a face since `songdeck-v78`). Since `songdeck-v64` he has one spot and one line for each moment (press Play, loading or an ad, listen and pick, lock in, next), and moves only when the next thing to press is somewhere else. Zach didn't want him looping around the choices. On a computer or TV he talks in a speech bubble; on a phone there's no room for one, so the card shows his line. `renderLearn` sets `say` and `spot`. He never blocks a tap.
- **Learn to play** on home is a big purple button with DJ Z on it since `songdeck-v71`, for people who haven't played or finished the tutorial. After that it's the plain **How to play** card lower down.
- With reduced motion on, nothing spins.
- This page first had a "Spin for a game" wheel. Zach didn't like it, so it's gone.
- The page before this is commit `a605df7`'s `index.html` if it ever needs to go back.

### Survival, 2nd chance and skips (Dec 28, 2026, cache `songdeck-v54`)

- **Survival** is a group game: teams take turns placing songs on their own timelines, and a miss puts a team out. The round is always finished first. If every team left misses in the same round, nobody's out. Last team standing wins. It needs two teams or more.
- It runs and saves as `timeline` with `game.survive` set, so Undo, Fix, timers, years and song types work as in Track Record. Points only count right songs. Optional rules and the speed bonus are off.
- **2nd chance** (`game.survive.chance`): a title or artist named is ½. 6 halves earn a ❤️, which takes one miss. Naming counts before the miss, so a heart earned on a song can save that same song.
- Lives aren't stored. `lives()` works them out from `game.rounds` and `game.log`.
- **Skips** (`game.skips`, `p.skips`): every group and solo game can set how many times each team can swap a song. In Closest year and Human Shazam it's the skip of whoever's picking. With real cards, a skip is used once a different card is scanned. No limit is the default outside Survival, where it's 2. A song that won't play can still be swapped for free. Daily 10 and challenges have set songs, and Time attack never stops, so they have no skips.

### Ads you can skip, +30s and the rest of the song (Dec 28, 2026, cache `songdeck-v53`)

- **Ads.** When YouTube holds the song back for 4 seconds (2 in Time attack), the video is uncovered in every mode so Skip can be tapped. It's covered again when the song starts, and it doesn't count as a peek. A very slow connection looks the same as an ad, so the song's thumbnail can show then.
- **+30s** (a button to jump past a slow intro) was here until `songdeck-v67`. Zach didn't like it, so it's gone.
- **Play the rest of the song** shows with the answer in every mode. It carries on from where the music stopped, to the end. **Replay** still plays the clip from the top.

### A shuffled deck that remembers (Dec 27, 2026, cache `songdeck-v52`)

Random songs now work like a real deck: a song doesn't come up again, in any game or Free play, until every other song that game can use has.

- Songs dealt since the last shuffle are kept on the phone in `tr_deck`. The first time, it starts from the last 100 songs heard (`tr_recent`). Scanned cards and card links count too.
- When a game's songs run out, only those songs are shuffled back in. Playing just the 1980s doesn't reset the rest.
- **Preferences** shows how many are left and has **Reshuffle deck**. After a shuffle, the last 20 songs heard wait their turn when there are enough others.
- Balanced decades and Artist variety pick from the songs left in the deck. Balanced treats everything before 1960 as one group. "Fresh songs" is gone, since every option does that now; phones set to it use Shuffled deck.
- Daily 10, challenge links and Practice my misses keep their own song lists. They don't use or change the deck.
