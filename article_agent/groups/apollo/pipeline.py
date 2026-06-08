from __future__ import annotations

from dataclasses import asdict, dataclass

from .analyzer import EconomicsAnalyzer
from .artist import CyberArtist
from .hot_providers import build_hot_provider
from .hunter import HotTopicHunter
from .image_generators import build_image_generator
from .models import ArticleDraft, HotTopic, PublishDraft, TopicAnalysis
from .publisher import WechatDraftPublisher
from .writer import HumanizedWriter


@dataclass(frozen=True)
class ApolloResult:
    candidates: list[HotTopic]
    analysis: TopicAnalysis
    article: ArticleDraft
    publish_draft: PublishDraft

    def to_dict(self) -> dict:
        return asdict(self)


class ApolloPipeline:
    """Apollo 分组：串联四个大脑完成热点经济学文章生产。"""

    def __init__(
        self,
        hunter: HotTopicHunter | None = None,
        analyzer: EconomicsAnalyzer | None = None,
        writer: HumanizedWriter | None = None,
        artist: CyberArtist | None = None,
        publisher: WechatDraftPublisher | None = None,
    ) -> None:
        self.hunter = hunter or HotTopicHunter()
        self.analyzer = analyzer or EconomicsAnalyzer()
        self.writer = writer or HumanizedWriter()
        self.artist = artist or CyberArtist()
        self.publisher = publisher or WechatDraftPublisher()

    def run(self, topics: list[str] | None = None, used_models: list[str] | None = None) -> ApolloResult:
        hot_topics = self.hunter.collect(topics)
        candidates = self.hunter.shortlist(hot_topics)
        if not candidates:
            raise ValueError("no safe hot topic candidates found")

        analysis = self.analyzer.analyze(candidates[0], used_models=set(used_models or []))
        article = self.writer.write(analysis)
        article = self.artist.prepare(article)
        publish_draft = self.publisher.build_draft(article)
        return ApolloResult(candidates=candidates, analysis=analysis, article=article, publish_draft=publish_draft)

    @classmethod
    def from_modes(cls, hot_mode: str = "demo", image_mode: str = "plan", image_output_dir: str | None = None) -> "ApolloPipeline":
        return cls(
            hunter=HotTopicHunter(provider=build_hot_provider(hot_mode)),
            artist=CyberArtist(generator=build_image_generator(image_mode, image_output_dir)),
        )
