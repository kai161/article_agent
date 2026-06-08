from __future__ import annotations

from .models import EconomicsModel, HotTopic, TopicAnalysis


MODEL_LIBRARY = (
    EconomicsModel("信号传递模型", "信息经济学", ("高考", "志愿", "专业", "学历", "职场"), "人会用学校、专业、证书向市场发送能力信号。"),
    EconomicsModel("机会成本", "微观经济学", ("选择", "志愿", "消费", "时间", "转行"), "选择一个选项时，真正付出的成本是放弃的最好替代项。"),
    EconomicsModel("稀缺性溢价", "微观经济学", ("门票", "限量", "明星", "房", "排队"), "资源越稀缺，愿意支付的人越多，价格越容易脱离成本。"),
    EconomicsModel("沉没成本", "行为经济学", ("追星", "婚恋", "买课", "亏", "坚持"), "已经花出去的钱和时间会绑架后续判断。"),
    EconomicsModel("预算约束", "消费经济学", ("消费", "省钱", "反向消费", "降级", "年轻人"), "收入和现金流决定了消费选择的边界。"),
    EconomicsModel("身份消费", "行为经济学", ("明星", "奢侈", "门票", "品牌", "圈层"), "消费不只买功能，也在买身份、归属和社交展示。"),
)


class EconomicsAnalyzer:
    """逻辑极客：为热点匹配不重复的经济学解释。"""

    def __init__(self, library: tuple[EconomicsModel, ...] = MODEL_LIBRARY) -> None:
        self.library = library

    def analyze(self, topic: HotTopic, used_models: set[str] | None = None, limit: int = 2) -> TopicAnalysis:
        used_models = used_models or set()
        ranked = sorted(
            (model for model in self.library if model.name not in used_models),
            key=lambda model: self._score(topic, model),
            reverse=True,
        )
        selected = tuple(ranked[:limit])
        if len(selected) < limit:
            selected = tuple(ranked)
        return TopicAnalysis(
            topic=topic,
            models=selected,
            background=self._background(topic),
            angle=self._angle(topic, selected),
        )

    def _score(self, topic: HotTopic, model: EconomicsModel) -> int:
        text = f"{topic.title} {topic.reason} {' '.join(topic.tags)}"
        return sum(3 for keyword in model.keywords if keyword in text) + len(set(topic.tags).intersection(model.keywords))

    def _background(self, topic: HotTopic) -> str:
        return f"{topic.title} 正在 {topic.source} 热榜发酵，热度约 {topic.heat}。它适合从“人怎么在压力下花钱和做选择”切入。"

    def _angle(self, topic: HotTopic, models: tuple[EconomicsModel, ...]) -> str:
        names = "、".join(model.name for model in models)
        return f"把 {topic.title} 拆成 {names}：表面是吃瓜，背后是利益、稀缺和选择成本。"
