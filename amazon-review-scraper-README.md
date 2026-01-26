# Amazon Review Scraper - Web Scraper Sitemap

适用于 Web Scraper Chrome Extension 的亚马逊中差评抓取脚本。

## 抓取流程

```
搜索结果页 → 产品详情页 → 全部评论页 → 中差评过滤 → 翻页抓取
```

## 使用方法

### 1. 安装 Web Scraper 扩展

从 Chrome Web Store 安装 [Web Scraper](https://chrome.google.com/webstore/detail/web-scraper-free-web-scra/jnhgnonknehpejjnehehllkliplmbmhn) 扩展。

### 2. 导入 Sitemap

1. 打开 Chrome DevTools (F12)
2. 切换到 "Web Scraper" 标签
3. 点击 "Create new sitemap" → "Import Sitemap"
4. 复制 `amazon-review-scraper-sitemap.json` 的内容并粘贴
5. 点击 "Import Sitemap"

### 3. 修改起始 URL

在导入后，修改 `startUrl` 为你需要抓取的搜索关键词：

```
https://www.amazon.com/s?k=YOUR_KEYWORD&page=[1-3]
```

- 将 `YOUR_KEYWORD` 替换为实际搜索词（URL编码格式）
- `[1-3]` 表示抓取搜索结果的第1到3页，可调整范围

**不同站点示例：**
- 美国站: `https://www.amazon.com/s?k=wireless+earbuds&page=[1-5]`
- 日本站: `https://www.amazon.co.jp/s?k=ワイヤレスイヤホン&page=[1-3]`
- 英国站: `https://www.amazon.co.uk/s?k=bluetooth+speaker&page=[1-3]`

### 4. 运行抓取

1. 点击 "Sitemap amazon_review_scraper" → "Scrape"
2. 设置请求间隔（建议 2000-5000ms 避免被封）
3. 点击 "Start Scraping"

### 5. 导出数据

抓取完成后：
1. 点击 "Sitemap amazon_review_scraper" → "Export data as CSV"
2. 下载 CSV 文件

## 抓取字段说明

| 字段 | 说明 |
|------|------|
| `product_title` | 产品标题 |
| `product_asin` | 产品 ASIN 编码 |
| `product_price` | 产品价格 |
| `product_rating` | 产品总评分 |
| `total_reviews_count` | 总评论数 |
| `reviewer_name` | 评论者名称 |
| `review_star` | 评论星级 (1-3星) |
| `review_title` | 评论标题 |
| `review_date` | 评论日期 |
| `review_verified` | 是否验证购买 |
| `review_content` | 评论内容 |
| `review_helpful_count` | 有帮助投票数 |
| `review_images` | 评论图片链接 |

## 中差评过滤说明

脚本通过以下方式过滤中差评（1-3星）：

1. 在全部评论页面，自动点击 "Critical reviews" 筛选链接
2. 该筛选会显示所有 1-3 星评论
3. 支持翻页抓取所有中差评

## 注意事项

### 反爬虫处理

- **请求间隔**: 设置 2000-5000ms 的延迟
- **抓取数量**: 建议分批次抓取，避免一次抓取过多
- **使用代理**: 如果被封 IP，考虑使用代理服务
- **登录状态**: 某些评论可能需要登录才能查看完整内容

### 选择器更新

亚马逊页面结构可能会更新，如果抓取失败，请检查并更新选择器：

1. 打开目标页面
2. 使用 DevTools 检查元素
3. 更新对应的 CSS 选择器

### 常见问题

**Q: 抓取到的数据为空？**
- 检查网络连接
- 增加延迟时间
- 验证选择器是否匹配当前页面结构

**Q: 部分字段缺失？**
- 某些产品可能没有评论或评分
- 检查选择器是否正确

**Q: 被亚马逊阻止访问？**
- 增加请求间隔
- 清除 Cookie 并重试
- 使用代理或 VPN

## 自定义修改

### 抓取所有评论（不仅是中差评）

删除 `critical_reviews_filter` 选择器，并修改 `review_pagination` 和 `review_item` 的 `parentSelectors`：

```json
{
  "id": "review_pagination",
  "parentSelectors": ["all_reviews_link"],
  ...
}
```

### 调整翻页数量

修改 `review_pagination` 的 `delay` 值和添加额外的分页选择器。

### 抓取特定星级

修改 `critical_reviews_filter` 的 selector：
- 1星: `a[href*='filterByStar=one_star']`
- 2星: `a[href*='filterByStar=two_star']`
- 3星: `a[href*='filterByStar=three_star']`
- 4星: `a[href*='filterByStar=four_star']`
- 5星: `a[href*='filterByStar=five_star']`

## 免责声明

此脚本仅供学习和研究目的。使用时请遵守：
- 亚马逊的服务条款
- 当地法律法规
- 合理使用原则

请勿用于商业用途或任何可能损害亚马逊或其用户利益的行为。
