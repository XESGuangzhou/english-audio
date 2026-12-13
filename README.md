# 英语启蒙 · 快乐听（广州学而思配套音频网站）

轻量化纯静态少儿英语音频网站，共包含 **22 个专属音频独立页面**（10 节核心课程 + 12 个主题词汇）与 1 个总目录页，适配微信内置浏览器、iPhone Safari 与安卓手机浏览器。

## 在线访问

- **总目录首页**：`https://xesguangzhou.github.io/english-audio/`
- **单音频专属页**：`https://xesguangzhou.github.io/english-audio/p/<slug>.html`

## 脚本说明

- `python scripts/build_site.py`：复制 22 个 MP3 音频并重新生成全部 22 个专属页面、`index.html` 和 `catalog.json`。
- `python scripts/generate_qrcodes.py`：读取 `catalog.json`，批量生成带学而思问号商标的高清二维码至桌面 `音频二维码` 文件夹（文件名与原音频完全一致）。
