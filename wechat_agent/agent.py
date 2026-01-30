"""智能体核心模块

编排整个发布流程：
1. 读取/生成内容
2. 转换为微信文章 HTML
3. 上传素材（图片、封面）
4. 创建草稿
5. 发布文章
"""

import logging
from dataclasses import dataclass
from pathlib import Path

from .config import AppConfig
from .content import prepare_article
from .wechat_client import WeChatClient

logger = logging.getLogger(__name__)


@dataclass
class PublishResult:
    """发布结果"""
    draft_media_id: str = ""
    publish_id: str = ""
    publish_status: int = -1
    message: str = ""

    @property
    def success(self) -> bool:
        return self.publish_status == 0


class WeChatPublishAgent:
    """微信公众号自动发布智能体"""

    def __init__(self, config: AppConfig):
        self.config = config
        self.client = WeChatClient(config.wechat)
        self._ai_client = None

    @property
    def ai_client(self):
        """懒加载 OpenAI 客户端"""
        if self._ai_client is None and self.config.openai.enabled:
            from openai import OpenAI
            self._ai_client = OpenAI(
                api_key=self.config.openai.api_key,
                base_url=self.config.openai.base_url,
            )
        return self._ai_client

    # ---- AI 内容生成 ----

    def generate_article(self, topic: str, style: str = "专业、易读") -> str:
        """使用 AI 生成一篇公众号文章

        Args:
            topic: 文章主题
            style: 写作风格描述

        Returns:
            Markdown 格式的文章内容（含 front matter）
        """
        if not self.ai_client:
            raise RuntimeError(
                "AI 内容生成需要配置 OPENAI_API_KEY。"
                "请在 .env 文件中设置或使用 --file 参数直接提供 Markdown 文件。"
            )

        system_prompt = (
            "你是一位资深的微信公众号写手。请根据给定主题撰写一篇高质量的公众号文章。\n\n"
            "要求：\n"
            "1. 使用 Markdown 格式\n"
            "2. 文章开头使用 front matter 格式包含 title、author、digest 字段\n"
            "3. 标题吸引人，内容有深度\n"
            "4. 适当使用小标题、列表、引用等排版元素\n"
            "5. 文章长度 800-1500 字\n"
            f"6. 写作风格：{style}\n\n"
            "front matter 示例：\n"
            "---\n"
            "title: 文章标题\n"
            "author: EKIN\n"
            "digest: 一句话摘要\n"
            "---\n"
        )

        response = self.ai_client.chat.completions.create(
            model=self.config.openai.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"请以「{topic}」为主题撰写文章。"},
            ],
            temperature=0.7,
            max_tokens=4096,
        )

        content = response.choices[0].message.content
        logger.info("AI 文章已生成，主题: %s", topic)
        return content

    def generate_digest(self, content: str) -> str:
        """使用 AI 为文章生成摘要"""
        if not self.ai_client:
            # 没有 AI 时用前 64 字符
            plain = content.replace("#", "").replace("*", "").strip()
            return plain[:64]

        response = self.ai_client.chat.completions.create(
            model=self.config.openai.model,
            messages=[
                {"role": "system", "content": "请用一句话（不超过 120 字）总结以下文章的核心内容，作为公众号文章的摘要。只输出摘要本身。"},
                {"role": "user", "content": content},
            ],
            temperature=0.3,
            max_tokens=256,
        )

        return response.choices[0].message.content.strip()

    # ---- 发布流程 ----

    def publish_markdown_file(
        self,
        file_path: str | Path,
        thumb_path: str | Path | None = None,
        auto_publish: bool = False,
    ) -> PublishResult:
        """从 Markdown 文件发布文章

        Args:
            file_path: Markdown 文件路径
            thumb_path: 封面图路径（可选，也可在 front matter 中通过 thumb 指定）
            auto_publish: 是否自动发布（False 则仅创建草稿）

        Returns:
            PublishResult
        """
        file_path = Path(file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"文件不存在: {file_path}")

        md_text = file_path.read_text(encoding="utf-8")
        return self.publish_markdown(
            md_text,
            base_dir=file_path.parent,
            thumb_path=thumb_path,
            auto_publish=auto_publish,
        )

    def publish_markdown(
        self,
        md_text: str,
        base_dir: Path | None = None,
        thumb_path: str | Path | None = None,
        auto_publish: bool = False,
    ) -> PublishResult:
        """从 Markdown 文本发布文章

        Args:
            md_text: Markdown 格式文章（含 front matter）
            base_dir: 本地图片基准目录
            thumb_path: 封面图路径
            auto_publish: 是否自动发布

        Returns:
            PublishResult
        """
        result = PublishResult()

        # 1. 解析内容并转换 HTML
        logger.info("正在处理文章内容...")
        metadata, html_content = prepare_article(
            md_text,
            base_dir=base_dir,
            upload_fn=self.client.upload_image if base_dir else None,
        )

        title = metadata.get("title", "未命名文章")
        author = metadata.get("author", "")
        digest = metadata.get("digest", "")

        # 如果没有摘要，尝试 AI 生成
        if not digest:
            _, raw_content = md_text.split("---", 2)[1:] if "---" in md_text else ("", md_text)
            digest = self.generate_digest(raw_content if isinstance(raw_content, str) else md_text)

        # 2. 处理封面图
        thumb_media_id = ""
        effective_thumb = thumb_path or metadata.get("thumb")
        if effective_thumb:
            effective_thumb = Path(effective_thumb)
            if base_dir and not effective_thumb.is_absolute():
                effective_thumb = base_dir / effective_thumb
            if effective_thumb.exists():
                logger.info("正在上传封面图: %s", effective_thumb)
                thumb_media_id = self.client.upload_thumb(effective_thumb)
            else:
                logger.warning("封面图不存在: %s", effective_thumb)

        if not thumb_media_id:
            logger.warning("未提供封面图，草稿创建可能失败（微信要求必须有封面图）")

        # 3. 创建草稿
        article_data = {
            "title": title,
            "content": html_content,
            "thumb_media_id": thumb_media_id,
        }
        if author:
            article_data["author"] = author
        if digest:
            article_data["digest"] = digest
        source_url = metadata.get("source_url", "")
        if source_url:
            article_data["content_source_url"] = source_url

        logger.info("正在创建草稿: 「%s」", title)
        result.draft_media_id = self.client.add_draft([article_data])
        result.message = f"草稿已创建: 「{title}」(media_id: {result.draft_media_id})"
        logger.info(result.message)

        # 4. 发布（可选）
        if auto_publish:
            logger.info("正在提交发布...")
            result.publish_id = self.client.publish(result.draft_media_id)
            status = self.client.wait_publish(result.publish_id)
            result.publish_status = status.get("publish_status", -1)
            if result.success:
                result.message = f"文章「{title}」发布成功!"
            else:
                result.message = f"文章「{title}」发布状态: {result.publish_status}"
            logger.info(result.message)

        return result

    def publish_topic(
        self,
        topic: str,
        style: str = "专业、易读",
        thumb_path: str | Path | None = None,
        auto_publish: bool = False,
    ) -> PublishResult:
        """AI 生成文章并发布

        Args:
            topic: 文章主题
            style: 写作风格
            thumb_path: 封面图路径
            auto_publish: 是否自动发布

        Returns:
            PublishResult
        """
        logger.info("正在 AI 生成文章，主题: 「%s」", topic)
        md_text = self.generate_article(topic, style)
        logger.info("文章已生成，开始发布流程...")
        return self.publish_markdown(
            md_text,
            thumb_path=thumb_path,
            auto_publish=auto_publish,
        )
