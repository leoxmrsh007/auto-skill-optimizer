"""
可视化模块
用于生成分数趋势图表、改动影响分析和优化报告

功能：
- 分数趋势折线图
- 改动影响柱状图
- 清单项通过率热力图
- 完整优化报告（HTML/Markdown）
"""

import json
from pathlib import Path
from typing import List, Dict, Optional
from datetime import datetime


class OptimizationVisualizer:
    """优化可视化工具"""
    
    def __init__(self, history_path: str):
        """
        初始化可视化器
        
        Args:
            history_path: optimization_history.json 文件路径
        """
        self.history_path = Path(history_path)
        self.history_data = self._load_history()
    
    def _load_history(self) -> List[Dict]:
        """加载历史数据"""
        with open(self.history_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def generate_score_trend_chart(self, output_path: str = "score_trend.md"):
        """
        生成分数趋势图表（使用 Mermaid）
        
        Args:
            output_path: 输出文件路径
        """
        lines = []
        lines.append("# 📈 分数趋势图\n")
        lines.append("```mermaid\n")
        lines.append("xychart-beta\n")
        lines.append('    title "技能优化分数趋势"\n')
        lines.append('    x-axis "轮数" [')
        
        rounds = [str(d["round_number"]) for d in self.history_data]
        lines.append(", ".join(rounds))
        lines.append("]\n")
        
        lines.append('    y-axis "分数" 0.0 --> 1.0\n')
        lines.append('    line [')
        
        scores = [f'{d["ending_score"]:.2f}' for d in self.history_data]
        lines.append(", ".join(scores))
        lines.append("]\n")
        lines.append("```\n")
        
        # 添加数据表格
        lines.append("\n## 详细数据\n")
        lines.append("| 轮数 | 起始分数 | 结束分数 | 提升幅度 | 改动数量 | 耗时 (秒) |\n")
        lines.append("|------|----------|----------|----------|----------|----------|\n")
        
        prev_score = self.history_data[0]["starting_score"] if self.history_data else 0
        for d in self.history_data:
            improvement = d["ending_score"] - prev_score
            lines.append(
                f"| {d['round_number']} | {d['starting_score']:.2%} | "
                f"{d['ending_score']:.2%} | {improvement:+.2%} | "
                f"{d['modifications_count']} | {d['duration_seconds']:.1f} |\n"
            )
            prev_score = d["ending_score"]
        
        content = "\n".join(lines)
        output_file = Path(output_path)
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"📊 已生成分数趋势图：{output_file}")
        return output_file
    
    def generate_modification_impact_chart(self, output_path: str = "modification_impact.md"):
        """
        生成改动影响分析图
        
        Args:
            output_path: 输出文件路径
        """
        # 收集所有改动
        all_modifications = []
        for round_data in self.history_data:
            for mod in round_data["modifications"]:
                all_modifications.append({
                    "round": round_data["round_number"],
                    "description": mod["description"],
                    "type": mod["type"],
                    "score_change": mod["score_change"]
                })
        
        lines = []
        lines.append("# 🔧 改动影响分析\n")
        lines.append(f"**总改动数**: {len(all_modifications)}\n\n")
        
        # 按影响排序
        sorted_mods = sorted(all_modifications, key=lambda x: x["score_change"], reverse=True)
        
        lines.append("## 改动效果排名\n")
        lines.append("| 排名 | 轮数 | 改动描述 | 类型 | 分数变化 |\n")
        lines.append("|------|------|----------|------|----------|\n")
        
        for i, mod in enumerate(sorted_mods, 1):
            emoji = "✅" if mod["score_change"] >= 0.02 else "⚠️" if mod["score_change"] >= 0 else "❌"
            lines.append(
                f"| {i} | {mod['round']} | {mod['description'][:40]}... | "
                f"{mod['type']} | {emoji} {mod['score_change']:+.2%} |\n"
            )
        
        # 按类型统计
        lines.append("\n## 按类型统计\n")
        type_stats = {}
        for mod in all_modifications:
            t = mod["type"]
            if t not in type_stats:
                type_stats[t] = {"count": 0, "total_impact": 0}
            type_stats[t]["count"] += 1
            type_stats[t]["total_impact"] += mod["score_change"]
        
        lines.append("| 改动类型 | 数量 | 平均影响 |\n")
        lines.append("|----------|------|----------|\n")
        
        for t, stats in sorted(type_stats.items(), key=lambda x: x[1]["total_impact"], reverse=True):
            avg_impact = stats["total_impact"] / stats["count"] if stats["count"] > 0 else 0
            lines.append(f"| {t} | {stats['count']} | {avg_impact:+.2%} |\n")
        
        content = "\n".join(lines)
        output_file = Path(output_path)
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"🔧 已生成改动影响分析：{output_file}")
        return output_file
    
    def generate_full_report(self, output_path: str = "optimization_report.md"):
        """
        生成完整优化报告
        
        Args:
            output_path: 输出文件路径
        """
        if not self.history_data:
            print("❌ 无历史数据")
            return
        
        lines = []
        lines.append("# 🎯 技能优化完整报告\n")
        lines.append(f"**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        # 整体摘要
        first_round = self.history_data[0]
        last_round = self.history_data[-1]
        
        lines.append("## 📊 整体表现\n")
        lines.append(f"- **初始分数**: {first_round['starting_score']:.2%}")
        lines.append(f"- **最终分数**: {last_round['ending_score']:.2%}")
        lines.append(f"- **总提升**: {last_round['ending_score'] - first_round['starting_score']:.2%}")
        lines.append(f"- **总轮数**: {len(self.history_data)}")
        lines.append(f"- **接受改动**: {sum(d['modifications_count'] for d in self.history_data)}")
        
        total_duration = sum(d["duration_seconds"] for d in self.history_data)
        lines.append(f"- **总耗时**: {total_duration:.1f}秒 ({total_duration/60:.1f}分钟)\n")
        
        # 关键洞察
        lines.append("\n## 💡 关键洞察\n")
        
        # 找出最大的单轮提升
        max_improvement = 0
        best_round = None
        for d in self.history_data:
            improvement = d["ending_score"] - d["starting_score"]
            if improvement > max_improvement:
                max_improvement = improvement
                best_round = d
        
        if best_round:
            lines.append(f"- **最大单轮提升**: Round {best_round['round_number']} (+{max_improvement:.2%})")
        
        # 计算平均提升
        avg_improvement = (last_round["ending_score"] - first_round["starting_score"]) / len(self.history_data)
        lines.append(f"- **平均每轮提升**: {avg_improvement:.2%}")
        
        # 找出最有效的改动类型
        type_impacts = {}
        for d in self.history_data:
            for mod in d["modifications"]:
                t = mod["type"]
                if t not in type_impacts:
                    type_impacts[t] = []
                type_impacts[t].append(mod["score_change"])
        
        if type_impacts:
            best_type = max(type_impacts.items(), key=lambda x: sum(x[1])/len(x[1]))
            avg_impact = sum(best_type[1]) / len(best_type[1])
            lines.append(f"- **最有效改动类型**: {best_type[0]} (平均 +{avg_impact:.2%})\n")
        
        # 逐轮详情
        lines.append("\n## 🔄 逐轮详情\n")
        
        for d in self.history_data:
            improvement = d["ending_score"] - d["starting_score"]
            status = "✅" if improvement >= 0.02 else "⚠️" if improvement >= 0 else "❌"
            
            lines.append(f"### Round {d['round_number']} {status}\n")
            lines.append(f"- **分数**: {d['starting_score']:.2%} → {d['ending_score']:.2%} ({improvement:+.2%})")
            lines.append(f"- **改动数**: {d['modifications_count']}")
            lines.append(f"- **耗时**: {d['duration_seconds']:.1f}秒\n")
            
            if d["modifications"]:
                lines.append("**接受的改动**:\n")
                for mod in d["modifications"]:
                    lines.append(f"- {mod['description']} ({mod['score_change']:+.2%})")
                lines.append("")
        
        # 建议
        lines.append("\n## 📋 优化建议\n")
        
        if last_round["ending_score"] >= 0.95:
            lines.append("✅ **已达到优秀水平！** 可以考虑：")
            lines.append("- 将此技能应用到实际场景验证效果")
            lines.append("- 总结优化模式，应用到其他类似技能")
            lines.append("- 定期重新评估，防止性能退化\n")
        elif last_round["ending_score"] >= 0.85:
            lines.append("⚠️ **表现良好，仍有提升空间**：")
            lines.append("- 检查评分清单是否有漏洞")
            lines.append("- 考虑增加更多针对性的清单项")
            lines.append("- 尝试不同的改动策略\n")
        else:
            lines.append("❌ **需要进一步优化**：")
            lines.append("- 重新设计评分清单，确保问题具体明确")
            lines.append("- 分析失败案例，找出根本原因")
            lines.append("- 考虑是否需要重写技能基础架构\n")
        
        content = "\n".join(lines)
        output_file = Path(output_path)
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"📄 已生成完整报告：{output_file}")
        return output_file


def create_visualizations(output_dir: str):
    """
    一键生成所有可视化内容
    
    Args:
        output_dir: optimization_history.json 所在目录
    """
    output_path = Path(output_dir)
    history_file = output_path / "optimization_history.json"
    
    if not history_file.exists():
        print(f"❌ 找不到历史文件：{history_file}")
        return
    
    visualizer = OptimizationVisualizer(str(history_file))
    
    # 生成所有图表
    visualizer.generate_score_trend_chart(str(output_path / "score_trend.md"))
    visualizer.generate_modification_impact_chart(str(output_path / "modification_impact.md"))
    visualizer.generate_full_report(str(output_path / "optimization_report.md"))
    
    print("\n✅ 所有可视化内容已生成！")


# 命令行入口
if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        output_dir = sys.argv[1]
    else:
        output_dir = "./optimization_output"
    
    create_visualizations(output_dir)
