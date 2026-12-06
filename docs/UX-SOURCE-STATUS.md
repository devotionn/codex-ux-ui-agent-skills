# Source verification boundary

70 L1 records; 8 partially verified, 62 pending, 0 fully verified. Source and implementation status are independent; all knowledge-level implementation records remain conceptual. Existing prototype Pattern evidence is not knowledge-wide implementation verification.

## UX-001 Touch Slop
- UX-001-C01: [ViewConfiguration](https://developer.android.com/reference/android/view/ViewConfiguration#getScaledTouchSlop()) — platform_behavior; getScaledTouchSlop(); Living API reference; checked 2026-12-07. Android exposes a movement threshold in pixels before treating touch as scrolling. Limitation: Android-specific threshold; not a universal CSS pixel value or target size.
- UX-001-C02: [WCAG 2.2](https://www.w3.org/TR/2023/REC-WCAG22-20231005/#target-size-minimum) — definition; SC 2.5.8 Target Size (Minimum); W3C Recommendation 2023-10-05. Target Size (Minimum) addresses pointer target dimensions and exceptions rather than gesture travel. Limitation: Does not prescribe touch slop; evaluate exceptions separately.

## UX-005 Pointer Capture
- UX-005-C01: [Pointer Events Level 2](https://www.w3.org/TR/pointerevents2/) — platform_behavior; Pointer capture; implicit release; Pointer Events Level 2, 2019. Pointer capture retargets events; pointerup/pointercancel releases capture. Limitation: No proof of application cleanup or hardware behavior.

## UX-006 Pointer Cancellation / pointercancel
- UX-006-C01: [Pointer Events Level 2](https://www.w3.org/TR/pointerevents2/) — platform_behavior; pointercancel; implicit release; Pointer Events Level 2, 2019. pointercancel terminates the pointer stream and releases capture. Limitation: DOM behavior only.
- UX-006-C02: [Understanding SC 2.5.2 Pointer Cancellation](https://www.w3.org/WAI/WCAG22/Understanding/pointer-cancellation.html) — design_recommendation; SC 2.5.2 Pointer Cancellation; WCAG 2.2 Understanding (non-normative). WCAG cancellation concerns activation and is distinct from the DOM event. Limitation: Accessibility guidance, not DOM cancellation or application conformance.

## UX-021 Scroll Anchoring
- UX-021-C01: [CSS scroll anchoring](https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Scroll_anchoring) — platform_behavior; Overview; anchor node and adjustments; Living MDN reference. Anchor movement drives scroll adjustment to reduce content shifts. Limitation: Browser anchoring is not the custom demo's implementation.

## UX-022 Scroll Restoration
- UX-022-C01: [HTML Standard](https://html.spec.whatwg.org/multipage/nav-history-apis.html#dom-history-scroll-restoration) — platform_behavior; History interface; scrollRestoration; Living Standard; checked 2026-12-07. History scroll restoration can be controlled with auto or manual modes. Limitation: Does not ensure application-level restoration after changed data or virtualization.

## UX-061 Optical Size
- UX-061-C01: [CSS Fonts Module Level 4](https://www.w3.org/TR/2026/WD-css-fonts-4-20261104/) — platform_behavior; 8.1 font-optical-sizing; Working Draft 2026-11-04. Font optical sizing may choose an optical-size variation based on text size; variable fonts can expose opsz. Limitation: Draft; requires compatible font and does not guarantee a particular design.

## UX-064 Tabular Numerals
- UX-064-C01: [font-variant-numeric](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/font-variant-numeric) — platform_behavior; tabular-nums; Living MDN reference. tabular-nums requests equal-width numeral glyphs where supported. Limitation: Requires font support; not a guarantee against all layout shifts.

## UX-065 Kerning
- UX-065-C01: [CSS Fonts Module Level 4](https://www.w3.org/TR/2026/WD-css-fonts-4-20261104/) — definition; 6.3 font-kerning; Working Draft 2026-11-04. Kerning changes spacing contextually between glyphs; font-kerning controls font-provided metric kerning. Limitation: Does not prescribe general tracking or letter-spacing.

## Pending

UX-002 Hysteresis; UX-003 Input Buffering; UX-004 Gesture Disambiguation; UX-007 Haptic Feedback; UX-008 Inertial Scrolling; UX-009 Scroll Snapping; UX-010 Rubber-banding; UX-011 Hover Intent; UX-012 Perceived Latency; UX-013 Frame Pacing; UX-014 Spring Animation; UX-015 Interruptible Animation; UX-016 Velocity Continuity; UX-017 Object Constancy; UX-018 Spatial Continuity; UX-019 Optimistic Update; UX-020 Progressive Rendering; UX-023 State Persistence; UX-024 State Restoration; UX-025 Focus Management; UX-026 Resumption Lag; UX-027 Graceful Degradation; UX-028 Progressive Enhancement; UX-029 Local-first; UX-030 Offline-first; UX-031 Idempotency; UX-032 Race Condition; UX-033 Eventual Consistency; UX-034 Finite State Machine; UX-035 Direct Manipulation; UX-036 Natural Mapping; UX-037 Affordance; UX-038 Gulf of Execution; UX-039 Gulf of Evaluation; UX-040 Mode Error; UX-041 Cognitive Offloading; UX-042 Cognitive Viscosity; UX-043 Premature Commitment; UX-044 Information Scent; UX-045 Information Foraging; UX-046 Progressive Disclosure; UX-047 Faceted Navigation; UX-048 Semantic Distance; UX-049 Change Blindness; UX-050 Inattentional Blindness; UX-051 Attentional Capture; UX-052 Salience / Von Restorff Effect; UX-053 Figure–Ground; UX-054 Visual Weight; UX-055 Visual Rhythm; UX-056 Perceptual Uniformity; UX-057 Fitts’s Law; UX-058 Steering Law; UX-059 Optical Alignment; UX-060 Optical Centering; UX-062 Overshoot; UX-063 Baseline Alignment; UX-066 Dynamic Type / Text Scaling; UX-067 Situational Impairment; UX-068 Mixed-Initiative Interaction; UX-069 Adjustable Autonomy; UX-070 Trust Calibration.

Pending records have not been researched in this increment. Original Lauren post remains unverified. A URL alone does not verify a claim; the structural promotion check binds both definition and acceptance statement to recorded support, not human review. No private contract copied. Development metrics are not Agent efficacy; bytes are not tokens.
