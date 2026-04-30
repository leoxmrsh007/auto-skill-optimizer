# 快速入门指南

> 5 分钟开始你的第一次自动优化

---

## 🎯 场景说明

假设你有一个落地页文案生成的 prompt，但效果时好时坏：

```markdown
你是一位专业的落地页文案写手。
请为产品撰写吸引人的落地页文案。
要求：简洁、有说服力、突出价值主张。
```

现在要用 Auto Skill Optimizer 自动优化它。

---

## Step 1: 准备评分清单（2 分钟）

评分清单是**最关键**的部分！创建 3-5 个是/否问题：

```markdown
1. 标题是否包含具体数字或可量化的结果？
2. 文案是否避免以下 buzzwords: revolutionary, synergy, cutting-edge?
3. CTA 按钮是否使用具体动词短语？（避免"了解更多"）
4. 第一行是否以具体痛点场景开场？
5. 总文案长度是否在 150 词以内？
```

**检查清单质量**:
- ✅ 每个问题都是 是/否 回答
- ✅ 答案可以客观验证
- ✅ 没有模糊主观的问题
- ✅ 数量在 3-5 个之间

---

## Step 2: 运行优化器（3 分钟）

### 方式 A: 使用 Python

创建 `run_optimization.py`:

```python
from scripts.optimizer import AutoSkillOptimizer, OptimizationConfig

# 你的初始技能
skill_prompt = """
你是一位专业的落地页文案写手。
请为产品撰写吸引人的落地页文案。
要求：简洁、有说服力、突出价值主张。
"""

# 你的评分清单
checklist = [
    "标题是否包含具体数字或可量化的结果？",
    "文案是否避免以下 buzzwords: revolutionary, synergy, cutting-edge?",
    "CTA 按钮是否使用具体动词短语？（避免'了解更多'）",
    "第一行是否以具体痛点场景开场？",
    "总文案长度是否在 150 词以内？"
]

# 定义如何测试技能（根据你的实际环境调整）
def run_skill_test():
    """
    这个函数应该：
    1. 使用 skill_prompt 调用 AI
    2. 返回生成的输出文本
    """
    # 示例：调用钉钉 AI 助手或 Claude API
    # response = call_ai_api(skill_prompt, input_data)
    # return response.text
    
    # 这里用占位符
    return "示例输出内容..."

# 配置优化参数
config = OptimizationConfig(
    target_score=0.92,      # 目标 92% 分数
    max_rounds=20,          # 最多 20 轮
    trials_per_round=10,    # 每轮测试 10 次
    patience=5              # 连续 5 轮无改进则停止
)

# 创建优化器
optimizer = AutoSkillOptimizer(
    skill_prompt=skill_prompt,
    checklist=checklist,
    config=config,
    output_dir="./my_first_optimization"
)

# 执行优化
print("🚀 开始优化...")
optimized_skill, history = optimizer.optimize(run_skill_test)

# 显示结果
print("\n✅ 优化完成！")
print(f"最终分数：{optimizer.best_score:.2%}")
print(f"优化后技能已保存到：{optimizer.output_dir}/optimized_skill.md")
print(f"详细变更日志：{optimizer.output_dir}/changelog.md")
```

运行:

```bash
cd auto-skill-optimizer
python run_optimization.py
```

### 方式 B: 在钉钉/Claude 中使用

1. 激活技能：`启动 Auto Skill Optimizer`
2. 按提示上传或粘贴你的 prompt
3. 输入评分清单问题
4. 确认配置并启动

---

## Step 3: 查看结果

优化完成后，检查输出目录：

```
my_first_optimization/
├── optimized_skill.md      ← 优化后的技能（重点！）
├── changelog.md            ← 变更日志（了解改了什么）
├── results.tsv             ← 测试数据
└── optimization_history.json  ← 完整历史
```

### 阅读变更日志

打开 `changelog.md`，你会看到类似：

```markdown
# 技能优化变更日志

**初始分数**: 56%  
**最终分数**: 92%  
**总轮数**: 5

## 逐轮变更记录

### 第 1 轮
**接受的改动**:
1. **添加规则：必须包含具体数字**
   - 类型：add_rule
   - 分数变化：+12%

### 第 2 轮
**接受的改动**:
1. **添加禁用词列表：revolutionary, synergy, cutting-edge...**
   - 类型：add_constraint
   - 分数变化：+11%

...
```

### 对比优化前后

**优化前**:
```markdown
你是一位专业的落地页文案写手。
请为产品撰写吸引人的落地页文案。
要求：简洁、有说服力、突出价值主张。
```

**优化后**:
```markdown
你是一位专业的落地页文案写手。
请为产品撰写吸引人的落地页文案。

【核心要求】
1. 标题必须包含具体数字或可量化结果（例如："3 倍提升转化率"）
2. 第一行必须以具体痛点场景开场，避免通用介绍
3. CTA 按钮使用具体动词短语（例如："开始免费试用"而非"了解更多"）
4. 总文案长度控制在 150 词以内
5. 至少包含一个社会证明元素（客户评价、数据、奖项等）

【禁止使用的词汇】
- revolutionary
- synergy
- cutting-edge
- next-level
- game-changing
- innovative

【优秀示例】
标题：🚀 3 倍提升转化率！30 天内见效
开头：厌倦了平庸的落地页效果？我们的客户平均在 30 天内看到 3 倍转化提升...
CTA：立即开始免费试用 →
```

---

## Step 4: 应用优化结果

### 立即使用

将 `optimized_skill.md` 的内容复制到你的 AI 助手中使用。

### 集成到工作流

如果是 Claude Skills:
1. 创建技能文件夹
2. 将优化后的 prompt 放入 `SKILL.md`
3. 添加到 skills 目录

如果是钉钉助手:
1. 保存为常用模板
2. 设置快捷命令

### 分享给团队

将优化后的技能和评分清单模板分享给团队成员，统一输出质量标准。

---

## 💡 下一步建议

### 1. 优化其他技能

用同样的方法优化你常用的其他 prompt:
- 邮件模板
- 报告生成
- 代码审查
- 会议纪要

### 2. 迭代清单设计

根据本次经验优化你的清单设计能力:
- 哪些题目区分度最高？
- 是否需要增加新维度？
- 是否有冗余题目？

### 3. 建立模板库

参考 `templates/checklist_template.md`，为不同场景建立专用清单:
- 营销文案清单
- 技术开发清单
- 数据分析清单
- 客户服务清单

---

## ⚠️ 常见问题

### Q: 优化需要多长时间？

**A**: 通常 2-4 小时。你可以:
- 设置好后去做其他工作
- 定期查看进度（每轮会自动保存）
- 完成后会收到通知（如果配置了的话）

### Q: 如果分数一直不提升怎么办？

**A**: 检查以下几点:
1. 清单题目是否太简单？（大家都得过）
2. 清单题目是否太难？（大家都过不了）
3. 技能本身是否有问题？（需要重写而非优化）

### Q: 优化后的技能不好用怎么办？

**A**: 
1. 回滚到之前的检查点版本
2. 人工审查 changelog 找出问题
3. 调整清单后重新优化

---

## 📚 学习资源

- [完整文档](README.md) - 详细功能说明
- [清单模板](templates/checklist_template.md) - 各场景模板
- [官方示例](examples/) - 更多案例

---

**祝你优化顺利！** 🎉

有任何问题欢迎反馈。
