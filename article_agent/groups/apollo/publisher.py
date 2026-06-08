from __future__ import annotations

from .models import ArticleDraft, PublishDraft


class WechatDraftPublisher:
    """输出端：组装公众号草稿结构，真实发布前保持待确认。"""

    def build_draft(self, draft: ArticleDraft) -> PublishDraft:
        if not draft.image_prompts:
            raise ValueError("draft must include at least one image plan")
        return PublishDraft(
            title=draft.title,
            body=draft.body,
            cover=draft.image_prompts[0],
            images=draft.image_prompts,
            status="pending_human_confirm",
        )
