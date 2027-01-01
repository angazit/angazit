# Elki 2026 recap: "2026, a year in colour"

- **Source:** Google Drive folder "Elki - 2026 Recap Reel". Drafts 1 and 2 there are organised by event ("in five / seven acts"); this version is organised by colour.
- **Concept:** six strips of colour, each from a real event, open the film. Each colour widens to a full frame (ivory, rose, chilli, orchid, amber, blue), the strips return, and the centre opens on the portrait, then the logo.
- **v1:** 38.4 s, 100 BPM grid (0.6 s per beat), silent. Music to be added in Instagram: about 100 BPM, first downbeat at 0:00.
- **Rebuild:** `make_recap.py <media_dir> <out.mp4>`. Media is not stored here; names are listed at the top of the script.

## Left out on purpose
- Couple at sunset (needs the family's okay) and the garden couple.
- Reading 3 (needs Eyal Gaziel's okay, carries his watermark, low resolution).
- Garden wedding and Italy (spares; year not confirmed) and Blue Room (2025).
- Client names: the projections in the New York and Jaffa photos are cropped out. The OMS monogram and the dancing couple in the Noah's Ark video are not used.

## Check before posting
- Curtain-call portrait: the file name says "confirm it is Elki".
- Noah's Ark (violin painting, table clip) and the bar mitzvah table come from the 720p Draft 2 preview. The full Noah's Ark video is over the Drive connector's 10 MB limit; replace with the originals for the final.
- Spelling "colour" (UK) or "color" (US).
- Photo and video credits for every event.

## v2: "2026, one year, all of this" (34.2 s, 100 BPM, silent)
Anna asked for a version where the year looks fuller. Script: `make_recap_v2.py`.
- 10-picture fast opening (0.3 s each), zoom out to a wall of 16 pictures with the title, 7 labelled chapters of 2.4 s, a 3.6 s pause on The Jaffa's blue ceiling, a wall of 25, zoom into the portrait, logo.
- Real 2026 events only: 7 events, several crops of each. No event count on screen until Anna or Elki confirms the number.
- Same exclusions and checks as v1. To add an event: one chapter in `CH`, its pictures in `BURST` / `WALL_A` / `WALL_B`.

## v3: eight events, each with its place (36.6 s, 100 BPM, silent)
Built from the event folders Anna made in Drive. Script: `make_recap_v3.py`. The Lilac Wedding is out (not in the folders).
- Fast opening, wall of 16 with the title, 8 chapters of 2.4 s (event name + place), blue ceiling, wall of 25, Elki's portrait, logo.
- The video and storyboard are NOT in this repo: the repo is public so finished videos go to Anna directly.
- Anna confirmed that Eyal Gaziel is fine with the Reading 3 photos; his signature and credit stay on screen. The v4 render adds the Mexican birthday's place (Riverside, Tel Aviv). Anna adds the song in Instagram. Event names and places confirmed by Anna.
- Kept out: family and couple photos, the bar mitzvah boy's name, projected client names, another account's Savoy video.

## v5: slower (51 s, 100 BPM, silent)
Anna asked for a slower pace. Script: `make_recap_v5.py`. Same eight events and places; opening pictures 0.6 s, chapter pictures 1.5 to 1.8 s, soft 0.3 s fades. Printable storyboard: `make_storyboard.py <video> <out.pdf>`. Video and PDF go to Anna directly, not into this public repo.

## v6: Anna's notes (71.7 s, 100 BPM, silent)
Title "Imagination had a rather busy year" (wording corrected by Anna; that render is v7, same script); "The Art of the Unexpected" under Elki on Stage; whole flower arch and whole aisle; Peninsula goes from the room drawing to the real star table, then artwork, dance floor and long table; more Mexican, Chagall and Jaffa pictures; the blue ceiling is replaced by the full Jaffa hall (client's projected name painted out); the second picture wall is gone. Scripts: `prep_v6.py`, then `make_recap_v6.py`. The Chagall wave and table clips come from a small preview: replace them when the full event video is available.

## v8: whole Mexican photos, new Reading 3, Chagall room first (about 81 s, 100 BPM, silent)
Scripts: `prep_v6.py`, `prep_v8.py`, then `make_recap_v8.py`.
- Mexican: opens on the two musicians from the party Reel; photos are shown whole, no longer cut to half height. Check whether the musicians were filmed at the event or are stock footage.
- Reading 3: the four small photos are replaced by moving shots from Eyal Gaziel's film (room, red tables, orchids, berries and candle). The crop leaves out the corner signature, so his name is in the label.
- Chagall: flower wave first, then the table in motion, a moving close-up of the flowers, the violin wall with candles, Elki, the menorah painting.
- Event names now leave after the first one or two pictures. Small clips and photos were sharpened with Real-ESRGAN; originals are still better if they turn up.

Printable storyboard: `make_storyboard_v8.py <media_dir> <video> <out.pdf>` (every picture numbered; the PDF goes to Anna directly).

## v9: Savoy group without black, new Chagall picture (about 81 s)
Anna's notes on the v8 storyboard. Picture 28: the whole group photo now sits above the wide photo of Elki speaking (real photos only; the old picture 30 used the same photo, so it is gone). Picture 39 is the team making the flowers (a plastic bottle was painted out). Scripts: `prep_v9.py`, `make_recap_v9.py`, `make_storyboard_v9.py`.

## v10: movement instead of still cards (about 86 s)
Anna did not like the v9 stacked Savoy picture, the team photo, or the still party artwork on black. Do not stack portraits of people or put pictures on black cards again.
- Party artwork: full screen with the records spinning, then it turns and lands exactly on the real dance floor in the room photo (`ARTFLOOR`).
- Savoy: the group photo fills the screen and the camera glides along it (`PAN`); Elki speaking is back as its own picture.
- Chagall: one sweep across the whole painted wall, from the chandelier to the violinist, replaces the table close-up and the team photo.
Scripts: `prep_v6.py`, `prep_v8.py`, `prep_v10.py`, `make_recap_v10.py`, `make_storyboard_v10.py`.

## v11: smooth start of the 50th birthday
The room clip began with 6 film frames from another camera angle (a visible jump under the title), and the candle clip ended with one. Both are left out (`KEEP`). The dissolve into the room is 0.7 s and its title fades in slightly later (`SOFT`). Everything else is as v10; the v10 storyboard still applies. After cutting a clip, check the frame-to-frame difference for a spike.

## v12: small plain titles, no film stills at the 50th birthday, no stacked photos (about 102 s)
Anna's notes of 1 January. Scripts: `prep_v6.py`, `prep_v8.py`, `prep_v10.py`, `prep_v12.py`, `make_recap_v12.py`, `make_storyboard_v12.py`.
- All lettering is now Jost (free font, OFL licence), small, low on the left, with a shadow only behind the words. No script on screen: the photo comes first.
- Sea wedding: empty seats first, then the seated guests; the couple and the pearl flowers are new. Family okay for the couple photo is still open.
- Peninsula: the long table takes the place of the moving star table.
- Mexican 80th Birthday: no photo pairs any more; Frida follows the chili bowl. She is a painting, so check the rights before publishing.
- Cipriani: no lounge; hats, cigar lady, flowers, band and drums are new. Performers' permission is still open.
- Reading 3: only photos, none from the film. Faces in the frames behind the red table are blurred.
- Chagall: two pictures from screen photos stand in until the video with the event photos can be read (43 MB, over the 10 MB download limit).
- Elki does not need to be in every event.

## v13: eight sharp Chagall photos (about 104 s)
Anna's notes on the v12 storyboard. Scripts as v12 plus `prep_v13.py`, `make_recap_v13.py` (`--part k n` renders one piece), `make_storyboard_v13.py`.
- Out: the couple photo, the jar with chilies, the single red flowers, the berries.
- Reading 3: the whole library (glide), then the books close; the orchids from the film are the one film shot, at Anna's request.
- Chagall: only photos from the new set ("ori-" files): room, team member with the logo T-shirt, Elki, wave, violinist, candles, ark, flowers. The place cards and the screen with the child's initials are left out of the crops.

## v14
Only change: at the gala the fabric portrait comes second, after the tables and arches (Anna's note on the v13 storyboard).

## v15
Only change: no photographer name in the Reading 3 title (Anna's request).

## v16
Only change: a white strip at the top of the books close-up, and 2-3 px black strips on the star table and dance floor pictures, are removed (`EDGE`).

## Music
`add_music.sh` puts 'Resolutions' by Scott Buckley (CC-BY 4.0, www.scottbuckley.com.au, credit required) on v16. The track is 100 BPM like the edit; one uncut stretch from 177.83 s. The song Anna first liked is a label release with no licence found, so it was not used.

Anna found Resolutions too slow; `add_music_v2.py` makes two upbeat versions (details and licences in its header). Option 1 is 100 BPM and on the cuts; option 2 is 120 BPM, beat meets the cut grid every 3 s, last hit on the logo.

Anna found music1/2 boring too. `make_music.py` makes original tracks (ACE-Step 1.5 XL turbo, MIT, commercial use allowed by its makers; about 3 min a track on CPU), `add_music_v3.py` puts two on the recap as music3 (anthem, seed 1) and music4 (pop, seed 12).

Anna chose the music herself: 'Motivational Success' by AtlasAudio (Pixabay 647564, mp3 in her Drive). `add_music_v4.py` makes the final video, elki_2026_recap_v16_final.mp4. The older music scripts are superseded.
