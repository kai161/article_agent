from __future__ import annotations

import base64
import json
import os
import re
import time
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from .models import ImagePlan


class ImageGenerator(Protocol):
    def generate(self, plan: ImagePlan) -> ImagePlan:
        """Generate or resolve one image plan."""


@dataclass(frozen=True)
class PlanningOnlyImageGenerator:
    """不调用外部服务，只保留图片生产计划。"""

    def generate(self, plan: ImagePlan) -> ImagePlan:
        return plan


@dataclass(frozen=True)
class OpenAIImageGenerator:
    """OpenAI Images API 绘图 Provider。"""

    api_key: str
    output_dir: Path
    model: str = "gpt-image-1"
    size: str = "1024x1024"
    quality: str = "medium"
    timeout_seconds: float = 60.0
    endpoint: str = "https://api.openai.com/v1/images/generations"

    def generate(self, plan: ImagePlan) -> ImagePlan:
        if plan.kind == "risk_anchor_screenshot":
            return self._keep_screenshot_plan(plan)

        payload = {
            "model": self.model,
            "prompt": plan.prompt,
            "size": self.size,
            "quality": self.quality,
            "n": 1,
        }
        request = urllib.request.Request(
            self.endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "User-Agent": "article-agent-apollo/1.0",
            },
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=self.timeout_seconds) as response:
            data = json.loads(response.read().decode("utf-8"))

        image = (data.get("data") or [{}])[0]
        b64_json = image.get("b64_json")
        if not b64_json:
            url = image.get("url")
            if url:
                return _copy_plan(plan, asset_url=str(url), metadata={"provider": "openai", "model": self.model})
            raise RuntimeError("OpenAI image response did not include b64_json or url")

        self.output_dir.mkdir(parents=True, exist_ok=True)
        output_path = self.output_dir / f"{int(time.time())}-{_slug(plan.anchor)}.png"
        output_path.write_bytes(base64.b64decode(b64_json))
        return _copy_plan(
            plan,
            asset_path=str(output_path),
            metadata={"provider": "openai", "model": self.model, "size": self.size, "quality": self.quality},
        )

    def _keep_screenshot_plan(self, plan: ImagePlan) -> ImagePlan:
        metadata = dict(plan.metadata)
        metadata.update({"provider": "manual_or_browser_screenshot", "note": "真实热榜截图需由浏览器截图服务接入"})
        return _copy_plan(plan, metadata=metadata)


def build_image_generator(mode: str, output_dir: str | None = None) -> ImageGenerator:
    if mode == "plan":
        return PlanningOnlyImageGenerator()
    if mode == "openai":
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY is required when image mode is openai")
        return OpenAIImageGenerator(api_key=api_key, output_dir=Path(output_dir or "outputs/apollo/images"))
    raise ValueError(f"unknown image generator mode: {mode}")


def _copy_plan(
    plan: ImagePlan,
    *,
    asset_path: str | None = None,
    asset_url: str | None = None,
    metadata: dict[str, str] | None = None,
) -> ImagePlan:
    return ImagePlan(
        anchor=plan.anchor,
        kind=plan.kind,
        prompt=plan.prompt,
        source=plan.source,
        asset_path=asset_path if asset_path is not None else plan.asset_path,
        asset_url=asset_url if asset_url is not None else plan.asset_url,
        metadata=metadata if metadata is not None else plan.metadata,
    )


def _slug(value: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", value).strip("-").lower()
    return slug or "image"
