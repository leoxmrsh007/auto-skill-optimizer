---
name: Auto Skill Optimizer
description: 基于 Karpathy autoresearch 方法的自动技能优化系统，通过循环迭代和评分清单机制自主优化任何可重复使用的 prompt 和技能
version: 1.0.0
author: 胡勇 (基于 Ole Lehmann 和 Karpathy 的方法)
tags: [optimization, automation, skills, iterative-improvement]
---

# Auto Skill Optimizer - 自动技能优化器

## 🎯 功能概述

本技能实现了 Karpathy 的 autoresearch 方法和 Ole Lehmann 的技能优化理念，能够：

- **自主循环改进**：自动对目标技能/prompt 进行小改动并测试效果
- **评分清单机制**：使用是/否问题清单客观评估输出质量
- **持续迭代优化**：保留有效改进，丢弃无效尝试，持续循环直到达到目标分数
- **完整日志记录**：生成变更日志、结果日志和可视化仪表盘

## 📋 适用场景

适用于任何可重复使用且可评分的任务：

- **Prompt 优化**：写作模板、代码生成、数据分析指令等
- **技能改进**：Claude Skills、自定义工作流
- **内容优化**：邮件模板、营销文案、报告格式
- **流程自动化**：任何有明确质量标准的重复性任务

## 🚀 使用方法

### 快速开始

1. **激活技能**
   ```
   启动 Auto Skill Optimizer
   ```

2. **提供要优化的技能**
   - 上传你的 skill prompt 文件
   - 或直接粘贴 prompt 内容

3. **定义评分清单**（最关键！）
   提供 3-5 个是/否问题来定义什么是"好"的结果，例如：
   ```
   • "标题是否包含具体数字或结果？"
   • "文案是否避免 buzzwords：revolutionary、synergy、cutting-edge？"
   • "CTA 是否使用具体动词短语？"
   • "第一行是否用具体痛点开场？"
   • "总文案是否在 150 词以内？"
   ```

4. **设置目标分数**（默认 95%）

5. **启动优化循环**，然后等待即可

### 工作流程

```
┌─────────────┐
│ 初始技能    │ → 运行测试 → 计算 baseline 分数
└─────────────┘
       ↓
┌─────────────┐
│ 分析失败点  │ → 识别需要改进的具体方面
└─────────────┘
       ↓
┌─────────────┐
│ 生成改动    │ → 对 prompt 做小调整（每次 1-2 处）
└─────────────┘
       ↓
┌─────────────┐
│ 测试验证    │ → 运行 10 次测试，根据清单评分
└─────────────┘
       ↓
┌─────────────┐
│ 决策        │ → 分数提升？保留改动 / 回滚并重试
└─────────────┘
       ↓
┌─────────────┐
│ 检查目标    │ → 达到目标分数？结束 / 继续循环
└─────────────┘
```

## 📊 输出成果

优化完成后你会获得：

1. **优化后的技能** - 原始版本保持不变
2. **结果日志** (`results.tsv`) - 每轮测试的分数记录
3. **变更日志** (`changelog.md`) - 每次改动及效果的详细说明
4. **可视化图表** - 分数随时间上升的趋势图

最有价值的是**变更日志**——它完整记录了什么有效、什么无效，相当于该技能的"研究论文"。

## ⚙️ 配置选项

### 评分清单设计原则

✅ **好的清单问题**：
- 具体明确："标题是否包含数字？"
- 可客观判断："是否避免使用以下词汇：X, Y, Z？"
- 二元答案：是/否

❌ **不好的清单问题**：
- 模糊主观："写作质量是否好？（1-10 分）"
- 复合问题："标题是否吸引人且包含关键词？"
- 需要推理："这个开头是否能引起读者兴趣？"

### 推荐参数

| 参数 | 推荐值 | 说明 |
|------|--------|------|
| 清单问题数量 | 3-5 个 | 超过这个数量 agent 会死记硬背而非理解 |
| 每轮测试次数 | 10 次 | 统计显著性的最小样本量 |
| 目标分数 | 90-95% | 过高的目标可能导致过度优化 |
| 单次改动数 | 1-2 处 | 保持改动的可追溯性 |

