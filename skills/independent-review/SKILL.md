# 独立复核

## 目标
在主执行输出完成后，使用独立视角进行第二轮复核。

## 必须遵守
- 优先保持上下文最小化
- 输出必须满足 `review-output.schema.yaml`
- findings 必须按 `review-severity.schema.yaml` 中定义的 `P0` 到 `P3` 分级

## 阶段模板
- spec 复核使用 `templates/spec-review.md`
- 技术方案复核使用 `templates/technical-design-review.md`
- implementation plan 复核使用 `templates/plan-review.md`
