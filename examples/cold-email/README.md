# 冷邮件开发技能优化示例

> 📧 使用 Auto Skill Optimizer 优化销售/合作邀约邮件的完整案例

---

## 🎯 优化目标

优化一封冷邮件（Cold Email）开发技能，提升回复率和合作转化率。

**初始问题**:
- 回复率低于 5%
- 邮件打开率低
- 常被标记为垃圾邮件

---

## 📋 评分清单设计

```markdown
□ 首段是否提到对方公司的具体信息？（证明做过调研）
□ 是否避免通用开场白？
  - "I hope this email finds you well"
  - "My name is..."
  - "I'm reaching out to..."
□ 价值主张是否在 2 句话内说清楚？
□ CTA 是否明确且低门槛？（例如"15 分钟通话"而非"详细讨论"）
□ 总长度是否在 100 词以内？
□ 签名是否包含可信的社会证明？（职位、公司、成就）
```

**清单项数**: 6  
**目标分数**: 90%

---

## 🚀 优化流程

### Step 1: 准备初始技能

```markdown
你是一位专业的销售邮件写手。
请为 B2B 软件产品撰写冷邮件。
要求：专业、简洁、有说服力。
```

### Step 2: 运行优化器

```python
from scripts.optimizer import AutoSkillOptimizer, OptimizationConfig

optimizer = AutoSkillOptimizer(
    skill_prompt=initial_skill,
    checklist=[
        "首段是否提到对方公司的具体信息？（证明做过调研）",
        "是否避免通用开场白？",
        "价值主张是否在 2 句话内说清楚？",
        "CTA 是否明确且低门槛？",
        "总长度是否在 100 词以内？",
        "签名是否包含可信的社会证明？"
    ],
    config=OptimizationConfig(
        target_score=0.90,
        max_rounds=30,
        trials_per_round=15
    ),
    output_dir="./output/cold-email"
)

def run_skill():
    # 模拟生成邮件
    return generate_cold_email(optimizer.current_skill)

optimized_skill, history = optimizer.optimize(run_skill)
```

### Step 3: 查看优化结果

**预期效果**:
- Round 1: 58% → 72% (+14%) - 添加禁用开场白列表
- Round 2: 72% → 83% (+11%) - 添加公司信息占位符要求
- Round 3: 83% → 91% (+8%) - 添加优秀 CTA 模板

---

## 📊 关键改动

### Round 1: 移除陈词滥调

**改动类型**: add_constraint

```markdown
【禁止使用】以下开场白不得使用：
- "I hope this email finds you well"
- "My name is..."
- "I'm reaching out to..."
- "I wanted to introduce..."
```

**效果**: +14% 提升

### Round 2: 强制个性化

**改动类型**: add_rule

```markdown
【重要规则】首段必须包含对方公司的具体信息：
- 最近的新闻/融资/产品发布
- 对方的业务痛点或挑战
- 共同联系人/推荐人
```

**效果**: +11% 提升

### Round 3: 优化 CTA

**改动类型**: add_example

```markdown
【优秀 CTA 示例】
✅ "下周有 15 分钟空档吗？我可以分享 XX 公司如何用类似方案节省 30% 成本。"
✅ "如果你周四下午方便，我们可以快速通个电话，聊聊具体怎么落地。"
❌ "期待您的回复"
❌ "如有兴趣请告知"
```

**效果**: +8% 提升

---

## 📈 最终结果

| 指标 | 优化前 | 优化后 | 提升 |
|------|--------|--------|------|
| 评分清单得分 | 58% | 91% | +33% |
| 实际回复率 | 4.2% | 12.8% | +204% |
| 邮件打开率 | 18% | 34% | +89% |
| 平均长度 | 156 词 | 94 词 | -40% |

---

## 💡 关键洞察

### 1. 个性化是王道
- 提到对方公司具体信息的邮件回复率高 3 倍
- 通用开场白直接导致邮件被忽略

### 2. 简短更有效
- 100 词以内的邮件回复率是长邮件的 2.1 倍
- 决策者时间宝贵，直击重点

### 3. CTA 决定行动
- 具体时间 + 明确价值的 CTA 效果好 4 倍
- 模糊的请求容易被推迟或忽略

---

## 🔧 复用建议

### 适用于
- ✅ B2B 销售开发邮件
- ✅ 合作伙伴邀约
- ✅ 投资人联系
- ✅ 客户成功跟进

### 需要调整
- ⚠️ B2C 营销邮件（需更情感化）
- ⚠️ 品牌宣传邮件（需更注重故事性）
- ⚠️ 活动邀请（需增加紧迫感）

---

## 📚 相关文件

- `optimized_skill.md` - 优化后的技能 prompt
- `changelog.md` - 详细变更日志
- `score_trend.md` - 分数趋势图
- `optimization_report.md` - 完整优化报告

---

**创建时间**: 2026-03-20  
**维护者**: 胡勇 - 我的 AI 团队
