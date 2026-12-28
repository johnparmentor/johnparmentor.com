# johnparmentor.com

My résumé, a synthetic SENTINEL research dashboard with four minute-by-minute signal studies and a separate spectrum replay and an interactive example of memory use during a rolling update. The example uses fixed numbers and runs in the browser. It has no connection to a live deployment.

## Local preview

Run `python -m http.server 8080 --bind 127.0.0.1 --directory site` and open http://127.0.0.1:8080/. The preview server does not apply Cloudflare Pages headers.

Regenerate the static demo with `python -ISB import_demo.py ../sentinel-radio` from the pinned Apache-2.0 SENTINEL source. The import adds site navigation and bundles local scripts with the license. No receiver, real data or API is deployed. Cloudflare serves sentinel.html at /sentinel. For local HTTP preview open /sentinel.html.

## Checks and release

Run `python -ISB test_site.py` and `node --check site/site.js`. Check that the slider reports a deficit below 384 MiB and fits at 384 MiB. Edit site/resume.html and site/resume.css together. Open /resume.html in Chromium, print to PDF with headers and footers off and save the single Letter page as site/John-Armentor-Resume.pdf. Check the links and text before committing.

Deploy only the contents of `site/` from a clean, tested main commit using Cloudflare Pages Direct Upload. After publishing, check HTTPS, response headers and an unknown route for HTTP 404.

Code is licensed under Apache-2.0. Please replace my name, résumé text and personal links if you reuse the site.
