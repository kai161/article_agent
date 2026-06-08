from __future__ import annotations

import json
import re
import urllib.parse
import urllib.request
from dataclasses import dataclass
from typing import Protocol

from .defaults import DEFAULT_TOPICS
from .models import HotTopic


class HotTopicProvider(Protocol):
    def fetch(self) -> list[HotTopic]:
        """Fetch hot topics from one or more sources."""


@dataclass(frozen=True)
class DemoHotTopicProvider:
    def fetch(self) -> list[HotTopic]:
        return list(DEFAULT_TOPICS)


@dataclass(frozen=True)
class CenguiguiHotlistProvider:
    """分平台热榜 Provider，支持 weibo / douyin / baidu。"""

    sources: tuple[str, ...] = ("weibo", "douyin", "baidu")
    base_url: str = "https://api-v2.cenguigui.cn/api/juhe/hotlist.php"
    timeout_seconds: float = 8.0

    def fetch(self) -> list[HotTopic]:
        topics: list[HotTopic] = []
        for source in self.sources:
            url = f"{self.base_url}?{urllib.parse.urlencode({'type': source})}"
            payload = _get_json(url, self.timeout_seconds)
            rows = payload.get("data", []) if isinstance(payload, dict) else []
            topics.extend(_normalize_rows(rows, source))
        return topics


@dataclass(frozen=True)
class VvhanHotlistProvider:
    """聚合热榜 Provider，一次拉取全量再筛微博、抖音、百度。"""

    url: str = "https://api.vvhan.com/api/hotlist/all"
    timeout_seconds: float = 8.0

    def fetch(self) -> list[HotTopic]:
        payload = _get_json(self.url, self.timeout_seconds)
        data = payload.get("data", []) if isinstance(payload, dict) else []
        topics: list[HotTopic] = []
        for block in data:
            if not isinstance(block, dict):
                continue
            source = _source_name(str(block.get("name") or block.get("title") or block.get("type") or "unknown"))
            if source not in {"weibo", "douyin", "baidu"}:
                continue
            rows = block.get("data") or block.get("list") or block.get("items") or []
            topics.extend(_normalize_rows(rows, source))
        return topics


@dataclass(frozen=True)
class CompositeHotTopicProvider:
    """按顺序尝试多个真实 Provider；全部失败时可退回 demo。"""

    providers: tuple[HotTopicProvider, ...]
    fallback: HotTopicProvider | None = None

    def fetch(self) -> list[HotTopic]:
        errors: list[str] = []
        for provider in self.providers:
            try:
                topics = provider.fetch()
            except Exception as exc:  # pragma: no cover - network failures vary by runtime
                errors.append(f"{provider.__class__.__name__}: {exc}")
                continue
            if topics:
                return topics
        if self.fallback is not None:
            return self.fallback.fetch()
        raise RuntimeError("; ".join(errors) or "no hot topic provider returned data")


def build_hot_provider(mode: str) -> HotTopicProvider:
    if mode == "demo":
        return DemoHotTopicProvider()
    if mode == "cenguigui":
        return CenguiguiHotlistProvider()
    if mode == "vvhan":
        return VvhanHotlistProvider()
    if mode == "live":
        return CompositeHotTopicProvider((CenguiguiHotlistProvider(), VvhanHotlistProvider()))
    if mode == "auto":
        return CompositeHotTopicProvider((CenguiguiHotlistProvider(), VvhanHotlistProvider()), fallback=DemoHotTopicProvider())
    raise ValueError(f"unknown hot provider mode: {mode}")


def _get_json(url: str, timeout_seconds: float) -> dict:
    request = urllib.request.Request(url, headers={"User-Agent": "article-agent-apollo/1.0"})
    with urllib.request.urlopen(request, timeout=timeout_seconds) as response:
        charset = response.headers.get_content_charset() or "utf-8"
        return json.loads(response.read().decode(charset))


def _normalize_rows(rows: object, source: str) -> list[HotTopic]:
    if not isinstance(rows, list):
        return []
    topics: list[HotTopic] = []
    for index, row in enumerate(rows, start=1):
        if not isinstance(row, dict):
            continue
        title = str(row.get("title") or row.get("name") or row.get("word") or row.get("hot_word") or "").strip()
        if not title:
            continue
        rank = _to_int(row.get("index") or row.get("rank") or row.get("ranktop") or row.get("sequence"), index)
        hot = _parse_heat(row.get("hot") or row.get("hotnum") or row.get("score") or row.get("heat") or 0)
        reason = f"{source} 实时热榜第 {rank} 位"
        url = row.get("url") or row.get("link") or row.get("mobilUrl")
        topics.append(HotTopic(title=title, source=source, rank=rank, heat=hot, reason=reason, tags=_guess_tags(title), url=str(url) if url else None))
    return topics


def _source_name(raw: str) -> str:
    if "微博" in raw or raw.lower() == "weibo":
        return "weibo"
    if "抖音" in raw or raw.lower() == "douyin":
        return "douyin"
    if "百度" in raw or raw.lower() == "baidu":
        return "baidu"
    return raw.lower()


def _parse_heat(value: object) -> int:
    text = str(value).strip()
    if not text:
        return 0
    factor = 1
    if "亿" in text:
        factor = 100_000_000
    elif "万" in text:
        factor = 10_000
    match = re.search(r"\d+(?:\.\d+)?", text.replace(",", ""))
    return int(float(match.group()) * factor) if match else 0


def _to_int(value: object, default: int) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _guess_tags(topic: str) -> tuple[str, ...]:
    mapping = {
        "志愿": "教育",
        "高考": "教育",
        "门票": "金钱",
        "明星": "明星",
        "消费": "消费",
        "裁员": "职场",
        "彩礼": "婚恋",
        "房": "房产",
        "工资": "职场",
        "月薪": "职场",
        "价格": "金钱",
        "买": "金钱",
        "卖": "金钱",
        "成本": "金钱",
    }
    tags = tuple({tag for keyword, tag in mapping.items() if keyword in topic})
    return tags or ("热点",)
