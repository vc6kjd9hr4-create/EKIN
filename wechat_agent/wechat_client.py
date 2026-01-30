"""微信公众号 API 客户端

封装微信公众平台（MP）的核心 API，包括：
- access_token 获取与自动刷新
- 素材上传（图片、缩略图）
- 草稿箱管理
- 发布管理
"""

import logging
import mimetypes
import time
from pathlib import Path
from typing import Any

import requests

from .config import WeChatConfig

logger = logging.getLogger(__name__)


class WeChatAPIError(Exception):
    """微信 API 错误"""

    def __init__(self, errcode: int, errmsg: str):
        self.errcode = errcode
        self.errmsg = errmsg
        super().__init__(f"微信 API 错误 [{errcode}]: {errmsg}")


class WeChatClient:
    """微信公众号 API 客户端"""

    def __init__(self, config: WeChatConfig):
        self.config = config
        self._access_token: str = ""
        self._token_expires_at: float = 0
        self._session = requests.Session()
        self._session.headers.update({"Accept": "application/json"})

    @property
    def access_token(self) -> str:
        """获取 access_token，过期时自动刷新"""
        if not self._access_token or time.time() >= self._token_expires_at:
            self._refresh_token()
        return self._access_token

    def _refresh_token(self) -> None:
        """从微信服务器获取新的 access_token"""
        self.config.validate()
        url = f"{self.config.base_url}/token"
        params = {
            "grant_type": "client_credential",
            "appid": self.config.app_id,
            "secret": self.config.app_secret,
        }
        data = self._get(url, params=params, use_token=False)
        self._access_token = data["access_token"]
        # 提前 5 分钟刷新，避免边界过期
        self._token_expires_at = time.time() + data.get("expires_in", 7200) - 300
        logger.info("access_token 已刷新，有效期至 %s 秒后", data.get("expires_in", 7200))

    def _get(self, url: str, params: dict | None = None, use_token: bool = True) -> dict:
        """发送 GET 请求"""
        params = params or {}
        if use_token:
            params["access_token"] = self.access_token
        resp = self._session.get(url, params=params, timeout=30)
        resp.raise_for_status()
        return self._check_response(resp.json())

    def _post_json(self, url: str, body: dict, params: dict | None = None) -> dict:
        """发送 JSON POST 请求"""
        params = params or {}
        params["access_token"] = self.access_token
        resp = self._session.post(url, json=body, params=params, timeout=30)
        resp.raise_for_status()
        return self._check_response(resp.json())

    def _post_file(
        self, url: str, file_path: Path, field: str = "media", params: dict | None = None
    ) -> dict:
        """上传文件"""
        params = params or {}
        params["access_token"] = self.access_token
        mime_type = mimetypes.guess_type(str(file_path))[0] or "application/octet-stream"
        with open(file_path, "rb") as f:
            files = {field: (file_path.name, f, mime_type)}
            resp = self._session.post(url, files=files, params=params, timeout=60)
        resp.raise_for_status()
        return self._check_response(resp.json())

    @staticmethod
    def _check_response(data: dict) -> dict:
        """检查 API 响应是否包含错误"""
        errcode = data.get("errcode", 0)
        if errcode != 0:
            raise WeChatAPIError(errcode, data.get("errmsg", "未知错误"))
        return data

    # ---- 素材管理 ----

    def upload_image(self, image_path: str | Path) -> str:
        """上传图片到微信服务器（用于文章正文内的图片）

        Returns:
            图片的 URL（可在文章 HTML 中引用）
        """
        image_path = Path(image_path)
        if not image_path.exists():
            raise FileNotFoundError(f"图片文件不存在: {image_path}")

        url = f"{self.config.base_url}/media/uploadimg"
        data = self._post_file(url, image_path)
        image_url = data["url"]
        logger.info("图片已上传: %s -> %s", image_path.name, image_url)
        return image_url

    def upload_thumb(self, image_path: str | Path) -> str:
        """上传封面图（缩略图）作为永久素材

        Returns:
            素材的 media_id
        """
        image_path = Path(image_path)
        if not image_path.exists():
            raise FileNotFoundError(f"封面图文件不存在: {image_path}")

        url = f"{self.config.base_url}/material/add_material"
        data = self._post_file(url, image_path, params={"type": "image"})
        media_id = data["media_id"]
        logger.info("封面图已上传: %s -> media_id=%s", image_path.name, media_id)
        return media_id

    # ---- 草稿箱 ----

    def add_draft(self, articles: list[dict[str, Any]]) -> str:
        """新建草稿

        Args:
            articles: 文章列表，每篇文章为一个 dict，包含:
                - title: 标题
                - content: HTML 内容
                - thumb_media_id: 封面图 media_id
                - author: 作者（可选）
                - digest: 摘要（可选）
                - content_source_url: 原文链接（可选）
                - need_open_comment: 是否打开评论 0/1（可选）

        Returns:
            草稿的 media_id
        """
        url = f"{self.config.base_url}/draft/add"
        body = {"articles": articles}
        data = self._post_json(url, body)
        media_id = data["media_id"]
        logger.info("草稿已创建: media_id=%s，共 %d 篇文章", media_id, len(articles))
        return media_id

    def get_draft(self, media_id: str) -> dict:
        """获取草稿内容"""
        url = f"{self.config.base_url}/draft/get"
        return self._post_json(url, {"media_id": media_id})

    def delete_draft(self, media_id: str) -> dict:
        """删除草稿"""
        url = f"{self.config.base_url}/draft/delete"
        return self._post_json(url, {"media_id": media_id})

    # ---- 发布 ----

    def publish(self, media_id: str) -> str:
        """发布草稿

        Args:
            media_id: 草稿的 media_id

        Returns:
            发布任务 ID (publish_id)
        """
        url = f"{self.config.base_url}/freepublish/submit"
        data = self._post_json(url, {"media_id": media_id})
        publish_id = data.get("publish_id", "")
        logger.info("发布任务已提交: publish_id=%s", publish_id)
        return publish_id

    def get_publish_status(self, publish_id: str) -> dict:
        """查询发布状态

        Returns:
            包含 publish_status 的字典:
            - 0: 发布成功
            - 1: 发布中
            - 2-4: 发布失败（各种原因）
        """
        url = f"{self.config.base_url}/freepublish/get"
        return self._post_json(url, {"publish_id": publish_id})

    def wait_publish(self, publish_id: str, timeout: int = 120, interval: int = 5) -> dict:
        """等待发布完成

        Args:
            publish_id: 发布任务 ID
            timeout: 最长等待时间（秒）
            interval: 轮询间隔（秒）

        Returns:
            最终的发布状态
        """
        start = time.time()
        while time.time() - start < timeout:
            status = self.get_publish_status(publish_id)
            publish_status = status.get("publish_status", -1)
            if publish_status == 0:
                logger.info("发布成功!")
                return status
            if publish_status not in (1,):
                logger.error("发布失败，状态码: %s", publish_status)
                return status
            logger.info("发布中，等待 %d 秒后重试...", interval)
            time.sleep(interval)
        logger.warning("等待发布超时 (%d 秒)", timeout)
        return {"publish_status": -1, "msg": "等待超时"}
