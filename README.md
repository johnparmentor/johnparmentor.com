# johnparmentor.com

[John Armentor’s website](https://johnparmentor.com/) runs on Cloudflare Pages. The static site contains an HTML and PDF résumé and two interactive projects.

- [SENTINEL](https://johnparmentor.com/sentinel) explores four synthetic signal histories and a separate spectrum replay.
- The Anchorholt example shows how much memory a rolling update needs. It runs in the browser with fixed inputs.

## Local preview

Run `python -m http.server 8080 --bind 127.0.0.1 --directory site` and open http://127.0.0.1:8080/. The preview server does not apply Cloudflare Pages headers.

Regenerate the static demo with `python -ISB import_demo.py ../sentinel-radio` from the pinned Apache-2.0 SENTINEL source. Edit the public dashboard layout in `dashboard.css` and the shared canvas and stylesheet palette in `import_demo.py` before regenerating. The import adds site navigation and bundles local scripts with the license. No receiver, real data or API is deployed. Cloudflare serves sentinel.html at /sentinel. For local HTTP preview open /sentinel.html.

## Checks and release

Run `python -ISB test_site.py` and `node --check site/site.js`. Check that the slider reports a deficit below 384 MiB and fits at 384 MiB. Edit site/resume.html and site/resume.css together. Open /resume.html in Chromium, print to PDF with headers and footers off and save the single Letter page as site/John-Armentor-Resume.pdf. Check the links and text before committing.

Merge reviewed changes to `main`. GitHub Actions runs **Website / Site checks**. A separate publisher checks the successful revision and uploads approved files from `site/` through Cloudflare Pages Direct Upload. Review changes to the file list, workflow and response headers with the publisher configuration.

Verify the HTML résumé and PDF, both interactive examples, HTTPS, response headers, the `www` redirect and a missing route returning HTTP 404.

## Roadmap

Move publishing to a hosted job that can deploy while the workstation is offline. Require successful site checks on the exact protected `main` commit, restrict deployment credentials to the publishing job and preserve the approved file list, header checks and preview verification.

**Completion test.** With the workstation offline, publish a reviewed change and verify the production revision and HTTPS checks above. Confirm a failed check blocks publication and rehearse restoring a verified revision in preview.

Code is licensed under Apache-2.0. Please replace my name, résumé text and personal links if you reuse the site.
