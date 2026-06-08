from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class HotTopic:
    title: str
    source: str
    rank: int
    heat: int
    reason: str
    tags: tuple[str, ...] = ()
    url: str | None = None


@dataclass(frozen=True)
class EconomicsModel:
    name: str
    category: str
    keywords: tuple[str, ...]
    explanation: str


@dataclass(frozen=True)
class TopicAnalysis:
    topic: HotTopic
    models: tuple[EconomicsModel, ...]
    background: str
    angle: str


@dataclass(frozen=True)
class ImagePlan:
    anchor: str
    kind: str
    prompt: str
    source: str | None = None
    asset_path: str | None = None
    asset_url: str | None = None
    metadata: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class ArticleDraft:
    title: str
    persona: str
    body: str
    image_prompts: tuple[ImagePlan, ...]
    blocked_terms_removed: tuple[str, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class PublishDraft:
    title: str
    body: str
    cover: ImagePlan
    images: tuple[ImagePlan, ...]
    status: str
    channel: str = "wechat_draft"
