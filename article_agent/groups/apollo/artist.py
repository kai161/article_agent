from __future__ import annotations

from .image_generators import ImageGenerator, PlanningOnlyImageGenerator
from .models import ArticleDraft, ImagePlan


class CyberArtist:
    """赛博画师：生成图片生产计划，并按配置调用绘图接口。"""

    def __init__(self, generator: ImageGenerator | None = None) -> None:
        self.generator = generator or PlanningOnlyImageGenerator()

    def prepare(self, draft: ArticleDraft) -> ArticleDraft:
        image_prompts = tuple(self.generator.generate(self._normalize_prompt(plan)) for plan in draft.image_prompts)
        body = draft.body
        for index, plan in enumerate(image_prompts, start=1):
            body = body.replace(plan.anchor, self._render_anchor(index, plan))
        return ArticleDraft(
            title=draft.title,
            persona=draft.persona,
            body=body,
            image_prompts=image_prompts,
            blocked_terms_removed=draft.blocked_terms_removed,
        )

    def _normalize_prompt(self, plan: ImagePlan) -> ImagePlan:
        prompt = " ".join(plan.prompt.split())
        return ImagePlan(anchor=plan.anchor, kind=plan.kind, prompt=prompt, source=plan.source, asset_path=plan.asset_path, asset_url=plan.asset_url, metadata=plan.metadata)

    def _render_anchor(self, index: int, plan: ImagePlan) -> str:
        parts = [plan.anchor, "", f"<!-- image_{index}: {plan.prompt} -->"]
        if plan.asset_path:
            parts.append(f"![image_{index}]({plan.asset_path})")
        elif plan.asset_url:
            parts.append(f"![image_{index}]({plan.asset_url})")
        return "\n".join(parts)
