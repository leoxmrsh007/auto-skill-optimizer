"""
自动优化引擎
基于 Karpathy autoresearch 和 Ole Lehmann 的方法实现

核心逻辑：
1. 分析当前技能的失败案例
2. 生成改进假设
3. 应用小改动并测试
4. 保留有效改进，回滚无效尝试
5. 循环直到达到目标分数
"""

import json
import os
from datetime import datetime
from typing import List, Dict, Tuple, Optional, Callable
from dataclasses import dataclass, field
from pathlib import Path

from evaluator import (
    CheckListEvaluator, 
    EvaluationResult, 
    ChecklistItem,
    create_checklist_from_questions
)


@dataclass
class Modification:
    """一次改动"""
    description: str
    modification_type: str  # add_rule, add_example, refine_instruction, add_constraint
    before_text: str
    after_text: str
    impact_score: float = 0.0  # 预期影响分数
    actual_score_change: float = 0.0  # 实际分数变化


@dataclass
class OptimizationRound:
    """一轮优化的结果"""
    round_number: int
    starting_score: float
    modifications_tried: List[Modification]
    accepted_modifications: List[Modification]
    ending_score: float
    timestamp: str
    duration_seconds: float


@dataclass
class OptimizationConfig:
    """优化配置"""
    target_score: float = 0.95  # 目标分数
    max_rounds: int = 50  # 最大轮数
    trials_per_round: int = 10  # 每轮测试次数
    min_improvement: float = 0.02  # 最小改进幅度（2%）
    max_modifications_per_round: int = 3  # 每轮最多尝试的改动数
    patience: int = 5  # 连续多少轮无改进则停止
    save_interval: int = 5  # 每多少轮保存一次检查点


