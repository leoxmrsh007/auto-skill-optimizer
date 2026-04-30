# Auto Skill Optimizer - 自动技能优化器

> 基于 Karpathy autoresearch 方法和 Ole Lehmann 技能优化理念  
> 让 AI 自主迭代优化你的 prompt 和技能，无需手动调整

[![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)](https://github.com/your-repo/auto-skill-optimizer)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

---

## 🎯 这是什么？

**Auto Skill Optimizer** 是一个自动化的技能/prompt 优化系统，它实现了：

- **Karpathy 的 autoresearch 方法**: AI 自主进行循环实验，每次小改动并验证效果
- **Ole Lehmann 的评分清单机制**: 用是/否问题客观定义什么是"好"的输出
- **持续迭代优化**: 保留有效改进，丢弃无效尝试，直到达到目标分数

**核心价值**: 你只需要提供初始技能和评分标准，剩下的交给 AI，睡一觉起来就能获得优化后的版本。

---

## 🚀 快速开始

### 前置条件

- Python 3.10+
- 钉钉 AI 助手环境或 Claude Code
- 基础 Python 知识（可选）

### 安装

```bash
# 克隆或下载本仓库
git clone<your-repo-url>
cd auto-skill-optimizer

# 如果使用 Python 版本
pip install -r requirements.txt
```

### 5 分钟上手

#### Step 1: 准备要优化的技能

选择一个你最常使用但效果不稳定的 prompt 或技能，例如：

```markdown
你是一位专业的落地页文案写手。
请为产品撰写吸引人的落地页文案。
要求：简洁、有说服力、突出价值主张。
```

#### Step 2: 定义评分清单（最关键！）

创建 3-5 个是/否问题来定义什么是"好"的结果：

```markdown
□ 标题是否包含具体数字或可量化的结果？
□ 文案是否避免以下 buzzwords: revolutionary, synergy, cutting-edge?
□ CTA 按钮是否使用具体动词短语？（避免"了解更多"）
□ 第一行是否以具体痛点场景开场？
□ 总文案长度是否在 150 词以内？
```

**提示**: 参考 `templates/checklist_template.md` 获取不同场景的模板。

#### Step 3: 启动优化器

**方式 A: 使用 Python 脚本**

```python
from scripts.optimizer import AutoSkillOptimizer, OptimizationConfig

# 初始化
optimizer = AutoSkillOptimizer(
    skill_prompt=your_skill_prompt,
    checklist=your_checklist,
    config=OptimizationConfig(
        target_score=0.95,  # 目标分数 95%
        max_rounds=50,      # 最多 50 轮
        trials_per_round=10 # 每轮测试 10 次
    ),
    output_dir="./my_optimization"
)

# 定义如何运行技能（根据你的实际场景）
def run_skill():
    # 这里调用你的 AI API 或使用钉钉助手
    response = call_your_ai_api(your_skill_prompt, input_data)
    return response.text

# 执行优化
optimized_skill, history = optimizer.optimize(run_skill)

print("优化完成！")
print(f"最终分数：{optimizer.best_score:.2%}")
```

**方式 B: 在钉钉/Claude 中直接使用**

激活技能后按提示操作：

```
启动 Auto Skill Optimizer
```

然后按照对话引导：
1. 上传或粘贴你的技能 prompt
2. 输入评分清单问题
3. 设置目标分数
4. 启动优化流程

#### Step 4: 查看结果

优化完成后，输出目录会包含：

```
my_optimization/
├── optimized_skill.md      # 优化后的技能
├── changelog.md            # 详细变更日志
├── results.tsv             # 每轮测试结果
├── optimization_history.json  # 完整历史数据
└── checkpoint_round_X.json    # 检查点（每 5 轮保存）
```

---

## 📊 实际效果

### Ole Lehmann 案例

**优化对象**: 落地页文案技能  
**初始分数**: 56%  
**最终分数**: 92%  
**耗时**: 4 小时  
**迭代轮数**: 3 次完整迭代

**关键改进**:
1. 添加规则："标题必须包含具体数字或结果"
2. 添加禁用 buzzwords 列表（12 个词）
3. 添加优秀开头的具体示例（3 个模板）
4. 尝试更严格的字数限制（后来回滚）

### 预期效果

| 技能类型 | 初始分数 | 预期最终 | 典型轮数 |
|----------|----------|----------|----------|
| 营销文案 | 50-60% | 88-92% | 3-5 轮 |
| 邮件模板 | 60-70% | 85-90% | 2-4 轮 |
| 代码生成 | 70-80% | 90-95% | 2-3 轮 |
| 报告模板 | 65-75% | 88-92% | 3-4 轮 |

---

## 🔧 核心原理

### 工作流程

```
┌─────────────────┐
│ 初始技能 Prompt │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Baseline 测试   │ → 计算初始分数
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ 分析失败案例    │ → 识别需要改进的点
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ 生成改动假设    │ → 提出 1-3 个改进方案
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ 测试验证        │ → 每轮 10 次测试
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ 决策            │ → 分数提升？保留/回滚
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ 达到目标？      │ → 是：结束 / 否：继续循环
└─────────────────┘
```

### 评分机制

每个清单项都是**是/否问题**：

- 通过 = 1 分
- 失败 = 0 分

单次测试得分：`score = 通过项数 / 总项数`

一轮测试（10 次）取平均分作为该轮分数。

### 改动策略

优化器会自动生成以下类型的改动：

1. **添加规则** - 明确必须包含的元素
2. **添加约束** - 列出禁止使用的词汇/格式
3. **添加示例** - 提供优秀案例供参考
4. **细化指令** - 将模糊要求具体化

---

## 📋 评分清单设计指南

### ✅ 好的清单问题

- "标题是否包含具体数字或结果？"
- "文案是否避免以下 buzzwords: X, Y, Z？"
- "CTA 是否使用具体动词短语？"
- "第一行是否以具体痛点场景开场？"
- "总文案是否在 150 词以内？"

### ❌ 不好的清单问题

- "写作质量是否好？（1-10 分）" ← 主观打分
- "标题是否吸引人且包含关键词？" ← 复合问题
- "这个开头是否能引起读者兴趣？" ← 需要推理
- "内容是否全面？" ← 过于模糊

### 设计原则

1. **二元答案**: 只能是 是/否
2. **客观可验证**: 不需要主观判断
3. **具体明确**: 避免模糊表述
4. **数量控制**: 3-5 个最佳，不超过 7 个

---

## 📁 文件结构

```
auto-skill-optimizer/
├── README.md                 # 本文件
├── SKILL.md                  # 技能说明书（用于钉钉/Claude）
├── QUICKSTART.md             # 快速入门指南
├── scripts/
│   ├── evaluator.py          # 评分评估器
│   ├── optimizer.py          # 优化引擎
│   └── visualizer.py         # 结果可视化（NEW!）
├── templates/
│   ├── checklist_template.md # 评分清单模板
│   └── changelog.md          # 变更日志模板
├── examples/
│   ├── landing-page-copy/    # 落地页优化示例
│   ├── cold-email/           # 冷邮件优化示例 (NEW!)
│   └── data-report/          # 数据分析报告示例 (NEW!)
└── requirements.txt          # Python 依赖
```

---

## 💡 最佳实践

### 1. 选择合适的优化对象

优先优化：
- ✅ 你最常使用的技能/prompt
- ✅ 效果不稳定的任务（有时好有时坏）
- ✅ 花了很多时间手动调整但效果仍不理想

不建议优化：
- ❌ 一次性任务（不值得投入）
- ❌ 已经很完美的技能（边际收益低）
- ❌ 无法明确定义质量标准的任务

### 2. 监控优化过程

建议做法：
- 打开实时仪表盘查看分数趋势
- 关注 plateau 阶段（可能需要调整清单）
- 留意异常波动（可能是清单漏洞）

### 3. 利用变更日志

优化完成后：
1. 仔细阅读 `changelog.md`
2. 提取可复用的优化模式
3. 将这些模式应用到其他类似技能

### 4. 保持人工审核

虽然自动化很强大，但仍需人类判断：
- 优化后的技能是否符合业务需求？
- 是否有过度优化的迹象？
- 输出是否自然流畅？

---

## ⚙️ 高级配置

### 优化参数调优

```python
config = OptimizationConfig(
    target_score=0.95,         # 目标分数
    max_rounds=50,             # 最大轮数
    trials_per_round=10,       # 每轮测试次数
    min_improvement=0.02,      # 最小改进幅度（2%）
    max_modifications_per_round=3,  # 每轮最多尝试改动数
    patience=5,                # 连续无改进则停止
    save_interval=5            # 检查点保存间隔
)
```

**参数建议**:

| 参数 | 保守策略 | 激进策略 |
|------|----------|----------|
| target_score | 0.85-0.90 | 0.95-0.98 |
| max_rounds | 20-30 | 50-100 |
| trials_per_round | 5-10 | 15-20 |
| patience | 3-5 | 10-15 |

### 自定义评估逻辑

如果内置的规则引擎不够用，可以继承 `CheckListEvaluator`:

```python
from scripts.evaluator import CheckListEvaluator

class CustomEvaluator(CheckListEvaluator):
    def _check_item(self, output_text, item):
        # 实现你的自定义检查逻辑
        if "情感分析" in item.question:
            return self._analyze_sentiment(output_text)
        # ...
        return super()._check_item(output_text, item)
```

---

## 🔍 常见问题

### Q: 优化需要多长时间？

**A**: 取决于：
- 技能复杂度
- 清单题目数量
- 每轮测试次数
- 目标分数高低

典型情况：2-4 小时完成 3-5 轮迭代。

### Q: 为什么我的分数卡在某个值不动？

**A**: 可能原因：
1. 清单题目太少（增加区分度高的题目）
2. 清单题目有漏洞（AI 找到"作弊"方法）
3. 已经达到该技能的理论上限（考虑重写技能）

### Q: 优化后的技能反而变差了怎么办？

**A**: 
1. 检查清单设计是否有问题
2. 降低目标分数（避免过度优化）
3. 人工审查 changelog，找出问题改动
4. 回滚到之前的检查点版本

### Q: 可以用于优化非文本任务吗？

**A**: 可以！只要满足：
- 任务可重复执行
- 输出可客观评分
- 有明确的改进方向

例如：代码生成、数据分析、图像描述等。

---

## 📚 参考资料

- [Karpathy autoresearch](https://github.com/karpathy/autoresearch) - 自主研究框架
- [Ole Lehmann 推文](https://x.com/itsolelehmann/status/2033919415771713715) - 技能优化方法论
- [Anthropic Skills](https://github.com/anthropics/skills) - 官方技能规范

---

## 🤝 贡献指南

欢迎提交：
- 新的评分清单模板
- 优化案例分享
- Bug 报告和改进建议
- 文档翻译

---

## 📄 许可证

MIT License - 详见 LICENSE 文件

---

## 👥 作者

**胡勇** - 我的 AI 团队

基于 Karpathy 的 autoresearch 方法和 Ole Lehmann 的技能优化理念开发。

---

**最后更新**: 2026-03-20
