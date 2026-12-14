# Shopify Ops Skills

**面向 Shopify 独立站运营团队的 15 个 AI 技能** · [English](README.md) · [试用商品页巡检](#试用商品页巡检) · [技能目录](#技能目录) · [案例解读](examples/README.md)

上新前，哪些信息容易让买家下错单？昨天的销售下滑，应该从哪个 SKU 查起？大促结束后，卖得最好的商品到底赚了多少？

我把运营 Shopify 独立站时常用的检查清单和分析方法，整理成 AI 助手可以执行的 Skills。每个 Skill 聚焦一个运营问题，帮你找到判断依据，决定下一步先做什么。

## 试用商品页巡检

下载并解压仓库，用 Codex 或能读取本地文件的 AI 助手打开包含 README 的文件夹。复制下面的请求即可试用，无需连接店铺。

```text
请读取 skills/shopify-product-audit/SKILL.md，按其中的流程巡检
skills/shopify-product-audit/examples/demo.md 中的模拟商品页。
这个款式可以投广告了吗？请用中文列出判断依据和修改后的复测步骤。
```

示例中的两个价格一致，但选项写着两只杯子，包装清单只列了一只杯子和一个杯盖。投放前先查实际装箱记录，再修正文案。切换款式，确认清单随选项更新。看不清的规格图仍需核实。

**想试试数据分析？** 其中 10 个 Skill 配有本地 CSV 计算脚本。在仓库根目录运行以下命令，需要 Python 3.10 或更高版本，无需安装第三方库。

```sh
python3 skills/shopify-daily-analyst/scripts/analyze.py skills/shopify-daily-analyst/examples/demo.csv
```

在这组模拟数据中，销售额下降了 **500 美元**。A 款少卖 400 美元，B 款少卖 200 美元，C 款多卖 100 美元。先分别排查 A 款的销售变化和 B 款的退货记录，再判断是否需要调整投放。

## 技能目录

全部 15 项均可试用。点击技能名查看英文操作说明，示例列的 **CSV** 可供脚本计算，**案例** 可直接交给 AI 助手分析。需要中文结果时，在请求中注明即可。

### 第一梯队 · 核心运营

| Skill | 运营问题 | 产出 | 示例 |
| --- | --- | --- | --- |
| 🔍 [商品页巡检](skills/shopify-product-audit/SKILL.md) | 买家选中的款式、价格和包装清单能对上吗？ | 按风险排序的冲突清单、原文证据和复测步骤。 | [案例](skills/shopify-product-audit/examples/demo.md) |
| 📊 [每日销售异常诊断](skills/shopify-daily-analyst/SKILL.md) | 昨天的销售额变化主要来自哪些 SKU？ | 对比前七天日均，拆出各 SKU 的增减额、折扣和退货影响。 | [CSV](skills/shopify-daily-analyst/examples/demo.csv) |
| 👥 [客户 LTV 与复购分析](skills/shopify-ltv-analyzer/SKILL.md) | 不同渠道带来的新客，多久能赚回获客成本？ | 按首购月和渠道，比较 30 至 365 天复购率、人均贡献毛利和回本情况。 | [CSV](skills/shopify-ltv-analyzer/examples/demo.csv) |
| 💰 [单品利润分析](skills/shopify-profit-analyzer/SKILL.md) | 畅销款打折后，每卖一件还赚多少？ | 计算单件贡献毛利和扣除广告费后的贡献，标明成本缺项。 | [CSV](skills/shopify-profit-analyzer/examples/demo.csv) |
| 📈 [自动化经营周报](skills/shopify-weekly-report/SKILL.md) | 为什么订单减少，销售额却上升？ | 对照周目标，拆分流量、订单率与单均销售额的影响。 | [CSV](skills/shopify-weekly-report/examples/demo.csv) |
| 📦 [商品组合分析](skills/shopify-bundle-analyzer/SKILL.md) | 哪些商品适合搭配销售？ | 统计共同购买订单、双向连带率和提升度，筛选组合测试。 | [CSV](skills/shopify-bundle-analyzer/examples/demo.csv) |
| ✍️ [SEO / GEO 博客写作](skills/shopify-seo-blog/SKILL.md) | 新写一篇，还是更新已有文章？ | 围绕购买问题给出选题、附事实依据的草稿、搜索摘要和审核清单。 | [案例](skills/shopify-seo-blog/examples/demo.md) |

### 第二梯队 · 专项分析

| Skill | 运营问题 | 产出 | 示例 |
| --- | --- | --- | --- |
| 🎨 [Meta 广告素材评估](skills/shopify-meta-creative-review/SKILL.md) | 点击率更高的广告，获客成本也更低吗？ | 核查卖点与落地页，比较购买表现，设计下一次素材测试。 | [案例](skills/shopify-meta-creative-review/examples/demo.md) |
| 📣 [Google Ads 广告评估](skills/shopify-google-ads-review/SKILL.md) | 哪些广告没达到贡献目标，哪些还不能下结论？ | 计算购买 ROAS、CPA 和目标差额，单列待核实花费。 | [CSV](skills/shopify-google-ads-review/examples/demo.csv) |
| 🧾 [多店铺数据对账](skills/shopify-multistore-reconciliation/SKILL.md) | 哪些店铺的台账需要复核？ | 按门店、当地日期和币种区分差额、空白、取数失败和真实零。 | [CSV](skills/shopify-multistore-reconciliation/examples/demo.csv) |
| 💬 [客户之声分析（VOC）](skills/shopify-voc-analyzer/SKILL.md) | 客户反复提到哪些问题，哪些值得先解决？ | 合并重复反馈，统计主题、交叉案例和改进建议。 | [案例](skills/shopify-voc-analyzer/examples/demo.md) |
| ✉️ [邮件营销效果诊断](skills/shopify-email-performance/SKILL.md) | 发得更多，邮件归因收入也增加了吗？ | 分开比较群发和自动邮件，拆解送达量、单封收入和退订变化。 | [CSV](skills/shopify-email-performance/examples/demo.csv) |
| 📦 [库存与清货预测](skills/shopify-inventory-forecast/SKILL.md) | 下批库存到仓前会断货吗？ | 按 SKU 和仓位估算可售天数、断货缺口和整箱补货量。 | [CSV](skills/shopify-inventory-forecast/examples/demo.csv) |
| 🚀 [新品上市效果追踪](skills/shopify-launch-tracker/SKILL.md) | 新品真的可以下单了吗？能按期达标吗？ | 核对上线阻碍、有效销售天数、目标进度和库存缺口。 | [CSV](skills/shopify-launch-tracker/examples/demo.csv) |
| 🔎 [独立站竞品分析](skills/shopify-competitor-analysis/SKILL.md) | 竞品标价更低，我们需要跟价吗？ | 按相同数量比较到手价、优惠门槛和运费，提出测试建议。 | [案例](skills/shopify-competitor-analysis/examples/demo.md) |

## 使用自己的数据

- 参考[数据准备说明](docs/using-your-data.md)和[空白 CSV 模板](templates/README.md)，把导出报表中的字段映射到副本，保留原始数据。
- 页面、内容和素材类分析可使用公开链接、脱敏截图或页面文字。访问实时网页需要浏览能力。所有示例都能使用本地资料完成。
- 请把真实业务数据保存在仓库外。技能只提供分析和草稿，不会修改店铺、投放广告、发邮件或提交采购单。
- 如只想使用其中一项，保留对应的完整技能文件夹，以便同时使用示例和配套脚本。

## 仓库结构

```text
shopify-ops-skills/
├── README.md           英文项目首页
├── README.zh-CN.md     中文项目介绍
├── skills/             各技能的 SKILL.md、示例和配套脚本
├── examples/           模拟案例与结果解读
├── templates/          空白 CSV 模板
├── docs/               数据准备和指标说明
└── tests/              计算脚本测试
```

欢迎通过 [Issues](https://github.com/Rita0910rita/shopify-ops-skills/issues) 提出功能需求、使用反馈和改进建议。请使用虚构案例，避免提交店铺或客户信息。
