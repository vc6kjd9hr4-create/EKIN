"""命令行入口

提供以下子命令：
- publish: 从 Markdown 文件发布文章
- generate: AI 生成文章并发布
- draft: 仅创建草稿
- status: 查询发布状态
"""

import logging
import sys

import click

from .agent import WeChatPublishAgent
from .config import load_config

LOG_FORMAT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"


def _setup_logging(verbose: bool) -> None:
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(level=level, format=LOG_FORMAT, stream=sys.stderr)


def _get_agent(env_file: str | None) -> WeChatPublishAgent:
    config = load_config(env_file)
    return WeChatPublishAgent(config)


@click.group()
@click.option("--env", "env_file", default=None, help=".env 配置文件路径")
@click.option("-v", "--verbose", is_flag=True, help="显示详细日志")
@click.pass_context
def main(ctx: click.Context, env_file: str | None, verbose: bool) -> None:
    """微信公众号自动发布智能体 🤖

    支持从 Markdown 文件发布、AI 生成文章、管理草稿等功能。
    """
    _setup_logging(verbose)
    ctx.ensure_object(dict)
    ctx.obj["env_file"] = env_file


@main.command()
@click.argument("file", type=click.Path(exists=True))
@click.option("--thumb", default=None, help="封面图路径")
@click.option("--publish", "auto_publish", is_flag=True, help="创建草稿后自动发布")
@click.pass_context
def publish(ctx: click.Context, file: str, thumb: str | None, auto_publish: bool) -> None:
    """从 Markdown 文件发布文章

    FILE: Markdown 文件路径

    示例:

        wechat-agent publish article.md --thumb cover.jpg --publish
    """
    agent = _get_agent(ctx.obj["env_file"])
    result = agent.publish_markdown_file(file, thumb_path=thumb, auto_publish=auto_publish)
    click.echo(f"\n{'='*50}")
    click.echo(f"结果: {result.message}")
    if result.draft_media_id:
        click.echo(f"草稿 ID: {result.draft_media_id}")
    if result.publish_id:
        click.echo(f"发布 ID: {result.publish_id}")
    click.echo(f"{'='*50}")


@main.command()
@click.argument("topic")
@click.option("--style", default="专业、易读", help="写作风格 (默认: 专业、易读)")
@click.option("--thumb", default=None, help="封面图路径")
@click.option("--publish", "auto_publish", is_flag=True, help="创建草稿后自动发布")
@click.option("--save", default=None, help="将生成的 Markdown 保存到文件")
@click.pass_context
def generate(
    ctx: click.Context,
    topic: str,
    style: str,
    thumb: str | None,
    auto_publish: bool,
    save: str | None,
) -> None:
    """AI 生成文章并发布

    TOPIC: 文章主题

    示例:

        wechat-agent generate "AI 如何改变教育" --style "轻松幽默" --publish

        wechat-agent generate "Python 入门指南" --save output.md
    """
    agent = _get_agent(ctx.obj["env_file"])

    # 生成文章
    click.echo(f"正在生成文章，主题: 「{topic}」...")
    md_text = agent.generate_article(topic, style)

    # 保存到文件
    if save:
        from pathlib import Path
        Path(save).write_text(md_text, encoding="utf-8")
        click.echo(f"文章已保存到: {save}")

    # 发布
    result = agent.publish_markdown(md_text, thumb_path=thumb, auto_publish=auto_publish)
    click.echo(f"\n{'='*50}")
    click.echo(f"结果: {result.message}")
    if result.draft_media_id:
        click.echo(f"草稿 ID: {result.draft_media_id}")
    if result.publish_id:
        click.echo(f"发布 ID: {result.publish_id}")
    click.echo(f"{'='*50}")


@main.command()
@click.argument("file", type=click.Path(exists=True))
@click.option("--thumb", default=None, help="封面图路径")
@click.pass_context
def draft(ctx: click.Context, file: str, thumb: str | None) -> None:
    """仅创建草稿（不发布）

    FILE: Markdown 文件路径

    示例:

        wechat-agent draft article.md --thumb cover.jpg
    """
    agent = _get_agent(ctx.obj["env_file"])
    result = agent.publish_markdown_file(file, thumb_path=thumb, auto_publish=False)
    click.echo(f"\n{'='*50}")
    click.echo(f"结果: {result.message}")
    click.echo(f"草稿 ID: {result.draft_media_id}")
    click.echo(f"{'='*50}")
    click.echo("\n提示: 可以在公众号后台「草稿箱」中查看和编辑草稿。")


@main.command()
@click.argument("publish_id")
@click.pass_context
def status(ctx: click.Context, publish_id: str) -> None:
    """查询发布状态

    PUBLISH_ID: 发布任务 ID

    示例:

        wechat-agent status 1234567890
    """
    agent = _get_agent(ctx.obj["env_file"])
    data = agent.client.get_publish_status(publish_id)

    status_map = {
        0: "发布成功 ✅",
        1: "发布中 ⏳",
        2: "发布失败 - 原创审核不通过 ❌",
        3: "发布失败 - 常规审核不通过 ❌",
        4: "发布失败 - 平台审核不通过 ❌",
    }

    ps = data.get("publish_status", -1)
    click.echo(f"\n发布状态: {status_map.get(ps, f'未知状态 ({ps})')}")

    if ps == 0 and "article_detail" in data:
        detail = data["article_detail"]
        if "item" in detail:
            for i, item in enumerate(detail["item"]):
                click.echo(f"  文章 {i+1}: {item.get('article_url', 'N/A')}")


@main.command()
@click.argument("file", type=click.Path(exists=True))
@click.pass_context
def preview(ctx: click.Context, file: str) -> None:
    """预览 Markdown 转换后的 HTML（不上传）

    FILE: Markdown 文件路径

    示例:

        wechat-agent preview article.md > preview.html
    """
    from pathlib import Path
    from .content import prepare_article

    md_text = Path(file).read_text(encoding="utf-8")
    metadata, html = prepare_article(md_text)

    click.echo(f"<!-- 标题: {metadata.get('title', '未命名')} -->")
    click.echo(f"<!-- 作者: {metadata.get('author', '')} -->")
    click.echo(f"<!-- 摘要: {metadata.get('digest', '')} -->")
    click.echo(html)


if __name__ == "__main__":
    main()
