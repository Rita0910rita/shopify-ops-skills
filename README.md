# Shopify Ops Skills

**Shopify 独立站运营工具箱** · [English](#english)

商品页写着「两件装」，包装清单却只列了一件。上线投广告之前，先查清买家到底会收到什么。

## 商品页巡检

[shopify-product-audit](skills/shopify-product-audit/SKILL.md) 会核对选中的商品规格、价格、包装清单和适配条件，按购买风险列出证据、修改建议和复测步骤。它只读页面，不修改店铺，无需后台密钥。

**试用方法**　将本仓库下载并解压，用 Codex 打开项目文件夹。复制下面的示例即可试用，无需连接店铺。

```text
请读取 skills/shopify-product-audit/SKILL.md，按其中的流程巡检这段模拟商品页。
这款商品可以开始投广告吗？请按优先级给出修改和复测建议。

美国站 · Travel Mug · 已选 2-pack / Blue，另有 1-pack 未打开
选项区   2 mugs · USD 36
购买按钮 Add to cart · USD 36
包装清单 2-pack includes 1 mug and 1 lid
规格图   看不清文字
```

**示例判断**　先核实蓝色两件装的实际装箱数量。两个位置的价格一致，但商品数量冲突。根据装箱记录修正文案，再切换单件装和两件装，核对包装清单是否同步更新。模糊的规格图和未打开的单件装仍待核查。

使用自己的商品时，把示例换成公开商品链接、截图或页面文字，注明目标市场和要检查的款式。链接巡检需要助手能够访问页面。请遮挡个人信息和后台数据。

## English

**Check the product page before sending paid traffic.** [Shopify Product Audit](skills/shopify-product-audit/SKILL.md) compares what shoppers select with the price, pack contents and compatibility details they see. It identifies conflicts, cites the evidence and suggests how to verify a fix.

Download and extract the repository, open the folder in Codex and try this prompt with the fictional listing below.

```text
Read skills/shopify-product-audit/SKILL.md and review this listing before launch.
Which issues should I fix first, and how should I verify each change?

US store · Travel Mug · selected 2-pack / Blue · 1-pack not inspected
Selector     2 mugs · USD 36
Buy button   Add to cart · USD 36
In the box   2-pack includes 1 mug and 1 lid
Specs image  Illegible
```

The prices agree. Verify the actual pack contents before editing the listing. Retest both pack sizes after the fix. The blurry image and the uninspected option remain open.

Replace the sample with a public product URL, redacted screenshots or page text. Include the market and selected variant. Live URLs require browsing access. The skill is read-only and needs no store credentials.
