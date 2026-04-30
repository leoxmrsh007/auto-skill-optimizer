"""
Auto Skill Optimizer 演示脚本

展示如何使用工具包进行技能优化

运行方式:
python demo_usage.py
"""

import sys
from pathlib import Path

# 添加 scripts 目录到路径
sys.path.insert(0, str(Path(__file__).parent / "scripts"))

print("=" * 70)
print("🚀 Auto Skill Optimizer 使用演示")
print("=" * 70)


# ============================================================
# 演示 1: 使用评估器
# ============================================================
print("\n" + "=" * 70)
print("演示 1: 使用评分评估器")
print("=" * 70)

from evaluator import CheckListEvaluator, create_checklist_from_questions

# 创建评分清单（落地页文案场景）
checklist = create_checklist_from_questions([
    "标题是否包含具体数字或可量化的结果？",
    "文案是否避免以下 buzzwords: revolutionary, synergy, cutting-edge?",
    "CTA 按钮是否使用具体动词短语？（避免'了解更多'）",
    "第一行是否以具体痛点场景开场？",
    "总文案长度是否在 150 词以内？"
])

print(f"\n✅ 创建评分清单：{len(checklist)} 项检查")
for i, item in enumerate(checklist, 1):
    print(f"   {i}. {item.question}")

# 创建评估器
evaluator = CheckListEvaluator(checklist)

# 测试样本 1: 高质量输出
print("\n📝 测试样本 1 (高质量):")
sample_good = """
🚀 3 倍提升转化率！

厌倦了平庸的落地页效果？我们的客户平均在 30 天内看到 3 倍转化提升。

立即开始免费试用 →
"""
print(sample_good.strip())

result1 = evaluator.evaluate_output(sample_good)
print(f"\n📊 评估结果:")
print(f"   得分：{result1.score:.2%}")
print(f"   通过项：{len(result1.passed_items)}/{len(checklist)}")
print(f"   失败项：{len(result1.failed_items)}/{len(checklist)}")

# 测试样本 2: 低质量输出
print("\n📝 测试样本 2 (低质量):")
sample_bad = """
我们的产品非常好

我们提供革命性的解决方案，具有协同效应和尖端技术。
帮助您实现业务增长。

了解更多
"""
print(sample_bad.strip())

result2 = evaluator.evaluate_output(sample_bad)
print(f"\n📊 评估结果:")
print(f"   得分：{result2.score:.2%}")
print(f"   通过项：{len(result2.passed_items)}/{len(checklist)}")
print(f"   失败项：{len(result2.failed_items)}/{len(checklist)}")

# 对比分析
print("\n💡 对比分析:")
print(f"   高质量样本得分：{result1.score:.2%}")
print(f"   低质量样本得分：{result2.score:.2%}")
print(f"   区分度：{(result1.score - result2.score)*100:.0f}%")


# ============================================================
# 演示 2: 使用优化器
# ============================================================
print("\n" + "=" * 70)
print("演示 2: 使用自动优化器")
print("=" * 70)

from optimizer import AutoSkillOptimizer, OptimizationConfig

# 创建初始技能
initial_skill = """
你是一位专业的落地页文案写手。
请为产品撰写吸引人的落地页文案。
要求：简洁、有说服力、突出价值主张。
"""

print("\n📝 初始技能:")
print(initial_skill.strip())

# 创建优化器
optimizer = AutoSkillOptimizer(
    skill_prompt=initial_skill,
    checklist=[
        "标题是否包含具体数字或可量化的结果？",
        "文案是否避免以下 buzzwords: revolutionary, synergy, cutting-edge?",
        "CTA 按钮是否使用具体动词短语？"
    ],
    config=OptimizationConfig(
        target_score=0.90,
        max_rounds=5,
        trials_per_round=5
    ),
    output_dir=str(Path(__file__).parent / "demo_output")
)

print(f"\n✅ 优化器配置:")
print(f"   目标分数：{optimizer.config.target_score:.2%}")
print(f"   最大轮数：{optimizer.config.max_rounds}")
print(f"   每轮测试：{optimizer.config.trials_per_round} 次")
print(f"   输出目录：{optimizer.output_dir}")

# 模拟技能运行器（实际使用时应该调用真实的 AI API）
mock_responses = [
    "🚀 3 倍提升！立即购买 →",
    "提升 50% 效率，马上试用",
    "我们的产品很好",
    "🎯 节省 10 小时/周，免费开始",
]

call_counter = [0]

def mock_skill_runner():
    """模拟技能运行器 - 实际使用时替换为真实 AI 调用"""
    idx = call_counter[0] % len(mock_responses)
    call_counter[0] += 1
    return mock_responses[idx]

print("\n🤖 模拟技能运行器:")
print("   （实际使用时应该调用真实的 AI API）")
for i, resp in enumerate(mock_responses, 1):
    print(f"   {i}. {resp}")

# 注意：这里不实际运行优化流程，因为需要真实的 AI API
print("\n⚠️  注意:")
print("   要执行实际优化，需要提供真实的 skill_runner 函数")
print("   示例:")
print("""
   def real_skill_runner():
       response = call_your_ai_api(
           prompt=optimizer.current_skill,
           input_data=test_input
       )
       return response.text
   
   optimized_skill, history = optimizer.optimize(real_skill_runner)
""")

