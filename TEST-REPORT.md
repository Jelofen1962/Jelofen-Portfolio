# V11 final verification

**1,517/1,517 recorded source and Chromium assertions passed. Zero failures.** The count includes repeated assertions across pages and viewport sizes, not unique features. In addition, `node --test tests/paint.test.cjs` passed all six unit tests. Raw browser/source assertions: `tests/results.csv`.

## Scope
- Generated all 16 original routes. Checked 867 local destinations/assets, page structure, English-only visible text, unique IDs, image dimensions and named controls. The original content database is unchanged.
- Tested each of the 16 pages at 320, 390, 768, 1024 and 1440 CSS pixels: no horizontal overflow or captured JavaScript errors; computed text contrast and native menu behavior passed.
- Verified project filters and search, empty-state recovery, command palette, keyboard shortcut, diagram flow, reduced-motion preference, scroll progress, sticky navigation, résumé print and PDF asset, and static content without JavaScript.
- Verified global mouse painting, actual nonempty canvas pixels, color and nozzle selection, keyboard stamps, clearing, touch opt-in and actual touch painting, paint preference retention in a simulated storage fixture, zero-level persistence, controls and focus restoration.
- Verified both horizontal and vertical shake cycles, no refill after two completed shakes, a 23–26% increment after three cycles, capped manual refill, and bounded pure gesture mechanics.
- Checked coherent flock animation and motion-off behavior.

## Limits
The Chromium harness renders embedded exact local assets because direct URL navigation is blocked in this environment. Local destinations are validated from the source, not a live HTTP crawl. The test storage fixture simulates persistence; actual browser origin storage, external links, Google Fonts delivery, cross-document transitions and real-world performance remain unverified. Run the same suite against the local server with `--url http://127.0.0.1:8000` for an origin test. Computed text contrast is not a full WCAG certification. Non-copyable text is a requested deterrent, not DRM.
