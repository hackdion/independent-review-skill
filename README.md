# 独立复核-技能

一个面向 AI 工作流的独立复核技能仓库，用于在主执行输出完成后，基于最小上下文进行第二轮结构化复核。

## 能力范围

- 对 spec、技术方案、implementation plan 做独立视角复核
- 以结构化 `review output` 输出裁决、findings、建议和残余风险
- 使用稳定的严重级别分级：`P0`、`P1`、`P2`、`P3`
- 提供契约校验脚本，保证 schema、模板和 validator 不漂移

## 仓库结构

```text
skills/independent-review/
  SKILL.md
  contracts/
  templates/
scripts/
  validate_independent_review.py
tests/
  test_independent_review_contracts.py
docs/superpowers/specs/
  2026-04-08-独立复核-设计文档.md
```

## 快速开始

1. 安装依赖：

```bash
python3 -m pip install -r requirements-dev.txt
```

2. 运行契约测试：

```bash
python3 -m pytest tests/test_independent_review_contracts.py -v
```

3. 运行校验脚本：

```bash
python3 scripts/validate_independent_review.py
```

## 输出契约

`review output` 至少包含以下字段：

- `verdict`
- `findings`
- `recommendations`
- `residual_risks`

其中每条 `finding` 固定包含：

- `severity`
- `title`
- `summary`
- `location`
- `risk`

详细约束见：

- `skills/independent-review/contracts/review-output.schema.yaml`
- `skills/independent-review/contracts/review-severity.schema.yaml`

## 开发说明

- 技能定义在 `skills/independent-review/SKILL.md`
- 模板位于 `skills/independent-review/templates/`
- 校验入口为 `scripts/validate_independent_review.py`
- 契约回归测试位于 `tests/test_independent_review_contracts.py`

## License

MIT

<!-- hackdion-sponsor:start -->

---

<a name="sponsor"></a>

## ☕ 支持作者 · Sponsor

如果这个项目帮到了你，欢迎请我喝杯咖啡。谢谢你的支持！

<p align="center">
  <a href="https://paypal.me/hackdion"><strong>💙 Support via PayPal</strong></a>
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/hackdion/github-open-source-suite/refs/heads/main/docs/sponsor/wechat.png" alt="微信支付 · WeChat Pay" width="260">
  <img src="https://raw.githubusercontent.com/hackdion/github-open-source-suite/refs/heads/main/docs/sponsor/alipay.png" alt="支付宝 · Alipay" width="235">
</p>

<p align="center">
  <a href="https://github.com/hackdion/github-open-source-suite/blob/main/docs/sponsor/wechat.png">微信支付 · WeChat Pay</a>
  &nbsp; · &nbsp;
  <a href="https://github.com/hackdion/github-open-source-suite/blob/main/docs/sponsor/alipay.png">支付宝 · Alipay</a>
</p>

<!-- hackdion-sponsor:end -->