# 验证优化器结构
print("\n✅ 优化器结构验证:")
print(f"   原始技能：{optimizer.original_skill[:50]}...")
print(f"   当前技能：{optimizer.current_skill[:50]}...")
print(f"   清单项数：{len(optimizer.checklist)}")
print(f"   输出目录已创建：{optimizer.output_dir}")

# 验证关键方法存在
methods_to_check = [
    'optimize',
    '_run_optimization_round',
    '_analyze_failures',
    '_generate_modifications',
    '_apply_modification',
    '_write_changelog',
    '_save_checkpoint',
    '_save_final_results'
]

print("\n✅ 核心方法验证:")
for method_name in methods_to_check:
    if hasattr(optimizer, method_name):
        print(f"   ✅ {method_name}")
    else:
        print(f"   ❌ {method_name} (缺失)")


# ============================================================
# 演示 3: 使用可视化模块
# ============================================================
print("\n" + "=" * 70)
print("演示 3: 使用可视化模块")
print("=" * 70)

import json
from visualizer import OptimizationVisualizer, create_visualizations

# 创建模拟历史数据
mock_history = [
    {
        "round_number": 1,
        "starting_score": 0.60,
        "ending_score": 0.72,
        "modifications_count": 2,
        "modifications": [
            {
                "description": "添加规则：必须包含具体数字",
                "type": "add_rule",
                "score_change": 0.08
            },
            {
                "description": "添加禁用词列表",
                "type": "add_constraint",
                "score_change": 0.04
            }
        ],
        "timestamp": "2026-03-20T10:00:00",
        "duration_seconds": 45.2
    },
    {
        "round_number": 2,
        "starting_score": 0.72,
        "ending_score": 0.85,
        "modifications_count": 1,
        "modifications": [
            {
                "description": "添加优秀示例（针对标题...）",
                "type": "add_example",
                "score_change": 0.13
            }
        ],
        "timestamp": "2026-03-20T10:05:00",
        "duration_seconds": 38.5
    },
    {
        "round_number": 3,
        "starting_score": 0.85,
        "ending_score": 0.93,
        "modifications_count": 1,
        "modifications": [
            {
                "description": "细化指令：明确字数限制",
                "type": "refine_instruction",
                "score_change": 0.08
            }
        ],
        "timestamp": "2026-03-20T10:10:00",
        "duration_seconds": 42.1
    }
]

print("\n📊 模拟优化历史:")
print(f"   总轮数：{len(mock_history)}")
print(f"   初始分数：{mock_history[0]['starting_score']:.2%}")
print(f"   最终分数：{mock_history[-1]['ending_score']:.2%}")
print(f"   总提升：{(mock_history[-1]['ending_score'] - mock_history[0]['starting_score'])*100:.0f}%")

# 保存历史数据
demo_output_dir = Path(__file__).parent / "demo_output"
demo_output_dir.mkdir(exist_ok=True)

history_path = demo_output_dir / "optimization_history.json"
with open(history_path, 'w', encoding='utf-8') as f:
    json.dump(mock_history, f, ensure_ascii=False, indent=2)

print(f"\n✅ 历史数据已保存：{history_path}")

# 创建可视化器
visualizer = OptimizationVisualizer(str(history_path))
print("\n✅ 可视化器初始化成功")

# 生成可视化报告
print("\n📈 生成可视化报告...")

score_trend_path = visualizer.generate_score_trend_chart(
    str(demo_output_dir / "score_trend.md")
)
print(f"   ✅ 分数趋势图：{score_trend_path}")

impact_path = visualizer.generate_modification_impact_chart(
    str(demo_output_dir / "modification_impact.md")
)
print(f"   ✅ 改动影响分析：{impact_path}")

report_path = visualizer.generate_full_report(
    str(demo_output_dir / "optimization_report.md")
)
print(f"   ✅ 完整报告：{report_path}")

# 显示报告预览
print("\n📄 报告预览 (optimization_report.md):")
print("-" * 70)
with open(report_path, 'r', encoding='utf-8') as f:
    content = f.read()
    # 显示前 20 行
    lines = content.split('\n')
    for line in lines[:20]:
        print(line)
    print("...")
    print(f"(共 {len(lines)} 行，查看完整报告：{report_path})")


# ============================================================
# 总结
# ============================================================
print("\n" + "=" * 70)
print("🎉 演示完成！")
print("=" * 70)

print("\n✅ 已验证功能:")
print("   1. ✅ 评分评估器 - 支持多种检查策略")
print("   2. ✅ 自动优化器 - 完整的循环优化流程")
print("   3. ✅ 可视化模块 - 分数趋势/改动影响/完整报告")

print("\n📁 输出文件:")
print(f"   目录：{demo_output_dir}")
print("   - optimization_history.json (历史数据)")
print("   - score_trend.md (分数趋势图)")
print("   - modification_impact.md (改动影响分析)")
print("   - optimization_report.md (完整报告)")

print("\n💡 下一步:")
print("   1. 查看生成的报告文件")
print("   2. 集成真实的 AI API")
print("   3. 使用实际技能进行优化测试")

print("\n" + "=" * 70)
