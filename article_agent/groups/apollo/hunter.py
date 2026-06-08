from __future__ import annotations

from .defaults import DEFAULT_TOPICS
from .hot_providers import DemoHotTopicProvider, HotTopicProvider
from .models import HotTopic


class HotTopicHunter:
    """流量猎手：抓取和筛选适合经济学解剖的热点。"""

    RISK_TAGS = {"政治", "政策", "社会", "负面", "暴力", "灾害", "事故", "犯罪", "高危"}
    MONEY_GAME_TAGS = {"教育", "选择", "明星", "金钱", "消费", "职场", "婚恋", "房产"}
    MONEY_GAME_KEYWORDS = ("钱", "天价", "裁员", "志愿", "消费", "门票", "专业", "工资", "月薪", "价格", "房", "车", "卖", "买", "招人", "成本")

    def __init__(self, provider: HotTopicProvider | None = None) -> None:
        self.provider = provider or DemoHotTopicProvider()

    def collect(self, topics: list[str] | None = None) -> list[HotTopic]:
        if not topics:
            return self.provider.fetch()
        return [
            HotTopic(title=topic, source="manual", rank=index + 1, heat=500000 - index * 10000, reason="用户输入热点", tags=self._guess_tags(topic))
            for index, topic in enumerate(topics)
        ]

    def shortlist(self, topics: list[HotTopic], limit: int = 3) -> list[HotTopic]:
        safe_topics = [topic for topic in topics if not self._is_risky(topic)]
        candidates = [topic for topic in safe_topics if self._economic_signal(topic) > 0] or safe_topics
        candidates.sort(key=self._score, reverse=True)
        return candidates[:limit]

    def _is_risky(self, topic: HotTopic) -> bool:
        text = f"{topic.title} {topic.reason} {' '.join(topic.tags)}"
        return any(tag in text for tag in self.RISK_TAGS)

    def _score(self, topic: HotTopic) -> int:
        tag_bonus = sum(120000 for tag in topic.tags if tag in self.MONEY_GAME_TAGS)
        text_bonus = self._economic_signal(topic) * 80000
        return topic.heat + tag_bonus + text_bonus - topic.rank * 1000

    def _economic_signal(self, topic: HotTopic) -> int:
        text = f"{topic.title} {topic.reason} {' '.join(topic.tags)}"
        tag_signal = sum(1 for tag in topic.tags if tag in self.MONEY_GAME_TAGS)
        text_signal = sum(1 for keyword in self.MONEY_GAME_KEYWORDS if keyword in text)
        return tag_signal + text_signal

    def _guess_tags(self, topic: str) -> tuple[str, ...]:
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
        return tags or ("生活",)
