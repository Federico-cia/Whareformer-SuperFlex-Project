# Interactive research map

[Open the public map](https://federico-cia.github.io/Whareformer-SuperFlex-Project/) - [Print-ready QR files](../assets/qr/README.md)

The map separates static, original Whareformer components from our interactive geometry, memory and score-correction path. Inputs are at the top and predicted tracks at the bottom.

| View | Purpose |
|---|---|
| What we added | Six concepts explaining the causal memory and integration |
| How the design changed | Ten designs grouped into reconstruction, fused points and separate views |
| How b and w are fitted | Development targets, scalar optimization, fixed-coefficient test and the initial pilot |
| What we learned | Conditional ranking, active tracking, real bank examples and their limits |

The opening explanation connects cloud production, view memory and calibrated association as parts of one system. Select coloured blocks, previous/next controls or contextual links. Figures enlarge, close with Escape and can open at full resolution. Concept URLs such as `index.html#method/memory` and `index.html#calibration/c2` can be shared directly.

For offline use, clone the repository and open `index.html`, keeping both `assets/readme/` and `assets/map/` in place. GitHub source/evidence links require internet access; the local map itself needs no server. The [canonical results](../results/final/RESULTS.md) remain authoritative.

The 26 cards use ten figures: seven research examples/results and three map-specific diagrams/plots. The results view also displays ranking, tracking and real bank examples directly in a gallery with their numerical tables. The same card data supply the gallery and detailed explanations. Select a figure to enlarge it; on narrow screens the full-resolution image can be scrolled. Tables scroll within their container.

Conceptual diagrams are labelled. Calibration losses, ranking intervals and tracking values follow the canonical summaries. The two real examples use chronologically selected normalized point samples, with a success and a failure; they illustrate the fixed-W0 diagnostic and do not imply improved tracking. [Selection and source samples](../results/final/qualitative/README.md).

`node tools/check_poster_map.cjs` checks references, contextual links and displayed metrics against canonical sources. [Hosting maintenance](../docs/PUBLIC_MAP.md) explains deployment; [historical map](../mappa_interattiva/README.md) preserves the earlier architecture.
