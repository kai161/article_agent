from __future__ import annotations

from .models import HotTopic


DEFAULT_TOPICS = (
    HotTopic("#高考志愿怎么填#", "weibo", 1, 982000, "教育选择背后有强烈投入产出和信息差", ("教育", "选择")),
    HotTopic("#某明星演唱会门票被炒到天价#", "douyin", 2, 876000, "稀缺资源、黄牛和粉丝支付意愿明显", ("明星", "金钱")),
    HotTopic("#年轻人开始反向消费#", "baidu", 3, 734000, "消费降级、预算约束和身份表达并存", ("消费", "生活")),
    HotTopic("#突发社会事件通报#", "weibo", 4, 900000, "高危负面社会新闻", ("社会", "负面")),
    HotTopic("#某地政策调整#", "baidu", 5, 810000, "政策类高敏话题", ("政策", "高危")),
)
