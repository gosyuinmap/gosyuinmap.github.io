# Brief: more places + nearby notifications (next app version)

Approved direction. Plan in design.md, all English strings in copy.md, data script in
build_places.py, the 460 curated places (read from this site) in current-places.json.
This folder is a working handoff on a draft branch: do not merge it to main.

Rules for this round
- Build it as the NEXT version in ~/personal/gosyuin, on a new branch/worktree off main.
  Version 1.0.10 (build 97) is waiting for App Review: don't touch its worktree or submission.
- Stop before App Store submission. The owner reviews the look first, and submission also
  waits until 1.0.10 clears review.

Steps
1. Data: write current-places.json from the app's own curated data if it differs from the one
   here (fields slug, name_ja, lat, lon), then
   `python3 build_places.py --current current-places.json --out out/`
   (47 Overpass queries + Wikidata lookups, cached, safe to rerun). Check out/stats.json and
   spot-check about 20 places (names, positions, no sub-shrines or graves).
2. App: read the existing nearby-alert code first and keep its API. Load places-extra.json as
   a separate source (never merged into the curated data); smaller clustered pins; minimal
   sheet; generic shrine/temple stamp; pool, rotation and rules per design.md section 3;
   turn-on sheet; telemetry; "© OpenStreetMap contributors" in Credits.
3. Site: on this same branch, add places-extra.json + places-extra.LICENSE.txt, the OSM line on
   credits.html and the privacy policy edits (design.md section 4, both languages). Keep it
   unmerged until the app version ships.
4. Test in the simulator with a GPX route through Kyoto Higashiyama and Tokyo Asakusa: caps,
   quiet hours, refresh fence, relaunch after force-quit.
5. Screenshots for review: push PNGs to this branch in `nearby-plan/shots/`:
   (1) map with extra pins around Kyoto Higashiyama, (2) an extra place's sheet,
   (3) the turn-on sheet, (4) a nearby notification on the Lock Screen, (5) Settings with the
   new row. A short screen recording (mp4, under 20 MB) of a simulated walk triggering a
   notification is a plus.
6. Final message: the totals from out/stats.json, what changed, what is left, anything you
   could not do. Bump the version number; archive if you like; do not submit.
