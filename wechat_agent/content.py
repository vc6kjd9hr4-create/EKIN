"""内容处理模块

将 Markdown 内容转换为适合微信公众号文章的 HTML，并处理图片上传。
"""

import logging
import re
from pathlib import Path

import markdown

logger = logging.getLogger(__name__)

# 微信文章的内联样式（微信不支持 <style> 标签，需要内联）
STYLES = {
    "h1": "font-size: 22px; font-weight: bold; color: #1a1a1a; margin: 24px 0 12px; border-bottom: 1px solid #eee; padding-bottom: 8px;",
    "h2": "font-size: 20px; font-weight: bold; color: #1a1a1a; margin: 20px 0 10px;",
    "h3": "font-size: 18px; font-weight: bold; color: #1a1a1a; margin: 16px 0 8px;",
    "p": "margin: 12px 0; line-height: 1.8; color: #333;",
    "blockquote": "margin: 12px 0; padding: 10px 15px; background: #f7f7f7; border-left: 4px solid #07c160; color: #666; font-size: 15px;",
    "code_inline": "background: #f4f4f4; color: #c7254e; padding: 2px 6px; border-radius: 3px; font-size: 14px; font-family: Consolas, 'Courier New', monospace;",
    "pre": "background: #2d2d2d; color: #f8f8f2; padding: 16px; border-radius: 6px; overflow-x: auto; font-size: 14px; line-height: 1.5; font-family: Consolas, 'Courier New', monospace; margin: 12px 0;",
    "img": "max-width: 100%; height: auto; border-radius: 4px; margin: 12px 0; display: block;",
    "ul": "margin: 12px 0; padding-left: 24px; color: #333;",
    "ol": "margin: 12px 0; padding-left: 24px; color: #333;",
    "li": "margin: 4px 0; line-height: 1.8;",
    "a": "color: #576b95; text-decoration: none;",
    "strong": "color: #1a1a1a; font-weight: bold;",
    "hr": "border: none; border-top: 1px solid #eee; margin: 20px 0;",
    "table": "width: 100%; border-collapse: collapse; margin: 12px 0; font-size: 15px;",
    "th": "border: 1px solid #ddd; padding: 8px 12px; background: #f5f5f5; text-align: left; font-weight: bold;",
    "td": "border: 1px solid #ddd; padding: 8px 12px;",
}


def _load_template() -> str:
    """加载文章 HTML 模板"""
    template_path = Path(__file__).parent.parent / "templates" / "article.html"
    if template_path.exists():
        return template_path.read_text(encoding="utf-8")
    return "<section>{{content}}</section>"


def _apply_inline_styles(html: str) -> str:
    """将内联样式注入到 HTML 标签中

    微信公众号编辑器不支持 <style> 标签和外部 CSS，
    所以必须将样式写成内联 style 属性。
    """
    # 处理标题
    for tag in ("h1", "h2", "h3"):
        html = re.sub(
            rf"<{tag}>(.*?)</{tag}>",
            rf'<{tag} style="{STYLES[tag]}">\1</{tag}>',
            html,
            flags=re.DOTALL,
        )

    # 段落
    html = re.sub(
        r"<p>(.*?)</p>",
        rf'<p style="{STYLES["p"]}">\1</p>',
        html,
        flags=re.DOTALL,
    )

    # 引用块
    html = re.sub(
        r"<blockquote>(.*?)</blockquote>",
        rf'<blockquote style="{STYLES["blockquote"]}">\1</blockquote>',
        html,
        flags=re.DOTALL,
    )

    # 代码块 <pre><code>
    html = re.sub(
        r"<pre><code[^>]*>(.*?)</code></pre>",
        rf'<pre style="{STYLES["pre"]}"><code>\1</code></pre>',
        html,
        flags=re.DOTALL,
    )

    # 内联代码
    html = re.sub(
        r"<code>(.*?)</code>",
        rf'<code style="{STYLES["code_inline"]}">\1</code>',
        html,
        flags=re.DOTALL,
    )

    # 图片
    html = re.sub(
        r'<img ([^>]*)/>',
        rf'<img \1 style="{STYLES["img"]}"/>',
        html,
    )
    html = re.sub(
        r'<img ([^>]*)>',
        rf'<img \1 style="{STYLES["img"]}">',
        html,
    )

    # 列表
    html = re.sub(r"<ul>", f'<ul style="{STYLES["ul"]}">', html)
    html = re.sub(r"<ol>", f'<ol style="{STYLES["ol"]}">', html)
    html = re.sub(r"<li>", f'<li style="{STYLES["li"]}">', html)

    # 链接
    html = re.sub(
        r"<a ",
        f'<a style="{STYLES["a"]}" ',
        html,
    )

    # 粗体
    html = re.sub(
        r"<strong>(.*?)</strong>",
        rf'<strong style="{STYLES["strong"]}">\1</strong>',
        html,
        flags=re.DOTALL,
    )

    # 分割线
    html = re.sub(r"<hr\s*/?>", f'<hr style="{STYLES["hr"]}"/>', html)

    # 表格
    html = re.sub(r"<table>", f'<table style="{STYLES["table"]}">', html)
    html = re.sub(r"<th>", f'<th style="{STYLES["th"]}">', html)
    html = re.sub(r"<td>", f'<td style="{STYLES["td"]}">', html)

    return html


