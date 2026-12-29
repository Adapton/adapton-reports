"""Freeze light-theme diagrams, including charts drawn by report modules."""
from collections import defaultdict
import base64
import json
import mimetypes
import os
from pathlib import Path
import shutil
import sys
from urllib.parse import unquote, urlsplit

from playwright.sync_api import sync_playwright

from figures import write_index

ORIGIN = "http://reports.local/"
SNAPSHOT = """svg => {
  const copy = svg.cloneNode(true);
  const props = ('fill fill-opacity fill-rule stroke stroke-width stroke-linecap ' +
    'stroke-linejoin stroke-dasharray stroke-dashoffset stroke-opacity opacity ' +
    'color font-family font-weight font-style font-size text-anchor dominant-baseline ' +
    'letter-spacing visibility display paint-order marker-start marker-mid marker-end ' +
    'clip-path stop-color stop-opacity').split(' ');
  const originals = [svg, ...svg.querySelectorAll('*')];
  const clones = [copy, ...copy.querySelectorAll('*')];
  for (let i=0; i<originals.length; i++) {
    const node = originals[i], dest = clones[i], css = getComputedStyle(node);
    for (const attr of [...dest.attributes]) {
      if (/^on/i.test(attr.name)) dest.removeAttribute(attr.name);
    }
    for (const prop of props) {
      const value = css.getPropertyValue(prop);
      if (value && (i===0 || value !== getComputedStyle(node.parentElement).getPropertyValue(prop)
          || dest.hasAttribute(prop) || dest.style.getPropertyValue(prop))) {
        dest.style.setProperty(prop, value);
      }
    }
  }
  copy.querySelectorAll('script,style,animate,animateTransform').forEach(e=>e.remove());
  if (!svg.hasAttribute('viewBox')) {
    const r = svg.getBoundingClientRect();
    copy.setAttribute('viewBox', '0 0 '+ r.width +' '+ r.height);
  }
  copy.style.display='block';
  copy.style.removeProperty('max-width');
  copy.style.removeProperty('width');
  copy.style.removeProperty('height');
  copy.removeAttribute('height');
  copy.removeAttribute('width');
  copy.style.background='white';
  return new XMLSerializer().serializeToString(copy);
}"""

# Rasterize the standalone SVG as an image. This also checks that it works
# without the surrounding page, its stylesheets or its JavaScript.
RASTER = """async url => {
  const img = new Image();
  img.src=url;
  await img.decode();
  const canvas=document.createElement('canvas');
  canvas.width=1200;
  canvas.height=Math.round(1200*img.naturalHeight/img.naturalWidth);
  if (!(canvas.height>0 && canvas.height<16000)) throw Error('Bad aspect ratio: '+url);
  const ctx=canvas.getContext('2d');
  ctx.fillStyle='white';
  ctx.fillRect(0,0,canvas.width,canvas.height);
  ctx.drawImage(img,0,0,canvas.width,canvas.height);
  const pixels=ctx.getImageData(0,0,canvas.width,canvas.height).data;
  if (!pixels.some(v=>v<210)) throw Error('Empty figure: '+url);
  return canvas.toDataURL().split(',')[1];
}"""


def render(root):
    out = root / "figures"
    pages = defaultdict(list)
    entries = json.loads((out / "manifest.json").read_text())
    for entry in entries:
        for view in entry["views"]:
            pages[view["page"]].append(view)

    def local(route):
        url = route.request.url
        path = (root / unquote(urlsplit(url).path.lstrip("/"))).resolve()
        if not url.startswith(ORIGIN) or not path.is_relative_to(root) or not path.is_file():
            route.abort()
        else:
            route.fulfill(path=path, content_type=mimetypes.guess_type(path)[0] or "application/octet-stream")

    errors = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROME") or shutil.which("google-chrome"))
        context = browser.new_context(color_scheme="light", reduced_motion="reduce", service_workers="block")
        context.route("**/*", local)
        canvas = context.new_page()
        canvas.goto(ORIGIN + "index.html")
        for name, views in pages.items():
            print(name, len(views), flush=True)
            page = context.new_page()
            page.set_default_timeout(7000)
            page.goto(ORIGIN + name, wait_until="load")
            page.evaluate("document.fonts.ready")
            # Some reports fetch the data for their first frame after load.
            page.wait_for_load_state("networkidle", timeout=15000)
            for view in views:
                stem = view["stem"]
                svg = out / (stem + ".svg")
                try:
                    if view["src"]:
                        src = ((root / name).parent / view["src"]).resolve()
                        if not src.is_relative_to(root):
                            raise ValueError(src)
                        shutil.copyfile(src, svg)
                    else:
                        node = page.locator('[id="' + view["anchor"] + '"]')
                        node.evaluate("s=>s.scrollIntoView()", timeout=5000)
                        if "child" in view:
                            node = node.locator("svg").nth(view["child"])
                        if view.get("detail"):
                            node = node.evaluate_handle("""s => {
                                const detail = s.nextElementSibling.content.querySelector('svg').cloneNode(true);
                                document.body.append(detail);
                                return detail;
                            }""")
                        if not view.get("detail"):
                            node.locator("path,rect,line,text,circle,use,polygon,ellipse,polyline").first.wait_for(state="attached")
                        svg.write_text(node.evaluate(SNAPSHOT))
                    data = canvas.evaluate(RASTER, ORIGIN + "figures/" + svg.name)
                    (out / (stem + ".png")).write_bytes(base64.b64decode(data))
                except Exception as exc:
                    errors.append(stem)
                    print("ERROR", stem, str(exc)[:165], flush=True)
            page.close()
        browser.close()
    if errors:
        raise SystemExit(f"Failed to render {len(errors)} figures")
    write_index(root, entries)


if __name__ == "__main__":
    render(Path(sys.argv[1]).resolve())
