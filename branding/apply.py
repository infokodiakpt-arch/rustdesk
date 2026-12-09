"""Embeds server, key, app name and (optional) icons for one brand.

Brand id comes from env BRAND_ID; settings from branding/brands.json.
Optional images in branding/<id>/: icon.png (square, >=256px), logo.png (max 300x60 shown).
"""
import json, os, re, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bid = os.environ["BRAND_ID"]
brand = json.load(open(os.path.join(ROOT, "branding", "brands.json")))[bid]


def sub(path, pattern, repl, count=1):
    p = os.path.join(ROOT, path)
    s = open(p, encoding="utf-8").read()
    n, k = re.subn(pattern, repl, s, count=count)
    if k == 0:
        sys.exit(f"pattern not found in {path}: {pattern}")
    open(p, "w", encoding="utf-8").write(n)
    print(f"patched {path}")


cfg = "libs/hbb_common/src/config.rs"
q = lambda v: v.replace("\\", "\\\\").replace('"', '\\"')
sub(cfg, r'pub const RENDEZVOUS_SERVERS: &\[&str\] = &\[[^\]]*\];',
    lambda m: f'pub const RENDEZVOUS_SERVERS: &[&str] = &["{q(brand["server"])}"];')
sub(cfg, r'pub const RS_PUB_KEY: &str = "[^"]*";',
    lambda m: f'pub const RS_PUB_KEY: &str = "{q(brand["key"])}";')
sub(cfg, r'pub static ref APP_NAME: RwLock<String> = RwLock::new\("RustDesk"\.to_owned\(\)\);',
    lambda m: f'pub static ref APP_NAME: RwLock<String> = RwLock::new("{q(brand["name"])}".to_owned());')
sub("flutter/windows/runner/Runner.rc", r'"RustDesk Remote Desktop"',
    lambda m: f'"{q(brand["name"])}"')

d = os.path.join(ROOT, "branding", bid)
icon = os.path.join(d, "icon.png")
if os.path.exists(icon):
    from PIL import Image
    im = Image.open(icon).convert("RGBA")
    side = max(im.size)
    sq = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    sq.paste(im, ((side - im.width) // 2, (side - im.height) // 2))
    sizes = [(s, s) for s in (16, 24, 32, 48, 64, 128, 256)]
    for ico in ("res/icon.ico", "res/tray-icon.ico", "flutter/windows/runner/resources/app_icon.ico"):
        sq.save(os.path.join(ROOT, ico), sizes=sizes)
        print(f"icon -> {ico}")
    sq.resize((256, 256), Image.LANCZOS).save(os.path.join(ROOT, "res/icon.png"))
    sq.resize((256, 256), Image.LANCZOS).save(os.path.join(ROOT, "flutter/assets/icon.png"))
else:
    print("no icon.png for brand, keeping default icons")
logo = os.path.join(d, "logo.png")
if os.path.exists(logo):
    shutil.copy(logo, os.path.join(ROOT, "flutter/assets/logo.png"))
    print("logo -> flutter/assets/logo.png")

if os.environ.get("GITHUB_ENV"):
    with open(os.environ["GITHUB_ENV"], "a") as f:
        f.write(f"BRAND_NAME={brand['name']}\n")