class AutoSkillOptimizer:
    """自动技能优化器"""
    
    def __init__(
        self,
        skill_prompt: str,
        checklist: List[str],
        config: Optional[OptimizationConfig] = None,
        output_dir: str = "./optimization_output"
    ):
        """
        初始化优化器
        
        Args:
            skill_prompt: 要优化的技能 prompt
            checklist: 评分清单问题列表
            config: 优化配置
            output_dir: 输出目录
        """
        self.original_skill = skill_prompt
        self.current_skill = skill_prompt
        self.checklist = create_checklist_from_questions(checklist)
        self.config = config or OptimizationConfig()
        self.output_dir = Path(output_dir)
        
        # 创建评估器
        self.evaluator = CheckListEvaluator(self.checklist)
        
        # 优化历史
        self.history: List[OptimizationRound] = []
        self.best_score = 0.0
        self.best_skill = skill_prompt
        
        # 创建输出目录
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # 日志文件
        self.changelog_path = self.output_dir / "changelog.md"
        self.results_path = self.output_dir / "results.tsv"
        
        print(f"🎯 优化器已初始化")
        print(f"   目标分数：{self.config.target_score:.2%}")
        print(f"   清单项数：{len(self.checklist)}")
        print(f"   输出目录：{self.output_dir.absolute()}")
    
    def optimize(
        self,
        skill_runner: Callable[[], str],
        progress_callback: Optional[Callable[[int, float, float], None]] = None
    ) -> Tuple[str, List[OptimizationRound]]:
        """
        执行优化循环
        
        Args:
            skill_runner: 运行技能的函数，返回输出文本
            progress_callback: 进度回调函数 (round, score, improvement)
            
        Returns:
            (optimized_skill, optimization_history)
        """
        print("\n🚀 开始优化流程...\n")
        
        # Step 1: 计算 baseline 分数
        print("📊 计算 baseline 分数...")
        baseline_score, _, _ = self.evaluator.run_multiple_trials(
            skill_runner, 
            n_trials=self.config.trials_per_round
        )
        self.best_score = baseline_score
        print(f"   Baseline 分数：{baseline_score:.2%}\n")
        
        if baseline_score >= self.config.target_score:
            print("✅ 已达到目标分数，无需优化！")
            return self.current_skill, self.history
        
        # Step 2: 优化循环
        round_num = 0
        no_improvement_count = 0
        
        while (
            round_num< self.config.max_rounds and
            self.best_score < self.config.target_score and
            no_improvement_count < self.config.patience
        ):
            round_num += 1
            print(f"\n{'='*60}")
            print(f"🔄 第 {round_num} 轮优化")
            print(f"   当前分数：{self.best_score:.2%}")
            print(f"   目标分数：{self.config.target_score:.2%}")
            print(f"{'='*60}\n")
            
            start_time = datetime.now()
            
            # 执行一轮优化
            round_result = self._run_optimization_round(
                round_num, 
                skill_runner
            )
            
            self.history.append(round_result)
            
            # 更新最佳分数
            if round_result.ending_score > self.best_score:
                improvement = round_result.ending_score - self.best_score
                self.best_score = round_result.ending_score
                self.best_skill = self.current_skill
                no_improvement_count = 0
                
                print(f"\n✅ 改进！分数提升 {improvement:.2%}")
                print(f"   新分数：{self.best_score:.2%}")
                
                if progress_callback:
                    progress_callback(round_num, self.best_score, improvement)
            else:
                no_improvement_count += 1
                print(f"\n⚠️  本轮无改进 ({no_improvement_count}/{self.config.patience})")
            
            # 定期保存
            if round_num % self.config.save_interval == 0:
                self._save_checkpoint(round_num)
            
            # 计算耗时
            duration = (datetime.now() - start_time).total_seconds()
            self.history[-1].duration_seconds = duration
            print(f"   耗时：{duration:.1f}秒")
        
        # Step 3: 完成优化
        print(f"\n{'='*60}")
        print("🎉 优化完成！")
        print(f"{'='*60}")
        print(f"   初始分数：{baseline_score:.2%}")
        print(f"   最终分数：{self.best_score:.2%}")
        print(f"   总提升：{self.best_score - baseline_score:.2%}")
        print(f"   总轮数：{round_num}")
        print(f"   接受改动：{sum(len(r.accepted_modifications) for r in self.history)}\n")
        
        # 保存最终结果
        self._save_final_results()
        
        return self.best_skill, self.history
    
    def _run_optimization_round(
        self,
        round_num: int,
        skill_runner: Callable[[], str]
    ) -> OptimizationRound:
        """执行一轮优化"""
        
        starting_score = self.best_score
        modifications_tried = []
        accepted_modifications = []
        
        # Step 1: 分析失败案例
        print("🔍 分析失败案例...")
        failure_patterns = self._analyze_failures(skill_runner)
        
        # Step 2: 生成改进假设
        print("💡 生成改进假设...")
        modification_candidates = self._generate_modifications(
            failure_patterns,
            max_count=self.config.max_modifications_per_round
        )
        
        # Step 3: 尝试每个改动
        for i, mod in enumerate(modification_candidates, 1):
            print(f"\n   尝试改动 {i}/{len(modification_candidates)}: {mod.description}")
            
            # 应用改动
            candidate_skill = self._apply_modification(self.current_skill, mod)
            
            # 创建临时 runner
            def make_runner(new_skill: str):
                # 这里需要根据实际情况调整 skill_runner
                # 简化示例：假设 skill_runner 会使用新的 skill prompt
                return skill_runner()
            
            # 测试验证
            new_score, std_dev, _ = self.evaluator.run_multiple_trials(
                make_runner(candidate_skill),
                n_trials=self.config.trials_per_round
            )
            
            mod.actual_score_change = new_score - starting_score
            
            print(f"      测试结果：{new_score:.2%} (±{std_dev:.2%})")
            print(f"      分数变化：{mod.actual_score_change:+.2%}")
            
            # 决策：是否接受改动
            if mod.actual_score_change >= self.config.min_improvement:
                print(f"      ✅ 接受改动")
                self.current_skill = candidate_skill
                accepted_modifications.append(mod)
            else:
                print(f"      ❌ 拒绝改动")
            
            modifications_tried.append(mod)
        
        # 如果没有接受的改动，回滚到最佳版本
        if not accepted_modifications:
            self.current_skill = self.best_skill
        
        ending_score = self.best_score if not accepted_modifications else (
            starting_score + max(m.actual_score_change for m in accepted_modifications)
        )
        
        return OptimizationRound(
            round_number=round_num,
            starting_score=starting_score,
            modifications_tried=modifications_tried,
            accepted_modifications=accepted_modifications,
            ending_score=ending_score,
            timestamp=datetime.now().isoformat(),
            duration_seconds=0.0
        )
    
    def _analyze_failures(
        self,
        skill_runner: Callable[[], str]
    ) -> Dict[int, List[str]]:
        """
        分析失败案例
        
        Returns:
            Dict[清单项索引，失败输出列表]
        """
        # 运行多次测试收集失败案例
        _, _, results = self.evaluator.run_multiple_trials(
            skill_runner,
            n_trials=self.config.trials_per_round
        )
        
        failure_patterns: Dict[int, List[str]] = {}
        
        for result in results:
            for failed_idx in result.failed_items:
                if failed_idx not in failure_patterns:
                    failure_patterns[failed_idx] = []
                failure_patterns[failed_idx].append(result.output_text)
        
        # 输出分析摘要
        for idx, outputs in failure_patterns.items():
            question = self.checklist[idx].question
            print(f"   - 清单项 {idx}: \"{question}\" 失败 {len(outputs)} 次")
        
        return failure_patterns
    
    def _generate_modifications(
        self,
        failure_patterns: Dict[int, List[str]],
        max_count: int = 3
    ) -> List[Modification]:
        """
        根据失败模式生成改进建议
        
        这是核心的智能部分，可以使用 LLM 来生成改进建议
        这里提供规则化的实现
        """
        modifications = []
        
        for failed_idx, failed_outputs in failure_patterns.items():
            question = self.checklist[failed_idx].question
            
            # 策略 1: 添加具体规则
            if "是否包含" in question:
                expected = self._extract_expected_content(question)
                mod = Modification(
                    description=f"添加规则：必须包含{expected}",
                    modification_type="add_rule",
                    before_text="",
                    after_text=f"【重要规则】输出中必须包含：{expected}"
                )
                modifications.append(mod)
            
            # 策略 2: 添加禁用词列表
            elif "是否避免" in question:
                forbidden = self._extract_forbidden_words(question)
                mod = Modification(
                    description=f"添加禁用词列表：{', '.join(forbidden[:5])}...",
                    modification_type="add_constraint",
                    before_text="",
                    after_text=f"【禁止使用】以下词汇不得使用：{', '.join(forbidden)}"
                )
                modifications.append(mod)
            
            # 策略 3: 添加示例
            elif len(failed_outputs) > 0:
                good_example = self._generate_good_example(
                    self.checklist[failed_idx],
                    failed_outputs[0]
                )
                mod = Modification(
                    description=f"添加优秀示例（针对：{question[:30]}...）",
                    modification_type="add_example",
                    before_text="",
                    after_text=f"【优秀示例】\n{good_example}"
                )
                modifications.append(mod)
            
            if len(modifications) >= max_count:
                break
        
        return modifications
    
    def _extract_expected_content(self, question: str) -> str:
        """从问题中提取期望的内容"""
        # 简化实现
        if "数字" in question:
            return "具体数字或数据"
        elif "结果" in question:
            return "可量化的结果"
        elif "痛点" in question:
            return "具体痛点场景"
        return "相关内容"
    
    def _extract_forbidden_words(self, question: str) -> List[str]:
        """从问题中提取禁用词"""
        if ":" in question:
            words_part = question.split(":")[1]
            return [
                w.strip().lower().rstrip('?')
                for w in words_part.replace("?", "").split(",")
            ]
        return []
    
    def _generate_good_example(
        self,
        item: ChecklistItem,
        bad_output: str
    ) -> str:
        """根据清单项生成优秀示例"""
        # 这里应该用 LLM 生成，简化实现返回占位符
        return "[优秀示例待生成]"
    
    def _apply_modification(
        self,
        skill_prompt: str,
        modification: Modification
    ) -> str:
        """应用改动到 skill prompt"""
        
        # 策略：将改动添加到 prompt 的适当位置
        
        if modification.modification_type == "add_rule":
            # 在指令部分添加规则
            return f"{skill_prompt}\n\n{modification.after_text}"
        
        elif modification.modification_type == "add_example":
            # 在示例部分添加
            if "示例" in skill_prompt or "Example" in skill_prompt:
                return f"{skill_prompt}\n{modification.after_text}"
            else:
                return f"{skill_prompt}\n\n【示例】\n{modification.after_text}"
        
        elif modification.modification_type == "add_constraint":
            # 在约束部分添加
            if "限制" in skill_prompt or "不要" in skill_prompt:
                return f"{skill_prompt}\n{modification.after_text}"
            else:
                return f"{skill_prompt}\n\n{modification.after_text}"
        
        elif modification.modification_type == "refine_instruction":
            # 替换原有指令
            return skill_prompt.replace(
                modification.before_text,
                modification.after_text
            )
        
        # 默认：追加到末尾
        return f"{skill_prompt}\n\n{modification.after_text}"
    
    def _save_checkpoint(self, round_num: int):
        """保存检查点"""
        checkpoint_path = self.output_dir / f"checkpoint_round_{round_num}.json"
        
        data = {
            "round_number": round_num,
            "best_score": self.best_score,
            "best_skill": self.best_skill,
            "history_length": len(self.history)
        }
        
        with open(checkpoint_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        print(f"💾 已保存检查点：{checkpoint_path}")
    
    def _save_final_results(self):
        """保存最终结果"""
        
        # 1. 保存优化后的技能
        skill_path = self.output_dir / "optimized_skill.md"
        with open(skill_path, 'w', encoding='utf-8') as f:
            f.write(self.best_skill)
        print(f"💾 已保存优化后的技能：{skill_path}")
        
        # 2. 保存变更日志
        self._write_changelog()
        print(f"💾 已保存变更日志：{self.changelog_path}")
        
        # 3. 保存结果 TSV
        if self.evaluator.evaluation_history:
            self.evaluator.save_results(
                self.evaluator.evaluation_history,
                self.results_path
            )
            print(f"💾 已保存结果数据：{self.results_path}")
        
        # 4. 保存完整历史 JSON
        history_path = self.output_dir / "optimization_history.json"
        history_data = []
        for round_result in self.history:
            history_data.append({
                "round_number": round_result.round_number,
                "starting_score": round_result.starting_score,
                "ending_score": round_result.ending_score,
                "modifications_count": len(round_result.accepted_modifications),
                "modifications": [
                    {
                        "description": m.description,
                        "type": m.modification_type,
                        "score_change": m.actual_score_change
                    }
                    for m in round_result.accepted_modifications
                ],
                "timestamp": round_result.timestamp,
                "duration_seconds": round_result.duration_seconds
            })
        
        with open(history_path, 'w', encoding='utf-8') as f:
            json.dump(history_data, f, ensure_ascii=False, indent=2)
        print(f"💾 已保存完整历史：{history_path}")
    
    def _write_changelog(self):
        """编写变更日志"""
        lines = []
        lines.append("# 📝 技能优化变更日志\n")
        lines.append(f"**初始技能**: Baseline 分数 {self.history[0].starting_score:.2%}\n")
        lines.append(f"**最终技能**: {self.best_score:.2%}\n")
        lines.append(f"**总提升**: {self.best_score - self.history[0].starting_score:.2%}\n")
        lines.append(f"**总轮数**: {len(self.history)}\n")
        lines.append(f"**接受改动**: {sum(len(r.accepted_modifications) for r in self.history)}\n\n")
        
        for round_result in self.history:
            if not round_result.accepted_modifications:
                continue
            
            lines.append(f"## Round {round_result.round_number}\n")
            lines.append(f"**分数**: {round_result.starting_score:.2%} → {round_result.ending_score:.2%}\n")
            lines.append(f"**耗时**: {round_result.duration_seconds:.1f}秒\n\n")
            
            for mod in round_result.accepted_modifications:
                lines.append(f"### ✅ {mod.description}\n")
                lines.append(f"**类型**: {mod.modification_type}\n")
                lines.append(f"**分数变化**: {mod.actual_score_change:+.2%}\n\n")
                if mod.after_text:
                    lines.append(f"**添加内容**:\n```markdown\n{mod.after_text}\n```\n\n")
            
            lines.append("---\n\n")
        
        changelog_content = "\n".join(lines)
        with open(self.changelog_path, 'w', encoding='utf-8') as f:
            f.write(changelog_content)


# 使用示例
if __name__ == "__main__":
    # 示例：优化一个落地页文案技能
    sample_skill = """
你是一位专业的落地页文案写手。
请为产品撰写吸引人的落地页文案。
要求：简洁、有说服力、突出价值主张。
"""
    
    sample_checklist = [
        "标题是否包含具体数字或可量化的结果？",
        "文案是否避免以下 buzzwords: revolutionary, synergy, cutting-edge?",
        "CTA 按钮是否使用具体动词短语？（避免'了解更多'）",
        "第一行是否以具体痛点场景开场？",
        "总文案长度是否在 150 词以内？"
    ]
    
    # 注意：实际使用时需要提供真实的 skill_runner 函数
    # 这里仅作为结构演示
    print("Auto Skill Optimizer 已就绪")
    print("使用方法参考 README.md 和 QUICKSTART.md")
        
        with open(history_path, 'w', encoding='utf-8') as f:
            json.dump(history_data, f, ensure_ascii=False, indent=2)
        print(f"💾 已保存优化历史：{history_path}")
    
    def _write_changelog(self):
        """编写变更日志"""
        lines = []
        lines.append("# 📝 技能优化变更日志\n")
        lines.append(f"**原始技能**: {len(self.original_skill)} 字符\n")
        lines.append(f"**优化后技能**: {len(self.best_skill)} 字符\n")
        lines.append(f"**初始分数**: {self.history[0].starting_score:.2%}（如果有的话）\n")
        lines.append(f"**最终分数**: {self.best_score:.2%}\n")
        lines.append(f"**总轮数**: {len(self.history)}\n")
        lines.append(f"**总改进**: {self.best_score - (self.history[0].starting_score if self.history else 0):.2%}\n")
        
        lines.append("\n---\n\n")
        lines.append("## 逐轮变更记录\n")
        
        for round_result in self.history:
            lines.append(f"\n### 第 {round_result.round_number} 轮\n")
            lines.append(f"**起始分数**: {round_result.starting_score:.2%}\n")
            lines.append(f"**结束分数**: {round_result.ending_score:.2%}\n")
            lines.append(f"**耗时**: {round_result.duration_seconds:.1f}秒\n")
            
            if round_result.accepted_modifications:
                lines.append("\n**接受的改动**:\n")
                for i, mod in enumerate(round_result.accepted_modifications, 1):
                    lines.append(f"{i}. **{mod.description}**")
                    lines.append(f"   - 类型：{mod.modification_type}")
                    lines.append(f"   - 分数变化：{mod.actual_score_change:+.2%}\n")
            else:
                lines.append("\n⚠️  本轮无接受的改动\n")
            
            lines.append("\n---\n")
        
        with open(self.changelog_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))


# 使用示例
if __name__ == "__main__":
    # 示例：优化一个落地页文案技能
    sample_skill = """
你是一位专业的落地页文案写手。
请为产品撰写吸引人的落地页文案。
要求：简洁、有说服力、突出价值主张。
"""
    
    checklist = [
        "标题是否包含具体数字或可量化的结果？",
        "文案是否避免以下 buzzwords: revolutionary, synergy, cutting-edge?",
        "CTA 按钮是否使用具体动词短语？",
        "第一行是否以具体痛点场景开场？",
        "总文案长度是否在 150 词以内？"
    ]
    
    optimizer = AutoSkillOptimizer(
        skill_prompt=sample_skill,
        checklist=checklist,
        config=OptimizationConfig(
            target_score=0.90,
            max_rounds=10,
            trials_per_round=5
        ),
        output_dir="./demo_optimization"
    )
    
    # 模拟 skill runner
    def mock_runner():
        return "示例输出内容"
    
    # 执行优化
    optimized_skill, history = optimizer.optimize(mock_runner)
    print("\n优化完成！")
