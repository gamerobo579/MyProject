import subprocess, os, sys
from PIL import Image

ROOT = "/home/nurkatleta/Hackathons/MyProject"
PAGES = f"{ROOT}/src/pages"
OUT = f"{ROOT}/designs"

JOBS = [
    ("01_homepage.html", "01_homepage.png", 4600, "#F5F7FA"),
    ("02_property_search.html", "02_property_search.png", 3600, "#F5F7FA"),
    ("03_search_results.html", "03_search_results.png", 3400, "#F5F7FA"),
    ("04_interactive_map.html", "04_interactive_map.png", 986, None),
    ("05_property_details.html", "05_property_details.png", 5200, "#F5F7FA"),
    ("06_property_comparison.html", "06_property_comparison.png", 2600, "#F5F7FA"),
    ("07_authentication.html", "07_authentication.png", 1120, None),
    ("08_favorites.html", "08_favorites.png", 2600, "#F5F7FA"),
]

def render(page, png, height, trim_bg):
    raw = f"/tmp/raw_{png}"
    cmd = ["chromium", "--headless=new", "--no-sandbox", "--disable-gpu",
           "--hide-scrollbars", "--force-device-scale-factor=2",
           "--allow-file-access-from-files", "--disable-lcd-text",
           f"--window-size=1440,{height}", "--virtual-time-budget=8000",
           f"--screenshot={raw}", f"file://{PAGES}/{page}"]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=200)
    if not os.path.exists(raw):
        print("FAIL", page, r.stderr[-400:]); return False
    im = Image.open(raw).convert("RGB")
    w, h = im.size
    if trim_bg:
        bg = tuple(int(trim_bg[i:i+2], 16) for i in (1, 3, 5))
        px = im.load(); bottom = h
        while bottom > 10:
            if any(px[x, bottom-1] != bg for x in range(0, w, 31)):
                break
            bottom -= 1
        im = im.crop((0, 0, w, min(h, bottom + 1)))
    im.save(f"{OUT}/{png}", optimize=True)
    print(f"{png}: {im.size[0]}x{im.size[1]}  {os.path.getsize(f'{OUT}/{png}')//1024} KB")
    return True

if __name__ == "__main__":
    only = sys.argv[1:] or None
    for page, png, h, bg in JOBS:
        if only and png not in only: continue
        render(page, png, h, bg)