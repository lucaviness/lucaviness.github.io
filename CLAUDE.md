---
description: 
alwaysApply: true
---

# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

The personal website of Luca Caviness, at lucaviness.com, hosted on GitHub Pages. It is one static page: a Jeppesen-style approach plate (ILS or LOC Rwy 12 over the San Francisco Bay Area) with Luca as the airport, LWC. The links row and the numbered notes say who Luca is; everything else should look like a real plate.

## Files

- **index.html**: the page. It is generated, so don't edit it by hand; the next build would overwrite the change.
- **tools/plate/page.tpl**: the page's text: heading, date, links, briefing strip, notes, speed table and missed approach boxes
- **tools/plate/build.py**: draws the MSA circle, map, side view and minimums, and writes `index.html`
- **tools/plate/terrain.py**, **labels.py**: redraw the hills and water (`files/bay-terrain.svg`) and place the elevation labels. Rarely needed; see the top of each file.
- **tools/plate/hand.py**: traces Luca's handwriting, arrows and circles from photos into `hand.json` and `pen.json`. Only needed when a note is rewritten.
- **tools/make-preview.sh**: makes `files/preview.png`, the link preview
- **css/plate.css**: the page's styles, edited directly
- **css/style.css**: the old home page's styles, no longer used

## Making a Change

1. Edit `page.tpl`, `build.py` or `plate.css`.
2. Run `python3 tools/plate/build.py`.
3. **If `css/plate.css` changed, raise the version number** in `css/plate.css?v=N` in `page.tpl` and build again. Cloudflare caches the stylesheet for 4 hours, so without this visitors keep getting the old one. The same goes for the map: if its colors or shapes changed, raise `bay-terrain.svg?v=N` and `bay-terrain-night.svg?v=N` in `build.py`.
4. **If the top of the plate changed, remake the link preview** (heading, date, links row, briefing strip, notes, or the top of the map): run `bash tools/make-preview.sh`, look at `files/preview.png`, and commit it with the change. It is the picture people see when lucaviness.com is texted or posted.
5. Look at it with `python3 -m http.server 8000`, on both a desktop and a phone size.

## Design Rules

- **It should be a beautiful, accurate approach plate.** Check details against real Jeppesen plates before adding or changing them.
- The plate keeps the same proportions on every screen and never reflows. On phones the whole plate fits the screen without scrolling, and people pinch to zoom. On a computer about three quarters shows at first and the rest scrolls.
- The page is static, with two hidden exceptions that nothing on the page mentions. Tapping the ILS, OAK or SAU box plays its Morse code (the buttons are placed in `page.tpl`; move them if the boxes move in `build.py`). Tapping the paper airplane switches to a night chart and back. The choice survives a reload (kept in `sessionStorage`), but a new visit starts on the day chart. Night colors are in `css/plate.css` (`:root.night`) and `tools/plate/build.py` (`NIGHT`, for the map); check both charts after changing colors.
- For people who don't fly, "what is this?" beside the heading shows handwritten notes and hides them again. They are drawn by `pen()` in `build.py`: in the margins on wide screens, in the map's open spots on phones. Phones also get a highlighter swipe behind the links row (`.mark` in `plate.css`). Keep them off the chart's own text, and out of print and the link preview. The writing, arrows and circles are Luca's own, traced from photos into `tools/plate/hand.json` (words) and `tools/plate/pen.json` (lines) by `tools/plate/hand.py`.
- **Always use sharp corners (border-radius: 0).** The only exceptions are shapes that are rounded on real plates: the 11-1 oval, the ILS bubble and the VOR box.
- The water stays pale blue with an outline. The blue, `#d6effb`, is matched to Jeppesen's Oakland ILS or LOC Rwy 12 plate. Jeppesen's lavender was tried and turned down.
- It prints as one 5.5 x 8.5 inch page, always as the day chart, with room for binder holes on the left.
- Keep the wording plain. The links row is small and low-key.
- Invented on purpose: SNRAF, BAINN and its 900′, MTTAM, the missed approach (it uses the real Sausalito VOR; radials on the VORs here are true minus 17, courses elsewhere true minus 13), TILDN and its alternate hold (boxed like the one on Jeppesen's Portland ILS or LOC Rwy 10R), and the names MAINE, SIMMS and BEARS (at the real fixes RAIDR, ALCAT and PLAZA). Most other numbers come from the FAA's Oakland ILS or LOC Rwy 12 plate.
- External links use `target="_blank"` with `rel="noopener noreferrer"`.

## Publishing

- Pushing to `main` publishes the site. Work on a branch and merge it with a pull request.
- `CNAME` keeps the site at www.lucaviness.com; leave it alone.
- Nothing is built on the server: commit the generated `index.html` along with its sources.
