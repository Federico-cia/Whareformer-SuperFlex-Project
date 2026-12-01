# Public map maintenance

[Live map](https://federico-cia.github.io/Whareformer-SuperFlex-Project/) - [Poster QR files](../assets/qr/README.md) - [Release evidence](../context/evidence/pages_20261201/verification.json)

GitHub Pages serves the map independently of a local computer or GitHub login. The [deployment workflow](../.github/workflows/pages.yml) publishes from `pipeline-finale` when map, figure or deployment files change; it can also be rerun manually.

`tools/build_poster_site.py` packages four map files, nine PNG figures, an entry page and `.nojekyll`. It excludes data, source trees and the historical editor. The website's historical-map link opens the preserved directory on GitHub.

Keep Pages configured with **GitHub Actions** and allow `pipeline-finale` in the `github-pages` environment. Administrative changes require a repository administrator. Preserve the existing URL when updating the map so printed QR codes remain valid.

The builder versions CSS/JavaScript requests by content hash, so revised application files do not reuse an old browser cache while the map URL stays fixed.

Before a release, check the deployed HTTPS site anonymously, all three views, figures, deep links and mobile/touch layouts. Record emulation separately from physical-phone tests. Decode both QR targets independently.

```bash
node tools/check_poster_map.cjs
python tools/build_poster_site.py --output /path/to/new-empty-folder
```

The builder refuses non-empty output folders. Local builds alone do not verify deployment.
