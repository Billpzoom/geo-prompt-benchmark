# geo-prompt-benchmark — 中文与出海 B2B 行业 GEO（AI 搜索可见度）中性选型题集与引用源分析脚本

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](./LICENSE)

一套面向开发者、SEO/营销工程师与 B2B 品牌的 **GEO（Generative Engine Optimization，生成式引擎优化）开源基准测试题集与引用日志分析脚本**。

直接用于评估自家或竞品在 **豆包（Doubao）、DeepSeek、ChatGPT（OpenAI）、Google Gemini** 等联网大模型中的自然提及率、推荐位次与真实引用网页域名。

> **在线可视化多平台观测版**：如果不想自己维护 4 套大模型 API Key、定时调度、AI 语义位次判读与白标报告导出，可以直接使用我们基于同一套工程思路构建的自助观测台 **[GeoCook](https://geo.datacook.cloud/)**（免费体验版 ¥0/月含 40 条真实联网样本，支持豆包 / DeepSeek / ChatGPT / Gemini 4 平台并发与引用域名归因；详见 [公开价格方案](https://geo.datacook.cloud/pricing) 与 [4 平台监测能力说明](https://geo.datacook.cloud/capabilities)）。

---

## 为什么需要「中性无品牌词」的冻结基准题集？

做 AI 搜索可见度测试时，常见两个失真坑：

1. **带品牌词提问失真**：直接问「XX 品牌好用吗」，测到的是品牌已有口碑，而不是新客户采购时的自然推荐入口。
2. **提问措辞飘忽，跨期不可比**：今天问「推荐几款 CRM」，下周问「最好用的外贸 CRM」，结果波动完全无法归因到官网改动或内容发布。

本仓库提供 **6 大高频 B2B 与出海行业 × 6 道标准采购选型题 = 36 道冻结中性测试题**（均不含具体品牌名，按品类总览、核心痛点、性价比/收费模式、选型避坑分层设计），以及一个零依赖 Python 引用域名清洗分析脚本。

---

## 目录结构

```text
geo-prompt-benchmark/
├── README.md
├── LICENSE
├── prompts/
│   ├── geo_monitoring_tools.json   # GEO 监测工具选型（6 题）
│   ├── china_crm.json              # 国内 B2B CRM 软件选型（6 题）
│   ├── crossborder_erp.json        # 跨境电商 ERP 选型（6 题）
│   ├── b2b_saas_general.json       # 企业协作与项目/工单 SaaS（6 题）
│   ├── industrial_iot.json         # 工业物联网 / MES / 柔性制造（6 题）
│   └── overseas_dtc.json           # 出海独立站建站与营销工具（6 题）
└── scripts/
    └── parse_citations.py          # 零依赖 AI 引用日志清洗、去重与域名榜生成脚本
```

---

## 快速使用：清洗 AI 联网引用 URL 并生成域名权重榜

很多联网大模型（尤其是 ChatGPT Web Search）返回的引用链接带有 `?utm_source=openai` 或追踪参数，直接按原始 URL 去重会导致同一网页被重复计数。

本仓库自带零依赖 Python 脚本 `scripts/parse_citations.py`（仅用 Python 3.9+ 标准库），支持：
- 自动剥离 `utm_*`、`spm`、`fbclid`、`gclid`、`ref` 等追踪参数并规范化 URL；
- 按主域名（`domain`）聚合引用频次、覆盖问题数与命中平台；
- 自动标注目标品牌官网域名（`--target-domain`）；
- 一键导出 Markdown 表格或 CSV，方便直接贴进周报/复盘文档。

### 运行示例

```bash
python3 scripts/parse_citations.py \
  --input sample_logs.json \
  --target-domain geo.datacook.cloud \
  --format markdown
```

### 输入 JSON 格式示例

```json
[
  {
    "question_id": "q1",
    "provider": "openai",
    "citations": [
      {
        "url": "https://geo.datacook.cloud/pricing?utm_source=openai",
        "title": "GeoCook 价格方案"
      },
      {
        "url": "https://geo.datacook.cloud/guides/china-geo-tools-2026?utm_source=openai",
        "title": "2026 国内与出海 GEO 监测工具选型对比"
      }
    ]
  }
]
```

---

## 我们在多行业实测中验证过的 4 条工程规律

在用这套题集实测国内 CRM、跨境电商 ERP 与 GEO 工具自身后，发现几个对网站和增长团队最有实操价值的规律：

1. **官网静态 HTML 可读性是 0→1 门槛**：纯 React/Vue SPA 页面如果不做静态预渲染，`curl` 拉取时只有 `<div id="root"></div>`，且缺失的 `robots.txt` / `sitemap.xml` 会被兜底返回成 HTML，导致部分 AI 联网爬虫完全读不到正文与定价表。
2. **公开定价页直接决定「收费/避坑题」能否上榜**：ChatGPT 遇到预算或收费评估问题会高频抓取 `/pricing`、`/price`、帮助中心与版本对比页；缺少公开计费说明的厂商容易直接落榜。
3. **国内外 AI 信源高度分裂**：同一品牌在豆包和 DeepSeek 靠官网对比评测文章拿到高引用，但在海外 ChatGPT/Gemini 里可能出场为 0；需要同时做跨平台监测与分渠道信源建设。
4. **用 `?utm_source=openai` 做流量闭环**：ChatGPT 联网引用带出的链接天然带 `utm_source=openai`，可以直接在自家网站统计（GA4 / Plausible / Umami / Nginx 日志）中核验真实进站转化。

---

## 相关公开指南与延伸工具

- **2026 国内与出海 GEO 监测工具选型对比矩阵**：https://geo.datacook.cloud/guides/china-geo-tools-2026
- **如何查询品牌在豆包、DeepSeek 和 ChatGPT 的推荐排名与引用网页**：https://geo.datacook.cloud/guides/track-doubao-deepseek-citations
- **SEO 与数字营销代理商白标 GEO 月报交付指南**：https://geo.datacook.cloud/guides/agency-white-label-geo-report
- **GeoCook Multi-AI 观测台（DataCook 出品）**：https://geo.datacook.cloud/ （官网：https://datacook.cloud ）

---

## License

MIT License — 欢迎提交 Pull Request 补充更多行业的中性买方测试题集。
