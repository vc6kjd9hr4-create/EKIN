# 微信公众号自动发布智能体

一个 Python 驱动的微信公众号自动发布工具，支持 Markdown 排版、图片上传、AI 内容生成、一键发布。

## 功能

- **Markdown → 微信文章**：自动将 Markdown 转换为微信公众号兼容的 HTML（内联样式）
- **图片处理**：自动上传本地图片到微信服务器并替换引用
- **AI 内容生成**：集成 OpenAI API，输入主题即可生成完整文章
- **草稿管理**：创建、查看、删除草稿
- **一键发布**：从草稿到发布全流程自动化
- **发布状态查询**：实时查询文章发布进度

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
# 或者
pip install -e .
```

### 2. 配置

复制 `.env.example` 为 `.env` 并填入你的配置：

```bash
cp .env.example .env
```

```env
# 必填：微信公众号配置（在公众号后台 → 开发 → 基本配置 中获取）
WECHAT_APP_ID=your_app_id
WECHAT_APP_SECRET=your_app_secret

# 可选：AI 内容生成（需要 OpenAI API Key）
OPENAI_API_KEY=your_key
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4o
```

### 3. 使用

#### 从 Markdown 文件发布

```bash
# 仅创建草稿
wechat-agent draft examples/sample_article.md --thumb cover.jpg

# 创建草稿并发布
wechat-agent publish examples/sample_article.md --thumb cover.jpg --publish
```

#### AI 生成文章

```bash
# 生成并创建草稿
wechat-agent generate "如何用 Python 提升工作效率"

# 生成并直接发布
wechat-agent generate "AI 在教育领域的应用" --style "轻松幽默" --publish

# 生成并保存 Markdown 到本地
wechat-agent generate "区块链入门" --save blockchain.md
```

#### 预览 HTML 输出

```bash
wechat-agent preview examples/sample_article.md > preview.html
```

#### 查询发布状态

```bash
wechat-agent status <publish_id>
```

## Markdown 文章格式

文章支持 front matter 元数据：

```markdown
---
title: 文章标题
author: 作者名
digest: 文章摘要（不填则自动生成）
thumb: cover.jpg
source_url: https://example.com
---

正文内容（标准 Markdown）...
```

## 项目结构

```
EKIN/
├── wechat_agent/
│   ├── __init__.py          # 包初始化
│   ├── config.py            # 配置管理
│   ├── wechat_client.py     # 微信 API 客户端
│   ├── content.py           # Markdown → HTML 转换
│   ├── agent.py             # 智能体核心逻辑
│   └── cli.py               # 命令行入口
├── templates/
│   └── article.html         # 文章 HTML 模板
├── examples/
│   └── sample_article.md    # 示例文章
├── .env.example             # 环境变量示例
├── requirements.txt         # Python 依赖
└── pyproject.toml           # 项目配置
```

## 注意事项

1. **封面图**：微信要求创建草稿时必须提供封面图（thumb_media_id），请确保使用 `--thumb` 参数或在 front matter 中指定 `thumb` 字段
2. **API 权限**：需要在微信公众平台开通「发布」和「草稿」相关 API 权限
3. **认证类型**：发布功能需要**认证服务号**，个人订阅号可能无法使用部分功能
4. **IP 白名单**：需要在公众号后台配置服务器 IP 白名单

## 许可证

MIT
