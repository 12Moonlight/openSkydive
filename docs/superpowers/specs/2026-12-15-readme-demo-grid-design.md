# README demo grid design

## Intent

The README's only picture is a placeholder SVG. This change adds a "What it can do"
section with a 2×2 grid of looping GIFs. Each GIF shows the openSkydive pill over mock app windows from an
OSWorld 2.0 workflow. The grid is a placeholder until real recordings exist.

## Goals

1. Four tiles, each adapted from a task on the public OSWorld 2.0 page, each showing one openSkydive feature.
2. The pill in each GIF matches the real overlay UI (`src/ui/view.ts`, `src/styles/glass.css`).
3. One command regenerates all four GIFs, with no model key, no Tauri build and no Screen Recording permission.

## Non-goals

1. Running the real agent on OSWorld tasks.
2. Replacing `assets/demo-placeholder.svg` at the top of the README.

## Anti-goals

1. A GIF that implies openSkydive finishes an OSWorld 2.0 task. Each tile has a "Scripted demo" badge in the
   frame and a caption that names its OSWorld 2.0 source.
2. Content copied from the gated task dataset. Tiles 1 to 3 use examples published on https://osworld-v2.xlang.ai/.
   Tile 4 uses a category from that page, and its caption says "Inspired by".

## Tiles

| Tile | OSWorld 2.0 source | Feature shown |
| --- | --- | --- |
| File an expense claim from a receipt | ExpenseFlow workflow | Asks before submitting (amber confirm) |
| Keep a purchase sheet in sync with chat | Task035, purchase requests | Adds a late approval mid-task |
| Model a bracket from a drawing | FreeCAD bracket task | Visual, precise work |
| Ask when two sources disagree | Proactive-interaction category; the page has no worked example, so the scenario is ours | Stops and asks when two sources disagree |

## Approaches

1. HTML scenes with a copy of the pill's CSS, filmed headless. Chosen for this change. The recording runs anywhere
   Chrome runs. The pill can drift from `src/styles/glass.css`; `scripts/demo-grid/scenes.html` marks that with a
   `ponytail:` comment.
2. The same scenes with the real view rendered through `src/transport/fakeTransport.ts` (`src/main.ts:25` already
   runs the bar in a plain browser). Follow-up: it removes the drift, and it needs `FakeTransport` to accept a
   script.
3. Real Tauri app with the demo agent, recorded by `scripts/record-overlay.sh`. Rejected for now: macOS only,
   needs Screen Recording permission, and the app windows would still be staged by hand.

## Decisions

1. The pill is drawn at 1.8× its real size inside a 1280×800 scene. At README tile width (about 420 px) the real
   size gives 5 px text. The "Scripted demo" badge tells readers the frame is staged.
2. Each scene shows the screen-edge glow: blue while working, amber while waiting for the user.
3. Each loop runs 10 to 14 seconds and ends on the green done state.
4. The grid is an HTML table of `<img>` GIFs, two per row, with a header and a two-line caption per tile.
5. The scenes are a macOS desktop with app windows drawn after the real apps' layouts: Thunderbird, LibreOffice
   Calc and FreeCAD (the open-source apps OSWorld uses), a Firefox-style browser, a team chat app and a PDF viewer. The macOS
   menu bar names the app in front. The windows use drawn icons, generated avatars and fictional companies
   (Northpeak, Ridgeline Supply, Brightline Studio). They use no product logos.
6. `scripts/demo-grid/scenes.html` holds all four scenes. `?solo=t1` shows one tile at full size; `?freeze=N`
   stops it after frame N with animations off.
7. `scripts/demo-grid/record.py` films two loops of each scene with Playwright and system Chrome, then cuts one
   full loop from the second run. The cut loops without a jump because the scene repeats exactly. ffmpeg writes a
   720 px, 10 fps, 128-colour GIF to `assets/demo/`; each is under 2.5 MB.
