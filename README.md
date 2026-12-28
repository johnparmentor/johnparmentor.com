# johnparmentor.com

[John Armentor’s website](https://johnparmentor.com/) runs on Cloudflare Pages. The static site contains an HTML and PDF résumé and three interactive projects.

- [SENTINEL](https://johnparmentor.com/sentinel) explores four synthetic signal histories and a separate spectrum replay.
- [Anchorholt](https://johnparmentor.com/anchorholt) compares overlap and stop-first updates across CPU, memory, tasks and scratch space. The browser selects a precomputed CLI comparison for each synthetic host and candidate pair.
- [Anchorholt Reader](https://johnparmentor.com/reader) replays captured Go responses for seven staged documentation bundles. Verification, promotion and rollback are simulated.

## Local preview

Run `python -m http.server 8080 --bind 127.0.0.1 --directory site` and open http://127.0.0.1:8080/. The preview server does not apply Cloudflare Pages headers.

Regenerate the static demo with `python -ISB import_demo.py ../sentinel-radio` from the pinned Apache-2.0 SENTINEL source. Edit SENTINEL’s architecture section in `sentinel-design.html`. All three project diagrams use `site/architecture.css`. Edit the public dashboard layout in `dashboard.css` and the shared canvas and stylesheet palette in `import_demo.py` before regenerating. The import adds site navigation and bundles local scripts with the license. No receiver, real data or API is deployed. Cloudflare serves the project pages at /sentinel, /anchorholt and /reader. Local HTTP previews use the corresponding .html URLs. The homepage redirects old #lab and #skills bookmarks. Cloudflare Pages redirects both retired case study URLs to the homepage via `_redirects`.

## Anchorholt preflight

Edit `preflight.js` for the UI. Run `python -ISB build_preflight.py ../pi-platform-seed` with Python 3.12+ to rebuild `site/site.js`. The build reads only the pinned CLI, planner, contract and two public examples from Git. It calls the CLI entry point for all 81 host budgets and 16 candidate configurations. The generated bundle contains gzip-compressed inputs, exit codes and comparison reports. No private inventory or backend is involved.

To reproduce an individual result, expand the report, download both JSON inputs and run the displayed command in the linked Anchorholt revision. The chart uses the API reservation alone during a stop-first interruption. Anchorholt reports both strategy peaks and uses overlap for the exit code.

## Reader validation lab

With Linux, Python and Go 1.27 installed, run `python3 -ISB build_reader.py ../anchorholt-reader` (optionally append an absolute Go executable path). On Windows the script invokes Linux tools in the default WSL distribution. Git supplies the pinned module, handler and upstream tests. The build adds `capture_test.go` to a temporary copy, runs the Go tests and bundles the captures with `reader.js` as `site/reader.js`. No socket, live server or real documentation is needed.

The harness exercises /validate while confirming /ready and / still serve the original edition. It then captures /ready and / with each fixture isolated as current. The oversized input stores its trailing padding by byte count. Compare the valid, embedded markup and unexpected digest cases. Only the first two should reach promotion. The lab uses fixed reference digests and does not authenticate publishers.

## Landscape fingerprints

After editing the public files or regenerating a demo, run `python -ISB build_landscape.py` and include both generated files in the release. The offline checks reject stale output. Edit `landscape.svg.in` and `landscape.js` at the repository root. The generated `site/stack.svg` contains four SVG views and `site/home.js` contains the manifest and fingerprint dialog. No browser requests for the input files are needed.

The manifest hashes the approved upload files except these two generated outputs, substituting their templates and the generator under `src/`. SHA-256 hashes use file bytes before hosting changes. Sort names lexicographically. Each leaf hashes a zero byte, the UTF-8 name, another zero byte and the raw content digest. Each parent hashes byte 1 followed by two raw child digests. Carry an unpaired node to the next level unchanged.

The root positions the sun and supplies 256 clockwise ring marks, with gaps for zero bits. Each illustrated page’s HTML digest supplies four bytes per ridge for horizontal position, height on the horizon, width and vertical scale. Identical inputs reproduce the same artwork. This visual fingerprint does not authenticate a deployment.

## Checks and release

Run `python -ISB test_site.py` and `node --check` on each published script. Check that the overlap deficit scenario reports an 84 MiB shortfall and stop-first fits with interruption. Exact fit should pass and multiple limits should refuse both strategies. The on-screen skills section is excluded from the one-page PDF. For changes to the printed résumé, edit site/resume.html and site/resume.css together. Open /resume.html in Chromium, print to PDF with headers and footers off and save the single Letter page as site/John-Armentor-Resume.pdf. Check the links and text before committing.

Merge reviewed changes to `main`. GitHub Actions runs **Website / Site checks**. A separate publisher checks the successful revision and uploads approved files from `site/` through Cloudflare Pages Direct Upload. Review changes to the file list, workflow and response headers with the publisher configuration.

Verify the HTML résumé and PDF, all three interactive examples, HTTPS, response headers, the `www` redirect and a missing route returning HTTP 404.

## Roadmap

Move publishing to a hosted job that can deploy while the workstation is offline. Require successful site checks on the exact protected `main` commit, restrict deployment credentials to the publishing job and preserve the approved file list, header checks and preview verification.

**Completion test.** With the workstation offline, publish a reviewed change and verify the production revision and HTTPS checks above. Confirm a failed check blocks publication and rehearse restoring a verified revision in preview.

Code is licensed under Apache-2.0. Please replace my name, résumé text and personal links if you reuse the site.
