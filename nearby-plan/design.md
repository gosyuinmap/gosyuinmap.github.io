# GosyuinMap: more places + nearby notifications (design, Dec 21 2026)

Facts about the current app come from the public privacy policy. Check every "current app" line against the code.

## 1. What the app already has (from the privacy policy)
- 460 curated places (183+ shrines, 200+ temples; list in current-places.json, taken from the site).
- "Tell me when I'm near a shrine", OFF until the user turns it on. When on: asks for Always
  location, iOS watches regions around the 15 nearest places not yet in the stamp book; the
  notification is local (no push). Android: same with Play services geofencing.
- Telemetry already counts: answer when turning on (and where), turning off, sent, opened,
  stamp within 10 minutes.

## 2. More places
Source: OpenStreetMap, amenity=place_of_worship + religion=shinto|buddhist, per prefecture,
via build_places.py. English names: OSM name:en, then the Wikidata English label, then
name:ja-Latn. Notability: number of Wikipedia languages with an article (Wikidata sitelinks).

Tiers
- A: the 460 curated places. Full guide, own stamp. Unchanged.
- B (recommended): OSM places that have a wikidata tag, minus sub-shrines, graves and the
  460. Shown on the map as smaller pins (clustered). Notify only when `notify` is true
  (English name + article in English Wikipedia or 2+ languages).
- C (not recommended): every named shrine/temple (Japan registers about 80,000 shrines and
  about 76,000 temples; OSM has a large share, many are tiny roadside shrines with no English
  name). Too noisy for notifications, heavy for the map.

Licence (ODbL)
- Keep OSM data in its own file (places-extra.json), never merged into the curated data file.
- Show "© OpenStreetMap contributors" in Credits and in the map attribution line near the
  extra pins; add it to credits.html on the site.
- Publish places-extra.json + places-extra.LICENSE.txt on the website (offers the extract
  under ODbL as required).
- Wikidata is CC0, nothing needed.

Extra place in the app (tier B), minimal UI
- Pin + sheet: English name, Japanese name, "Shrine"/"Temple", Walk there, Open in Maps,
  "Information from OpenStreetMap". No guide text, no photos.
- Stamp: a generic stamp per kind (shrine stamp / temple stamp) with the place name set in
  the label, so these visits still fill the stamp book. Pressable only on the spot, as now.
- Telemetry for opening an extra place: add `tier: extra`; never the place.

## 3. Background notifications (iOS)
Limits that shape it
- 20 monitored regions per app (CLMonitor conditions or CLCircularRegion), shared by all
  uses in the app. Region entry is reliable from about 100 m radius; detection can lag by
  a few minutes and needs cell/Wi-Fi changes.
- On entry the app is relaunched in the background for a few seconds: enough to check rules
  and schedule a local notification, not to do network work.
- Needs Always authorization + notification permission. The app requires iOS 26, so
  CLMonitor is available; keep whichever API the app already uses.

Region rotation
- Pool = tier A + tier B with notify=true, minus places already stamped, minus places
  notified in the last 30 days, minus muted places.
- Only when the device is in Japan (bounding box check on the last location). Outside Japan,
  stop monitoring and stop significant-change updates.
- Monitor the 18 nearest pool places, radius 150 m (200 m if the nearest is over 3 km away).
- Region 19: a refresh fence centered on the user, radius = distance to the 18th place,
  clamped to 300 m to 3 km. Exiting it recomputes all regions.
- Also startMonitoringSignificantLocationChanges as a backup trigger to recompute (it
  relaunches the app after a force-quit). Recompute at most once every 5 minutes.
- Region 20: kept free (walk/arrival or future use). Check the code for other regions in use.

Rules when a place region is entered (all local, in this order)
1. Feature on, Always still granted, notifications allowed. Otherwise stop and clean up.
2. Quiet hours: nothing between 21:00 and 8:00 Japan time.
3. Speed: if the current speed is over 7 m/s (train, car), skip.
4. Caps: at most 2 a day (setting: 1, 2 or 3), at least 90 minutes apart.
5. "Mute for today" not set.
6. Schedule the notification now; record place id + time (for the 30-day rule).

Notification
- Category "nearby" with actions "Walk there" (opens the place and starts the walk) and
  "Not today" (mutes for the rest of the day). Tap opens the place sheet.
- interruptionLevel .active (not time-sensitive), threadIdentifier "nearby".
- Copy in copy.md.

Turning it on (the real fix for "3 users")
- Keep the switch in Settings, but also offer it at the right moment with a short sheet:
  a) right after the first stamp is pressed, and
  b) when the app opens in Japan with location allowed and no stamp yet, after the first walk
     starts.
  Never during the introduction for people who said "planning a trip".
- Sheet -> "Turn on" -> notification permission (if needed) -> Always authorization
  (requestAlwaysAuthorization after When In Use shows the iOS upgrade prompt once).
- If "Not now": ask once more after 7 days, then only in Settings.
- Telemetry: existing answer event with `where: after_first_stamp | first_walk | settings`.

Android: same pool and rules; geofences limit is 100 per app, so 18 + refresh fence is fine.

## 4. Privacy policy changes
- "the 15 nearest such places" -> "up to 18 nearest such places".
- Add: notifications are limited to 2 a day (adjustable), not at night (21:00 to 8:00).
- Add a line in section 5: the extra places come from OpenStreetMap (© OpenStreetMap
  contributors, ODbL) and ship inside the app; no request is made for them.
- Section 6: the nearby "sent" and place-open counts say whether the place is a curated one
  or from the extra list, never which place.
