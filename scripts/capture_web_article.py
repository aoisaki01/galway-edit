"""Capture an ad-free 16:9 Retina (2560x1440) screenshot of a public web article and extract exact DOM pixel boxes for After Effects Stabilo highlights."""

import argparse
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

FIND_RANGE_JS = r"""
(phrases) => {
  const norm = s => s.replace(/[\u2018\u2019]/g, "'").replace(/[\u201C\u201D]/g, '"').toLowerCase();
  const results = {};
  const dpr = window.devicePixelRatio || 1;
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, null);
  const nodes = [];
  let n;
  while ((n = walker.nextNode())) {
    if (n.nodeValue && n.nodeValue.trim().length > 2) nodes.push(n);
  }
  for (const ph of phrases) {
    const lowPh = norm(ph);
    for (const node of nodes) {
      const idx = norm(node.nodeValue).indexOf(lowPh);
      if (idx !== -1) {
        const range = document.createRange();
        range.setStart(node, idx);
        range.setEnd(node, idx + ph.length);
        const rects = Array.from(range.getClientRects()).filter(
          r => r.width > 4 && r.height > 4 && r.bottom > 0 && r.top < window.innerHeight
        );
        if (rects.length) {
          results[ph] = rects.map(r => ({
            x: Math.round(r.left * dpr),
            y: Math.round(r.top * dpr),
            w: Math.round(r.width * dpr),
            h: Math.round(r.height * dpr),
          }));
          break;
        }
      }
    }
  }
  return results;
}
"""

SAFE_AD_CLEANUP_JS = r"""
() => {
  // Target ONLY specific ad/sticky-banner selectors.
  // NEVER use broad wildcard selectors like [class*="modal"] or [class*="popup"] that can blank the entire page body.
  const selectors = [
    '[class*="sticky-ad"]',
    '[class*="ad-wrapper"]',
    '[class*="ad-callout"]',
    '[data-ad-name]',
    '[class*="recommended-video"]',
    '.video-player-container',
    'iframe[id*="google_ads"]',
    'aside',
  ];
  document.querySelectorAll(selectors.join(',')).forEach(el => {
    el.style.display = 'none';
  });
  document.querySelectorAll('div').forEach(el => {
    const st = getComputedStyle(el);
    if (
      (st.position === 'fixed' || st.position === 'sticky') &&
      el.getBoundingClientRect().height > 120 &&
      el.tagName !== 'HEADER'
    ) {
      el.style.display = 'none';
    }
  });
}
"""


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("url", help="Public, non-paywalled article URL to capture.")
    ap.add_argument("--out-img", type=Path, required=True, help="Output 2560x1440 Retina PNG path.")
    ap.add_argument("--out-boxes", type=Path, required=True, help="Output JSON path for exact Stabilo pixel boxes.")
    ap.add_argument("--phrases", nargs="+", default=[], help="Exact phrases visible in viewport to measure for Stabilo highlights.")
    ap.add_argument("--scroll-y", type=int, default=None, help="Scroll to fixed CSS Y offset (useful to skip a top banner).")
    ap.add_argument("--scroll-to-text", type=str, default=None, help="Center the first paragraph containing this substring.")
    ap.add_argument("--whiten-right-x", type=int, default=None, help="Optional Retina X coordinate (e.g. 1620) to paint clean white right-sidebar space.")
    ap.add_argument("--whiten-top-y", type=int, default=140, help="Top Retina Y coordinate when whitening right sidebar (preserves masthead above it).")
    ap.add_argument("--wait-ms", type=int, default=2600, help="Post-load settle wait in milliseconds.")
    args = ap.parse_args()

    args.out_img.parent.mkdir(parents=True, exist_ok=True)
    args.out_boxes.parent.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(viewport={"width": 1280, "height": 720}, device_scale_factor=2)
        page = ctx.new_page()
        resp = page.goto(args.url, wait_until="domcontentloaded", timeout=25000)
        status = resp.status if resp else None
        if status and status >= 400:
            browser.close()
            print(f"ERROR: HTTP {status} on {args.url} — pick another clean public source.", file=sys.stderr)
            sys.exit(2)

        page.wait_for_timeout(args.wait_ms)

        # Basic check against bot-wall/paywall screens (never bypass; report cleanly)
        body_len = page.evaluate("() => (document.body && document.body.innerText) ? document.body.innerText.trim().length : 0")
        if body_len < 250:
            browser.close()
            print(f"ERROR: Page body too short ({body_len} chars) — likely gated or blocked; pick another public article.", file=sys.stderr)
            sys.exit(3)

        page.evaluate(SAFE_AD_CLEANUP_JS)

        if args.scroll_to_text:
            found = page.evaluate(
                """(needle) => {
                  const low = needle.toLowerCase();
                  for (const el of document.querySelectorAll('h1,h2,h3,p,blockquote')) {
                    if (el.innerText.toLowerCase().includes(low)) {
                      el.scrollIntoView({block: 'center', behavior: 'instant'});
                      return true;
                    }
                  }
                  return false;
                }""",
                args.scroll_to_text,
            )
            if not found:
                print(f"WARNING: --scroll-to-text '{args.scroll_to_text}' not found on page.", file=sys.stderr)
        elif args.scroll_y is not None:
            page.evaluate(f"window.scrollTo(0, {args.scroll_y})")

        page.wait_for_timeout(400)
        page.screenshot(path=str(args.out_img))
        boxes = page.evaluate(FIND_RANGE_JS, args.phrases) if args.phrases else {}
        final_url = page.url
        browser.close()

    if args.whiten_right_x is not None:
        im = Image.open(args.out_img).convert("RGB")
        dr = ImageDraw.Draw(im)
        dr.rectangle([args.whiten_right_x, args.whiten_top_y, im.width, im.height], fill=(255, 255, 255))
        im.save(args.out_img)

    payload = {
        "url": final_url,
        "resolution": [2560, 1440],
        "phrases": boxes,
    }
    args.out_boxes.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    missing = [ph for ph in args.phrases if ph not in boxes]
    print(f"Wrote {args.out_img} (2560x1440) and {args.out_boxes} ({len(boxes)}/{len(args.phrases)} phrases matched)")
    if missing:
        print(f"WARNING: Missing phrases in viewport: {missing}", file=sys.stderr)


if __name__ == "__main__":
    main()