## 📁 文件结构

```
auto-skill-optimizer/
├── SKILL.md              # 本文件
├── scripts/
│   ├── evaluator.py      # 评分评估器
│   ├── optimizer.py      # 优化引擎
│   └── visualizer.py     # 结果可视化
├── templates/
│   ├── checklist.md      # 评分清单模板
│   └── changelog.md      # 变更日志模板
└── examples/
    ├── landing-page/     # 落地页文案优化示例
    ├── cold-email/       # 冷邮件优化示例
    └── news-letter/      # 新闻通讯优化示例
```

## 💡 最佳实践

### 1. 选择合适的优化对象

优先优化：
- 你最常使用的技能/prompt
- 效果不稳定的任务（有时好有时坏）
- 花了很多时间手动调整但效果仍不理想的

### 2. 设计有效的评分清单

参考 Ole Lehmann 的落地页文案清单：

```markdown
□ 标题是否包含具体数字或可量化的结果？
□ 文案是否避免以下 buzzwords？
  - revolutionary, synergy, cutting-edge, next-level, game-changing
□ CTA 按钮是否使用具体动词短语？（避免"了解更多"）
□ 第一行是否以具体痛点场景开场？
□ 总文案长度是否在 150 词以内？
□ 是否包含至少一个社会证明元素？
```

### 3. 监控优化过程

- 打开实时仪表盘查看分数趋势
- 关注 plateau 阶段（可能需要调整清单）
- 留意异常波动（可能是清单漏洞）

### 4. 利用变更日志

优化完成后：
- 仔细阅读 changelog.md
- 提取可复用的优化模式
- 将这些模式应用到其他类似技能

## 🔧 技术实现

### 核心算法

```python
def optimize_skill(skill_prompt, checklist, target_score=0.95):
    best_version = skill_prompt
    best_score = evaluate(skill_prompt, checklist)
    
    while best_score < target_score:
        # 分析失败案例
        failures = analyze_failures(best_version, checklist)
        
        # 生成改动假设
        modifications = generate_modifications(failures)
        
        for mod in modifications:
            # 应用改动
            candidate = apply_modification(best_version, mod)
            
            # 测试验证
            new_score = evaluate(candidate, checklist, n_trials=10)
            
            # 决策
            if new_score > best_score:
                best_version = candidate
                best_score = new_score
                log_improvement(mod, new_score)
                break
    
    return best_version
```

### 评分逻辑

每个测试用例：
1. 运行技能生成输出
2. 用 checklist 逐项检查（是=1, 否=0）
3. 计算通过率：`score = sum(passed) / len(checklist)`
4. 10 次测试取平均分

## 📝 示例

### 示例 1：优化落地页文案技能

**初始状态**：56% 通过率  
**目标**：95% 通过率  
**耗时**：4 小时，3 次完整迭代  
**最终**：92% 通过率

**关键改进**：
1. 添加规则："标题必须包含具体数字或结果"
2. 添加禁用 buzzwords 列表（12 个词）
3. 添加优秀开头的具体示例（3 个模板）
4. 尝试更严格的字数限制（后来回滚）

### 示例 2：优化冷邮件模板

**清单设计**：
```
□ 是否在首段提到对方公司的具体信息？
□ 是否避免通用开场白（如"I hope this email finds you well"）？
□ 价值主张是否在 2 句话内说清楚？
□ CTA 是否明确且低门槛？
□ 总长度是否在 100 词以内？
```

## ⚠️ 注意事项

1. **清单质量决定一切** - 垃圾清单 = 垃圾优化
2. **避免过度优化** - 追求 100% 可能导致不自然
3. **保持人工审核** - 优化后仍需人类判断
4. **备份原始版本** - 永远保留原始技能作为对照

## 📚 参考资料

- [Karpathy autoresearch](https://github.com/karpathy/autoresearch)
- [Ole Lehmann 推文详解](https://x.com/itsolelehmann/status/2033919415771713715)
- [Anthropic Skills 官方文档](https://github.com/anthropics/skills)

## 🤝 贡献指南

欢迎提交你的优化案例和评分清单模板！

---

**最后更新**: 2026-03-20  
**维护者**: 胡勇
