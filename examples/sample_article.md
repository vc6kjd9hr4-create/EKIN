---
title: 5 分钟搞定微信公众号自动发布
author: EKIN
digest: 告别手动排版！用 Python 智能体一键发布公众号文章
---

## 前言

每次发公众号都要手动排版、复制粘贴，是不是觉得很麻烦？

今天给大家介绍一个 **微信公众号自动发布智能体**，只需要写好 Markdown，一行命令就能自动排版并发布到公众号。

## 它能做什么？

这个智能体支持以下功能：

- **Markdown 自动排版**：将 Markdown 转换为微信兼容的精美 HTML
- **图片自动上传**：本地图片自动上传到微信服务器
- **AI 内容生成**：给一个主题，AI 帮你写好整篇文章
- **一键发布**：从草稿创建到发布，全自动完成

## 快速上手

### 第一步：安装

```bash
pip install -e .
```

### 第二步：配置

在项目根目录创建 `.env` 文件：

```
WECHAT_APP_ID=你的AppID
WECHAT_APP_SECRET=你的AppSecret
```

### 第三步：发布

```bash
# 从 Markdown 文件创建草稿
wechat-agent draft article.md --thumb cover.jpg

# 直接发布
wechat-agent publish article.md --thumb cover.jpg --publish

# AI 生成并发布
wechat-agent generate "Python 入门指南" --publish
```

## 技术亮点

> 微信公众号编辑器不支持外部 CSS，所有样式必须以内联形式写入 HTML。本工具自动处理了这一痛点。

文章内的代码块也会被美化处理，方便技术类公众号使用。

## 总结

有了这个工具，发公众号文章的效率可以提升数倍。

**下一步计划：**

1. 支持定时发布
2. 支持多图文消息
3. 支持从 Notion / 飞书同步内容

---

*欢迎关注我们，获取更多效率工具推荐！*
