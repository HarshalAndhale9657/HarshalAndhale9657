# -*- coding: utf-8 -*-
"""
Renders a 1280x640 social-preview image for each flagship repo, from the same
card data as the profile (WORK in _render.py), in the same design system.

    python assets/_social.py <out_dir>

Writes <out_dir>/<repo>.svg and, if Chrome is found, <out_dir>/<repo>.png.
Upload each PNG in the repo's Settings -> General -> Social preview.
"""
import os, subprocess, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _design import Canvas, measure, f, ATLAS  # noqa: E402
from _render import WORK  # noqa: E402

W, H = 1280, 640
USER = "HarshalAndhale9657"
REPO = {"aegis": "AEGIS", "prism": "P.R.I.S.M", "axiom": "Axiom", "codequest": "CodeQuest-AI",
        "incidentforge": "IncidentForge", "secondbrain": "SecondBrain"}
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"


def cap(face, size):
    return ATLAS[face]["cap"] * size / 1000.0


def social(p, theme="dark"):
    cv = Canvas(W, H, theme, "%s — %s" % (p["name"], p["desc"]))
    t = cv.t
    cv.defs += [
        '<pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse">'
        '<circle cx="1.5" cy="1.5" r="1.2" fill="%s"/></pattern>' % t["line2"],
        '<radialGradient id="dm" cx=".85" cy=".2" r=".55"><stop offset="0" stop-color="#fff"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>',
        '<mask id="m"><rect width="%d" height="%d" fill="url(#dm)"/></mask>' % (W, H),
        '<radialGradient id="glow" cx=".85" cy=".15" r=".6"><stop offset="0" stop-color="%s" '
        'stop-opacity="%s"/><stop offset="1" stop-color="%s" stop-opacity="0"/></radialGradient>'
        % (t["accent"], t["glow_op"], t["accent"]),
    ]
    cv.rect(0, 0, W, H, 0, "bg")
    cv.add('<rect width="%d" height="%d" fill="url(#glow)"/>' % (W, H))
    cv.add('<rect width="%d" height="%d" fill="url(#dots)" mask="url(#m)" opacity="%s"/>'
           % (W, H, t["grid_op"]))
    cv.rect(0, 0, W, 4, 0, "accent")

    X = 80
    x = X
    x += cv.text(x, 112, "HARSHAL ANDHALE", "mono-md", 19, "accent", track=2.4)
    x += cv.text(x, 112, "   /   ", "mono", 19, "line2")
    cv.text(x, 112, p["cat"], "mono", 19, "text3", track=2, upper=True)
    if p.get("live"):
        lw = measure("LIVE DEMO", "mono-md", 17, 1.8)
        pw = lw + 52
        px = W - X - pw
        cv.rect(px, 86, pw, 38, 19, "none", "live", 1.4, ' opacity=".6"')
        cv.circle(px + 21, 105, 5, "live")
        cv.text(px + 36, 105 + cap("mono-md", 17) / 2, "LIVE DEMO", "mono-md", 17, "live", track=1.8)

    cv.text(X - 4, 262, p["name"], "serif", 116, "text")
    cv.para(X, 336, p["desc"], "sans", 31, maxw=W - 2 * X - 40, lh=45, fill="text2", max_lines=3)
    cv.text(X, 520, p["proof"], "mono-md", 23, "accent", track=.3)
    cv.hline(X, W - X, 552, "line2")
    stack, sep = list(p["stack"]), "  ·  "
    url = "github.com/%s/%s" % (USER, REPO[p["key"]])
    room = W - 2 * X - measure(url, "mono", 19) - 40
    while measure(sep.join(stack), "mono", 21) > room:
        stack.pop()
    cv.text(X, 596, sep.join(stack), "mono", 21, "text3")
    cv.text(W - X, 596, url, "mono", 19, "text3", anchor="end")
    return cv


def to_png(svg_path, png_path):
    html = os.path.join(tempfile.gettempdir(), "social-%s.html" % os.getpid())
    with open(html, "w", encoding="utf-8") as fh:
        fh.write('<html><body style="margin:0;background:#000"><img src="file:///%s" '
                 'width="%d" height="%d" style="display:block"></body></html>'
                 % (os.path.abspath(svg_path).replace("\\", "/"), W, H))
    prof = os.path.join(tempfile.gettempdir(), "chrome-social-profile")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    "--user-data-dir=" + prof, "--window-size=%d,%d" % (W, H),
                    "--virtual-time-budget=3000", "--screenshot=" + os.path.abspath(png_path),
                    "file:///" + html.replace("\\", "/")], check=True, capture_output=True)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "social"
    os.makedirs(out, exist_ok=True)
    for p in WORK:
        svg = os.path.join(out, REPO[p["key"]] + ".svg")
        with open(svg, "w", encoding="utf-8") as fh:
            fh.write(social(p).render())
        if os.path.exists(CHROME):
            png = svg[:-4] + ".png"
            to_png(svg, png)
            print("wrote", png, "%.0f KB" % (os.path.getsize(png) / 1024))
