from article_agent.groups.apollo import ApolloPipeline
from article_agent.groups.apollo.hot_providers import CompositeHotTopicProvider
from article_agent.groups.apollo.hunter import HotTopicHunter
from article_agent.groups.apollo.image_generators import PlanningOnlyImageGenerator
from article_agent.groups.apollo.models import HotTopic, ImagePlan


def test_pipeline_filters_risky_topics_and_builds_draft() -> None:
    result = ApolloPipeline().run()

    assert result.candidates
    assert all("政策" not in topic.tags and "负面" not in topic.tags for topic in result.candidates)
    assert result.publish_draft.status == "pending_human_confirm"
    assert result.publish_draft.cover.kind == "risk_anchor_screenshot"
    assert "[插入图片A]" in result.article.body
    assert "image_1" in result.article.body


def test_pipeline_avoids_recent_models() -> None:
    result = ApolloPipeline().run(topics=["#高考志愿怎么填#"], used_models=["信号传递模型"])

    used = {model.name for model in result.analysis.models}
    assert "信号传递模型" not in used


def test_composite_provider_falls_back_to_demo() -> None:
    class BrokenProvider:
        def fetch(self) -> list[HotTopic]:
            raise RuntimeError("network down")

    class FallbackProvider:
        def fetch(self) -> list[HotTopic]:
            return [HotTopic("高考志愿", "fallback", 1, 100, "fallback")]

    provider = CompositeHotTopicProvider((BrokenProvider(),), fallback=FallbackProvider())

    assert provider.fetch()[0].source == "fallback"


def test_planning_image_generator_does_not_mutate_plan() -> None:
    plan = ImagePlan("[插入图片B]", "principle_illustration", "画一个机会成本天平")

    generated = PlanningOnlyImageGenerator().generate(plan)

    assert generated == plan


def test_hunter_prefers_economic_topics_over_plain_heat() -> None:
    topics = [
        HotTopic("普通泛热点", "weibo", 1, 9_000_000, "泛热点", ("热点",)),
        HotTopic("大学生4个馒头卖了30000元", "weibo", 20, 500_000, "交易和价格争议", ("热点",)),
    ]

    selected = HotTopicHunter().shortlist(topics, limit=1)

    assert selected[0].title == "大学生4个馒头卖了30000元"
