# article_agent

`article_agent` 是一个按 `prod.md` 落地的 AIGC 自动化运营原型。当前新增 `apollo` 分组，实现“热点经济学全自动印钞机方案”的本地可运行闭环。

## 快速运行

```bash
python3 -m article_agent.groups.apollo --demo
```

输出会生成到控制台，包含：

- 热点初筛结果
- 经济学模型匹配
- 去 AI 味文章正文
- 图片锚点与生成提示词
- 公众号草稿结构

## 目录

```text
article_agent/
  groups/
    apollo/
      hunter.py      # 流量猎手：热点抓取与初筛
      analyzer.py    # 逻辑极客：经济学模型匹配
      writer.py      # 吃瓜真人类：文案生成与去 AI 味
      artist.py      # 赛博画师：图片计划与合成占位
      publisher.py   # 输出端：公众号草稿结构
      pipeline.py    # 串联四个大脑
```

默认运行不依赖外部 API；开启 `live` / `openai` 后会分别调用真实热榜接口和绘图接口。

## 真实热榜与绘图

拉取真实热榜：

```bash
python3 -m article_agent.groups.apollo --hot-provider live
```

可选热榜 Provider：

- `demo`：内置示例数据
- `auto`：优先真实接口，失败后回退 demo
- `live`：只使用真实接口，失败直接报错
- `cenguigui`：调用 `api-v2.cenguigui.cn` 的分平台热榜
- `vvhan`：调用 `api.vvhan.com` 的聚合热榜

调用 OpenAI 绘图接口：

```bash
OPENAI_API_KEY=... python3 -m article_agent.groups.apollo \
  --demo \
  --image-provider openai \
  --image-output-dir outputs/apollo/images
```

说明：

- 原理示意图会调用 OpenAI Images API 生成本地 PNG。
- 热榜截图图位不会用 AI 图替代，会保留真实热榜页面截图计划，后续可接浏览器截图服务。
