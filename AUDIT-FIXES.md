# V11 change log / regression fixes

The original V7-to-V8 audit was retained as the baseline, but the owner subsequently requested a more animated, non-selectable, global-paint design. V11 supersedes the older isolated-studio behavior and prior audit claims.

| Area | V11 implementation |
|---|---|
| Background | Coherent diagonal halftone flock, smooth gradient, fine ink specks and full-page spray canvas. |
| Layout | Restrained editorial cover, consistent reading surfaces, preserved asymmetric project and case-study structure. |
| Navigation | Sticky floating icon bar, compact breakpoint, paint controls, search, motion and reading progress. |
| Paint | One shared reserve on all pages; zero stored correctly, capped amount, slow animated incremental refill, two-axis gesture, color/nozzle, clear and keyboard stamp. |
| Motion | Stencil entrance, 2D press stamp, impact ring, diagram pulses and subtle flock drift. Removed hover lifts and perspective tilt. |
| Mobile | Compact menu and paint controls; opt-in touch drawing, explicit return to scrolling. |
| Accessibility | Native controls, labels, keyboard escape/focus, system reduced-motion support. Non-selection is the requested exception. |
| Engineering | Single canvas, bounded marks and device pixel ratio, lazy brush stamp generation, no separate studio or duplicate IDs, pause drawing on lost focus, static route preservation. |
| Tests | Separate pure gesture tests and updated browser suite; old results are not carried forward. |
