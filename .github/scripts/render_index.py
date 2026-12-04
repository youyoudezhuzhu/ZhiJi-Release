#!/usr/bin/env python3
"""Render docs/downloads/index.html from the release update-manifest.json."""
import html
import json
import sys
from string import Template

manifest = json.load(open(sys.argv[1], encoding="utf-8"))
size_mb = int(sys.argv[2]) / (1024.0 * 1024.0)
output = sys.argv[3]

version = manifest.get("version_name", "")
code = int(manifest.get("version_code") or 0)
published = manifest.get("published_at", "")


def esc(text):
    return html.escape(text or "", quote=True)


def render_notes(raw):
    """Very small markdown subset: '## ' headings, '- ' bullets, plain paragraphs."""
    parts = []
    in_list = False

    def close_list():
        nonlocal in_list
        if in_list:
            parts.append("</ul>")
            in_list = False

    for line in (raw or "").splitlines():
        line = line.rstrip()
        if not line.strip():
            close_list()
            continue
        if line.startswith("## "):
            close_list()
            title = line[3:].strip()
            if version and version in title:
                continue
            parts.append("<h3>%s</h3>" % esc(title))
        elif line.startswith("- "):
            if not in_list:
                parts.append("<ul>")
                in_list = True
            parts.append("<li>%s</li>" % esc(line[2:].strip()))
        else:
            close_list()
            text = line.strip()
            if text in ("本次更新：", "本次更新:"):
                continue
            parts.append("<p>%s</p>" % esc(text))
    close_list()
    return "\n".join(parts)


