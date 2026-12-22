# GitHub Pages · 旧网址跳转

本仓库仅维护历史网页链接。

## [PortWeaver 旧网址](https://jumeisama.github.io/PortWeaver/)

旧官网现指向 [PortShunt 官网](https://portshunt.luxsylva.tech/)。[Windows 和 macOS 下载](https://portshunt.luxsylva.tech/#download) · [配置迁移说明](https://portshunt.luxsylva.tech/multiportproxy/) · [GitHub 仓库](https://github.com/JumeiSama/PortShunt)

## 维护旧链接

GitHub Pages 发布 `main` 分支的 `docs/`，旧网址全部位于 `docs/PortWeaver/`。每个旧页面都通过零秒 HTML 刷新跳转，另有规范链接和手动入口。普通访问无需 JavaScript。旧首页的下载、功能和教程书签在启用脚本时可直接定位新章节。

更新 `redirects.py` 的路径表后，执行 `python3 redirects.py --write`，再执行 `python3 redirects.py` 核对发布内容。请保留旧网址，并在调整新站路径时同步检查这些跳转。
