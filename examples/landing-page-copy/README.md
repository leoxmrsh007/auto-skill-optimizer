# 落地页文案优化示例

这个示例演示如何使用 Auto Skill Optimizer 优化落地页文案技能。

## 初始技能

```markdown
你是一位专业的落地页文案写手。
请为 SaaS 产品撰写吸引人的落地页文案。
要求：简洁、有说服力、突出价值主张。
```

## 评分清单

```markdown
□ 标题是否包含具体数字或可量化的结果？
□ 文案是否避免以下 buzzwords: revolutionary, synergy, cutting-edge, next-level, game-changing, innovative?
□ CTA 按钮是否使用具体动词短语？（避免"了解更多"）
□ 第一行是否以具体痛点场景开场？
□ 总文案长度是否在 150 词以内？
□ 是否包含至少一个社会证明元素？
```

## 优化配置

```python
from scripts.optimizer import AutoSkillOptimizer, OptimizationConfig

config = OptimizationConfig(
    target_score=0.92,
    max_rounds=20,
    trials_per_round=10,
    min_improvement=0.02,
    patience=5
)
```

## 预期改进路径

| 轮数 | 分数 | 关键改动 |
|------|------|----------|
| Baseline | 56% | 初始版本 |
| Round 1 | 68% | 添加数字要求规则 |
| Round 2 | 79% | 添加禁用词列表 |
| Round 3 | 85% | 添加优秀开头示例 |
| Round 4 | 88% | 细化 CTA 要求 |
| Round 5 | 92% | 添加社会证明要求 |

## 运行示例

```bash
cd auto-skill-optimizer
python examples/landing-page-copy/run_optimization.py
```

## 输出成果

优化完成后查看 `output/` 目录：
- `optimized_skill.md` - 优化后的技能
- `changelog.md` - 详细变更日志
- `results.tsv` - 测试数据

---

**参考**: Ole Lehmann 的实际案例从 56% 优化到 92%，耗时 4 小时。