page = Template("""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#f7f3e8">
<meta name="description" content="下载织记·自然 Android 版：本地优先的手作材料记录应用。">
<title>下载织记 · 自然</title>
<link rel="icon" href="../app-icon.png">
<style>
:root {
  color-scheme: light;
  --paper: #f7f3e8;
  --cream: #fbf8ef;
  --ink: #22302a;
  --pine: #24402f;
  --sage: #dce5d6;
  --gold: #e7d6a8;
  --muted: #5d665c;
  --line: #2230261f;
}
* { box-sizing: border-box; }
body {
  margin: 0; background: var(--paper); color: var(--ink);
  font: 16px/1.65 "PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif;
  -webkit-font-smoothing: antialiased;
}
a { color: inherit; text-decoration: none; }
.wrap { width: min(calc(100% - 40px), 720px); margin-inline: auto; }
header { padding: 22px 0 6px; }
.head-row { display: flex; align-items: center; justify-content: space-between; gap: 12px; }
.brand { display: inline-flex; align-items: center; gap: 10px; font-weight: 700; font-size: 1.04rem; }
.brand img { width: 34px; height: 34px; border-radius: 9px; box-shadow: 0 2px 6px #1b2f232e; }
.back { color: var(--muted); font-size: .88rem; padding: 8px 12px; border-radius: 99px; border: 1px solid var(--line); background: var(--cream); transition: background .2s; }
.back:hover { background: #fffbee; }
main { padding: 10px 0 54px; }
.hero { text-align: center; padding: 22px 0 4px; }
.eyebrow { letter-spacing: .16em; font-size: .72rem; font-weight: 700; color: #6d7a68; }
h1 { margin: 10px 0 0; font-family: "Songti SC","Noto Serif CJK SC","SimSun",serif; font-size: clamp(2rem, 6vw, 2.7rem); font-weight: 600; letter-spacing: -.03em; }
.lead { margin: 10px auto 0; max-width: 30em; color: var(--muted); font-size: .95rem; }
.version-card {
  margin-top: 24px; padding: 26px 24px 22px; text-align: center;
  background: var(--cream); border: 1px solid var(--line); border-radius: 24px;
  box-shadow: 0 18px 40px #1b2f2312, inset 0 1px 0 #ffffff;
}
.chips { display: flex; flex-wrap: wrap; justify-content: center; gap: 8px; }
.chip {
  display: inline-flex; align-items: center; gap: 6px; padding: 5px 12px; border-radius: 99px;
  background: #eef0e4; color: #3c5136; font-size: .8rem; font-weight: 650;
}
.chip.gold { background: #f3e9c9; color: #6d5824; }
.download {
  display: flex; align-items: center; justify-content: center; gap: 10px;
  margin-top: 20px; min-height: 52px; border-radius: 99px; padding: 0 24px;
  background: var(--pine); color: #fdfaf1; font-weight: 650; font-size: 1.02rem;
  box-shadow: 0 8px 22px #1b2f2333; transition: background .25s, transform .25s, box-shadow .25s;
}
.download:hover { background: #31523f; transform: translateY(-1px); box-shadow: 0 12px 26px #1b2f2340; }
.download:active { transform: none; }
.download svg { width: 19px; height: 19px; flex: none; }
.meta { margin-top: 12px; color: var(--muted); font-size: .8rem; }
.hint { margin: 14px auto 0; max-width: 34em; color: var(--muted); font-size: .82rem; }
.hint b { color: var(--ink); }
.steps { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-top: 18px; text-align: left; }
.step { background: #f6f2e4; border: 1px solid var(--line); border-radius: 16px; padding: 14px 15px; font-size: .8rem; color: var(--muted); }
.step b { display: block; margin-bottom: 4px; color: var(--pine); font-size: .9rem; }
.step i { display: inline-flex; align-items: center; justify-content: center; width: 20px; height: 20px; margin-right: 6px; border-radius: 50%; background: var(--sage); color: var(--pine); font-style: normal; font-size: .7rem; font-weight: 700; }
.card {
  margin-top: 16px; padding: 22px 24px; background: var(--cream);
  border: 1px solid var(--line); border-radius: 20px; box-shadow: 0 12px 30px #1b2f230e;
}
.card h2 { margin: 0 0 12px; font-family: "Songti SC","Noto Serif CJK SC","SimSun",serif; font-size: 1.18rem; font-weight: 600; letter-spacing: -.01em; }
.notes { font-size: .9rem; color: #3d4a3f; }
.notes ul { list-style: none; margin: 0 0 10px; padding: 0; }
.notes li { position: relative; padding-left: 18px; margin: 0 0 7px; }
.notes li::before { content: ""; position: absolute; left: 2px; top: .66em; width: 6px; height: 6px; border-radius: 50%; background: #7a9169; }
.notes li:last-child { margin-bottom: 0; }
.notes p { margin: 0 0 10px; }
.notes > :last-child { margin-bottom: 0; }
.notes h3 { margin: 16px 0 8px; font-size: .95rem; }
.notes h3:first-child { margin-top: 0; }
details { margin-top: 16px; background: var(--cream); border: 1px solid var(--line); border-radius: 20px; padding: 0 24px; }
summary { cursor: pointer; padding: 18px 0; font-weight: 650; font-size: .92rem; color: var(--pine); }
summary::marker { color: #7a9169; }
.verify { padding-bottom: 20px; font-size: .8rem; color: var(--muted); }
.verify dt { margin-top: 12px; font-weight: 650; color: var(--ink); }
.verify dt:first-child { margin-top: 0; }
.verify dd { margin: 3px 0 0; }
.verify code { display: block; padding: 8px 10px; border-radius: 9px; background: #f0ecdf; color: #4a5648; font-size: .72rem; word-break: break-all; line-height: 1.5; }
.verify .note { margin-top: 14px; }
.verify a { text-decoration: underline; text-underline-offset: 2px; }
footer { padding: 26px 0 40px; border-top: 1px solid var(--line); color: var(--muted); font-size: .78rem; }
.foot-links { display: flex; flex-wrap: wrap; gap: 6px 16px; margin-bottom: 8px; }
.foot-links a { color: #4a5648; }
.foot-links a:hover { color: var(--pine); text-decoration: underline; text-underline-offset: 2px; }
@media (max-width: 560px) {
  .steps { grid-template-columns: 1fr; }
  .version-card { padding: 22px 18px 20px; }
  .card, details { padding-left: 18px; padding-right: 18px; }
}
</style>
</head>
<body>
<header>
  <div class="wrap head-row">
    <a class="brand" href="../"><img src="../app-icon.png" alt="">织记·自然</a>
    <a class="back" href="../">返回官网</a>
  </div>
</header>
<main class="wrap">
  <section class="hero">
    <div class="eyebrow">ANDROID · 稳定版</div>
    <h1>下载织记 · 自然</h1>
    <p class="lead">本地优先的手作记录应用。布料、纸样、物品、作品与拼布设计，都留在自己的手机里。</p>
  </section>

  <section class="version-card" aria-label="最新版本">
    <div class="chips">
      <span class="chip">最新版 v$version</span>
      <span class="chip">versionCode $code</span>
      <span class="chip gold">$size MB</span>
    </div>
    <a class="download" href="$download_url">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v12"/><path d="m7 10 5 5 5-5"/><path d="M4 19h16"/></svg>
      下载 APK（$size MB）
    </a>
    <p class="meta">原签名发布 · 发布于 $date</p>
    <p class="hint">直接覆盖安装即可，<b>原有数据保留</b>；升级前建议先做一次完整备份。</p>
    <div class="steps">
      <div class="step"><b><i>1</i>下载 APK</b>用手机浏览器打开本页，下载安装包。</div>
      <div class="step"><b><i>2</i>允许安装</b>首次安装需允许浏览器安装未知应用。</div>
      <div class="step"><b><i>3</i>覆盖升级</b>直接安装新版本，签名一致，数据不动。</div>
    </div>
  </section>

  <section class="card">
    <h2>本次更新</h2>
    <div class="notes">
$notes
    </div>
  </section>

  <details>
    <summary>校验与来源</summary>
    <dl class="verify">
      <dt>SHA-256</dt>
      <dd><code>$sha</code></dd>
      <dt>签名证书 SHA-256</dt>
      <dd><code>$signer</code></dd>
      <dt>源码提交</dt>
      <dd><code>$commit</code></dd>
      <dt>发布时间</dt>
      <dd>$published</dd>
      <dt>更新清单</dt>
      <dd><a href="../dl/stable.json">dl/stable.json</a></dd>
    </dl>
    <p class="verify note">App 下载后会校验 SHA-256 与 APK 签名；签名证书应与已安装版本一致，不一致时系统会拒绝覆盖安装。所有文件通过 HTTPS 分发。</p>
  </details>
</main>
<footer>
  <div class="wrap">
    <div class="foot-links">
      <a href="../">官网首页</a>
      <a href="../dl/stable.json">稳定版更新清单</a>
      <a href="../testing/">测试版下载</a>
      <a href="https://github.com/youyoudezhuzhu/ZhiJi-Release/releases">GitHub Releases</a>
    </div>
    <p>织记 · 自然 —— 本地优先的手作记录应用。业务数据不上传，无需注册。</p>
  </div>
</footer>
</body>
</html>
""")

notes_html = render_notes(manifest.get("notes", ""))
body = page.substitute(
    version=esc(version),
    download_url=esc(
        manifest["apk_url"]
        if manifest.get("apk_url", "").startswith(
            "https://gitee.com/youyoudezhuzhu/zhiji-release/releases/download/"
        )
        else "../dl/latest.apk"
    ),
    code=code,
    size="%.1f" % size_mb,
    date=esc((published[:10]) or ""),
    notes=notes_html,
    sha=esc(manifest.get("sha256", "")),
    signer=esc(manifest.get("signer_sha256", "")),
    commit=esc(manifest.get("source_commit", "")),
    published=esc(published),
)
with open(output, "w", encoding="utf-8") as handle:
    handle.write(body)
print("rendered", output)
