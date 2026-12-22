"""为原 PortWeaver 网站生成零秒跳转页。默认只校验，更新映射后用 --write 重新生成。"""
import argparse
import json
from html import escape
from pathlib import Path
from urllib.parse import urldefrag
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parent / "docs" / "PortWeaver"
OLD = "https://jumeisama.github.io/PortWeaver/"
NEW = "https://portshunt.luxsylva.tech/"
# 旧 sitemap 的 9 个路径逐页对应新内容。落到首页的演示或教程时带上片段，
# 让访客直达目标章节；canonical 只标识文档，避免把同一页拆成多个索引条目。
ROUTES = {
    "": ("", "PortShunt 多端口代理"),
    "en/": ("en/", "PortShunt for Windows and macOS"),
    "demo/": ("#demo", "多端口代理分流演示"),
    "en/demo/": ("en/#demo", "See how two browser profiles use separate proxy ports"),
    "guides/": ("#guide", "多端口代理快速上手"),
    "guides/browser-profile-proxy/": ("browser-proxy/", "为不同浏览器环境设置代理"),
    "guides/macos-multi-port-proxy/": ("macos/", "在 Mac 上安装和设置 PortShunt"),
    "guides/clash-multiple-nodes/": ("clash-multiple-nodes/", "同时使用多个 Clash 节点"),
    "guides/multiportproxy/": ("multiportproxy/", "从 MultiPortProxy 或 PortWeaver 迁移"),
}
# 只转发历史首页中实际存在的锚点。查询参数可能含有隐私数据，绝不拼接到目标中。
BOOKMARKS = {
    "": {"download": "download", "features": "features", "guides": "guide",
         "screenshot": "features", "one": "demo", "many": "demo", "video-title": "demo"},
    # 英文版的功能预览和分流演示各有独立章节，只有上手指南使用不同的章节名。
    "en/": {"download": "download", "features": "features", "guides": "setup",
            "screenshot": "features", "one": "demo", "many": "demo", "video-title": "demo"},
}


def render(source, target, label):
    english = source.startswith("en/")
    lang = "en" if english else "zh-CN"
    moved = "PortWeaver has moved to PortShunt" if english else "PortWeaver 已迁至 PortShunt"
    destination = NEW + target
    canonical = urldefrag(destination).url
    extra = ""
    if source == "":
        # 原官网公开的验证标记保留在旧地址，便于站长复查迁移前的搜索数据。
        extra = '    <meta name="google-site-verification" content="XPx2f8XADNTlALhEVgmMiWzHKoRJBDTTPPwJSqIns1E">\n'
    if source in BOOKMARKS:
        # 脚本只处理旧书签。没有 JS 时仍由下方的标准零秒刷新完成跨站迁移。
        # 使用 Map 查询固定目标，防止把用户输入解释为可跳转的域名或路径。
        routes = json.dumps(list(BOOKMARKS[source].items()))
        extra += f'''    <script>
      const section = new Map({routes}).get(location.hash.slice(1));
      if (section) location.replace("{canonical}#" + section);
    </script>
'''
    return f'''<!doctype html>
<html lang="{lang}">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>{moved}</title>
    <link rel="canonical" href="{canonical}">
{extra}    <meta http-equiv="refresh" content="0; url={destination}">
  </head>
  <body>
    <main>
      <h1>{moved}</h1>
      <p><a href="{destination}">{escape(label)}</a></p>
    </main>
  </body>
</html>
'''


def generate(write):
    files = {ROOT / source / "index.html": render(source, *item) for source, item in ROUTES.items()}
    # 继续提供原站已经公布的 sitemap，供旧网址的重新抓取与迁移跟踪使用。
    # 新站的 sitemap 只列新站自己的规范网址，不把两个站点混到一份清单里。
    urls = ElementTree.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for source in ROUTES:
        ElementTree.SubElement(ElementTree.SubElement(urls, "url"), "loc").text = OLD + source
    ElementTree.indent(urls)
    files[ROOT / "sitemap.xml"] = ElementTree.tostring(urls, encoding="unicode", xml_declaration=True) + "\n"
    files[ROOT.parent / ".nojekyll"] = ""
    if write:
        for file, content in files.items():
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text(content, encoding="utf-8")
    for file, content in files.items():
        if not file.is_file() or file.read_text(encoding="utf-8") != content:
            raise SystemExit(f"请先运行 python3 redirects.py --write 更新 {file}")
    if set(ROOT.rglob("*.html")) != {file for file in files if file.suffix == ".html"}:
        raise SystemExit("存在不在跳转清单内的网页，请核对旧站路径。")
    print(f"OK: {len(ROUTES)} permanent meta redirects, {sum(map(len, BOOKMARKS.values()))} bookmarks")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="更新 docs 中的静态文件")
    generate(parser.parse_args().write)
