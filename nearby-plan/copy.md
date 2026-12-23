# GosyuinMap nearby notifications: English copy (Dec 21 2026)

Rules: the stamps are keepsake stamps, never called goshuin. No exclamation-mark spam,
at most one per notification. {name} = English name, {line} = the curated one-line
description (tier A only). Region entry is about 150 m out, so "about 2 minutes on foot".

## Notifications, curated places (tier A), rotate in order
1. Title: {name} is about 2 minutes away
   Body: {line} Tap to walk there and press its stamp.
2. Title: You're close to {name}
   Body: {line} It isn't in your stamp book yet.
3. Title: {name}, just around the corner
   Body: A short detour adds a new stamp to your book.

## Notifications, extra places (tier B)
Shrine
1. Title: A shrine nearby: {name}
   Body: About 2 minutes on foot. Worth a quick stop?
2. Title: {name} is right around here
   Body: A local shrine you haven't visited yet. Tap to walk there.
Temple
1. Title: A temple nearby: {name}
   Body: About 2 minutes on foot. Worth a quick stop?
2. Title: {name} is right around here
   Body: A local temple you haven't visited yet. Tap to walk there.

Actions: "Walk there" / "Not today"

## Turn-on sheet (after the first stamp, or on the first walk in Japan)
Title: Don't walk past a shrine
Body:
- We'll let you know when you're a couple of minutes from a shrine or temple that isn't in
  your stamp book yet, even when the app is closed.
- At most 2 a day, and never at night.
- Your location stays on your iPhone. Nothing is sent to us.
Primary button: Turn on
Secondary button: Not now
Footnote (small): Next, iOS will ask to use your location "Always". That lets your iPhone
notice the shrine while GosyuinMap is closed.

If Always is declined (shown once):
Title: Notifications need "Always"
Body: Without it your iPhone can't notice nearby shrines while the app is closed. You can
change this any time in Settings.
Buttons: Open Settings / Keep it off

## Settings
Row: Tell me when I'm near a shrine (existing)
Sub-row: Up to [1 / 2 / 3] a day
Footer: Never between 9 pm and 8 am. Only places not yet in your stamp book.

## Location usage strings (Info.plist), check the current ones first
NSLocationAlwaysAndWhenInUseUsageDescription:
"GosyuinMap uses your location in the background only if you turn on nearby notifications,
to tell you when you're near a shrine or temple. It stays on your iPhone."

## Extra place sheet
Kind line: Shrine / Temple
Footnote: Information from OpenStreetMap. © OpenStreetMap contributors
