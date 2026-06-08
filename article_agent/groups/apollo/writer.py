from __future__ import annotations

from .models import ArticleDraft, ImagePlan, TopicAnalysis


PERSONAS = (
    "毒舌吐槽型",
    "佛系吃瓜型",
    "硬核数据型",
)


class HumanizedWriter:
    """吃瓜真人类：把经济学分析改写成有真人口吻的文章。"""

    BLOCKED_TERMS = ("底层逻辑", "算力", "赋能", "闭环", "抓手", "范式")

    def write(self, analysis: TopicAnalysis, day_index: int = 0) -> ArticleDraft:
        persona = PERSONAS[day_index % len(PERSONAS)]
        model_a = analysis.models[0]
        model_b = analysis.models[1] if len(analysis.models) > 1 else analysis.models[0]
        body = f"""今天这个瓜，表面看是 {analysis.topic.title}，其实很适合拿来算一笔账。

先别急着站队。你把它当成一个市场，就会发现大家吵的不是情绪，是资源怎么分。

[插入图片A]

第一层是 {model_a.name}。{model_a.explanation} 放到这个话题里，就是很多人以为自己在做“喜欢不喜欢”的判断，实际是在给未来的别人看：我是谁，我值不值这个价。

第二层是 {model_b.name}。{model_b.explanation} 所以最扎心的不是你花了多少钱，而是你为了这个选择，顺手放弃了什么。

[插入图片B]

我最想吐槽的一点是：很多热点看起来像道德辩论，最后都会变成一张账单。谁承担成本，谁拿走收益，谁把风险包装成故事，这才是真正值得盯的地方。

所以这事别只看热闹。热闹是一层皮，皮下面全是价格、信号和人性的小算盘。"""
        cleaned, removed = self._remove_ai_terms(body)
        return ArticleDraft(
            title=f"{analysis.topic.title} 背后的经济账",
            persona=persona,
            body=cleaned,
            image_prompts=self._image_prompts(analysis),
            blocked_terms_removed=removed,
        )

    def _image_prompts(self, analysis: TopicAnalysis) -> tuple[ImagePlan, ...]:
        models = "和".join(model.name for model in analysis.models)
        return (
            ImagePlan(
                anchor="[插入图片A]",
                kind="risk_anchor_screenshot",
                source=analysis.topic.source,
                prompt=f"截取 {analysis.topic.source} 热榜中 {analysis.topic.title} 的真实榜单界面，并在底部添加极客风水印。",
            ),
            ImagePlan(
                anchor="[插入图片B]",
                kind="principle_illustration",
                prompt=f"一张清晰的经济学示意图，主题是 {analysis.topic.title}，画面包含天平、账单、人群选择路径，突出 {models}，现代杂志插画风，高对比，适合公众号配图。",
            ),
        )

    def _remove_ai_terms(self, body: str) -> tuple[str, tuple[str, ...]]:
        removed = tuple(term for term in self.BLOCKED_TERMS if term in body)
        for term in removed:
            body = body.replace(term, "")
        return body, removed
