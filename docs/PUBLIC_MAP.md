# Public map hosting

**Live map:** [https://federico-cia.github.io/Whareformer-SuperFlex-Project/](https://federico-cia.github.io/Whareformer-SuperFlex-Project/). Deployed and verified on 1 December 2026, workflow run `46523052970`, attempt 3. [QR files](../assets/qr/README.md) and [verification receipt](../context/evidence/pages_20261201/verification.json). Anonymous desktop and touch-emulated mobile checks passed; no physical-phone test is claimed.

The map is packaged by `tools/build_poster_site.py` and deployed by [the Pages workflow](../.github/workflows/pages.yml) on pushes to `pipeline-finale` that change the map, its figures or deployment files. The website contains only the four map files, six reused PNG figures, an entry page and `.nojekyll`. Scientific data, source trees and the historical editor are not copied into the website.

## First activation

A repository administrator must open [Settings - Pages](https://github.com/Federico-cia/Whareformer-SuperFlex-Project/settings/pages) and select **Build and deployment - Source - GitHub Actions**. Writing repository files does not grant permission to enable Pages. If the `github-pages` environment has a deployment branch restriction, allow `pipeline-finale`.

For subsequent releases, rerun **Publish interactive poster map** or push a change matched by its paths. Preserve the current URL and allow `pipeline-finale` in the `github-pages` deployment branch rules. Initial activation and branch authorization were completed before the successful release.

## Release checks

Verify the actual deployment anonymously over HTTPS, including all three views, figure loading/enlargement, concept links and touch-sized layouts. Test a fresh browser session with mobile emulation and record that this is simulated, rather than a physical-phone check. Decode both QR images independently and confirm their exact target URLs. The repository QR should point to the current `pipeline-finale` branch.

The website's historical-map link opens the preserved historical directory on GitHub. Its original files and comments stay unchanged in the repository. Local/offline map behaviour is unchanged.

For a local package check, run:

```bash
node tools/check_poster_map.cjs
python tools/build_poster_site.py --output /path/to/new-empty-folder
```

The builder refuses a non-empty output folder. Public hosting and QR readiness require the release checks above, in addition to a successful local package build.
