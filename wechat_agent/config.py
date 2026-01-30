"""配置管理模块"""

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv


@dataclass
class WeChatConfig:
    """微信公众号 API 配置"""
    app_id: str = ""
    app_secret: str = ""
    base_url: str = "https://api.weixin.qq.com/cgi-bin"

    def validate(self) -> None:
        if not self.app_id or not self.app_secret:
            raise ValueError(
                "缺少微信公众号配置。请在 .env 文件中设置 WECHAT_APP_ID 和 WECHAT_APP_SECRET"
            )


@dataclass
class OpenAIConfig:
    """OpenAI API 配置（用于内容生成）"""
    api_key: str = ""
    base_url: str = "https://api.openai.com/v1"
    model: str = "gpt-4o"

    @property
    def enabled(self) -> bool:
        return bool(self.api_key)


@dataclass
class AppConfig:
    """应用总配置"""
    wechat: WeChatConfig = field(default_factory=WeChatConfig)
    openai: OpenAIConfig = field(default_factory=OpenAIConfig)


def load_config(env_path: str | Path | None = None) -> AppConfig:
    """从环境变量加载配置"""
    if env_path:
        load_dotenv(env_path)
    else:
        load_dotenv()

    return AppConfig(
        wechat=WeChatConfig(
            app_id=os.getenv("WECHAT_APP_ID", ""),
            app_secret=os.getenv("WECHAT_APP_SECRET", ""),
        ),
        openai=OpenAIConfig(
            api_key=os.getenv("OPENAI_API_KEY", ""),
            base_url=os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"),
            model=os.getenv("OPENAI_MODEL", "gpt-4o"),
        ),
    )