def parse_front_matter(text: str) -> tuple[dict[str, str], str]:
    """解析文章开头的元数据（简易 front matter）

    支持格式:
    ```
    ---
    title: 文章标题
    author: 作者名
    digest: 文章摘要
    thumb: /path/to/cover.jpg
    source_url: https://example.com
    ---

    正文内容...
    ```

    Returns:
        (元数据字典, 正文内容)
    """
    metadata: dict[str, str] = {}
    content = text

    match = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", text, re.DOTALL)
    if match:
        front_matter = match.group(1)
        content = match.group(2)
        for line in front_matter.strip().splitlines():
            if ":" in line:
                key, _, value = line.partition(":")
                metadata[key.strip()] = value.strip()

    return metadata, content


def markdown_to_wechat_html(md_content: str) -> str:
    """将 Markdown 转换为微信公众号兼容的 HTML

    Args:
        md_content: Markdown 格式的文章内容（不含 front matter）

    Returns:
        带内联样式的 HTML 字符串
    """
    # Markdown → HTML
    extensions = ["tables", "fenced_code", "codehilite", "nl2br", "sane_lists"]
    html = markdown.markdown(md_content, extensions=extensions)

    # 注入内联样式
    html = _apply_inline_styles(html)

    # 包裹模板
    template = _load_template()
    html = template.replace("{{content}}", html)

    return html


def process_local_images(
    html: str,
    base_dir: Path,
    upload_fn: callable,
) -> str:
    """查找 HTML 中的本地图片路径，上传后替换为微信图片 URL

    Args:
        html: 待处理的 HTML
        base_dir: 本地图片的基准目录
        upload_fn: 上传函数，接收 Path 返回 URL 字符串

    Returns:
        替换后的 HTML
    """
    def replace_src(match: re.Match) -> str:
        src = match.group(1)
        # 跳过已是网络地址的图片
        if src.startswith(("http://", "https://")):
            return match.group(0)
        # 解析本地路径
        img_path = base_dir / src
        if not img_path.exists():
            logger.warning("本地图片不存在，跳过: %s", img_path)
            return match.group(0)
        try:
            new_url = upload_fn(img_path)
            logger.info("图片已替换: %s -> %s", src, new_url)
            return match.group(0).replace(src, new_url)
        except Exception as e:
            logger.error("图片上传失败 %s: %s", src, e)
            return match.group(0)

    return re.sub(r'src=["\']([^"\']+)["\']', replace_src, html)


def prepare_article(
    md_text: str,
    base_dir: Path | None = None,
    upload_fn: callable | None = None,
) -> tuple[dict[str, str], str]:
    """处理完整的文章：解析元数据 + 转换 HTML + 处理图片

    Args:
        md_text: 完整的 Markdown 文本（含 front matter）
        base_dir: 本地图片基准目录（可选）
        upload_fn: 图片上传函数（可选）

    Returns:
        (metadata, html_content)
    """
    metadata, content = parse_front_matter(md_text)
    html = markdown_to_wechat_html(content)

    if base_dir and upload_fn:
        html = process_local_images(html, base_dir, upload_fn)

    return metadata, html
