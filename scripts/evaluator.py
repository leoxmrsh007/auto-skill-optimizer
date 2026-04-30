"""
评分评估器模块
基于 Karpathy autoresearch 和 Ole Lehmann 的方法实现

功能：
- 根据评分清单评估技能输出质量
- 计算通过率和详细指标
- 生成可视化报告
"""

import json
from datetime import datetime
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass


@dataclass
class ChecklistItem:
    """评分清单项"""
    question: str
    category: str = "general"  # general, content, style, format
    weight: float = 1.0  # 权重，用于重要程度不同的检查项


@dataclass
class EvaluationResult:
    """单次评估结果"""
    output_text: str
    passed_items: List[int]  # 通过的清单项索引
    failed_items: List[int]  # 失败的清单项索引
    score: float  # 0-1 之间的分数
    timestamp: str
    trial_number: int
    
    @property
    def pass_rate(self) -> float:
        """通过率"""
        total = len(self.passed_items) + len(self.failed_items)
        return len(self.passed_items) / total if total > 0 else 0.0


@dataclass
class RoundResult:
    """一轮测试的结果"""
    round_number: int
    skill_version: str
    modifications: List[str]  # 本次改动的描述
    trials: List[EvaluationResult]
    average_score: float
    std_deviation: float
    timestamp: str


class CheckListEvaluator:
    """评分清单评估器"""
    
    def __init__(self, checklist: List[ChecklistItem]):
        """
        初始化评估器
        
        Args:
            checklist: 评分清单列表
        """
        self.checklist = checklist
        self.evaluation_history: List[EvaluationResult] = []
    
    def evaluate_output(
        self, 
        output_text: str, 
        llm_judge_prompt: Optional[str] = None
    ) -> EvaluationResult:
        """
        评估单个输出
        
        Args:
            output_text: 技能的输出文本
            llm_judge_prompt: 可选的 LLM 判断提示词模板
            
        Returns:
            EvaluationResult: 评估结果
        """
        passed = []
        failed = []
        
        for idx, item in enumerate(self.checklist):
            # 使用规则引擎或 LLM 来判断是否通过
            is_passed = self._check_item(output_text, item)
            
            if is_passed:
                passed.append(idx)
            else:
                failed.append(idx)
        
        # 计算加权分数
        total_weight = sum(item.weight for item in self.checklist)
        passed_weight = sum(
            self.checklist[idx].weight for idx in passed
        )
        
        score = passed_weight / total_weight if total_weight > 0 else 0.0
        
        result = EvaluationResult(
            output_text=output_text,
            passed_items=passed,
            failed_items=failed,
            score=score,
            timestamp=datetime.now().isoformat(),
            trial_number=len(self.evaluation_history) + 1
        )
        
        self.evaluation_history.append(result)
        return result
    
    def _check_item(
        self, 
        output_text: str, 
        item: ChecklistItem
    ) -> bool:
        """
        检查单个清单项
        
        这里可以实现多种检查策略：
        1. 关键词匹配（快速、确定）
        2. 正则表达式（结构化检查）
        3. LLM 判断（灵活、需要 API）
        
        Args:
            output_text: 输出文本
            item: 清单项
            
        Returns:
            bool: 是否通过检查
        """
        question = item.question.lower()
        
        # 策略 1: 关键词匹配（适用于简单检查）
        if "是否包含" in question or "是否有" in question:
            # 提取期望的关键词
            keywords = self._extract_keywords(question)
            return any(kw in output_text.lower() for kw in keywords)
        
        # 策略 2: 负面清单检查
        if "是否避免" in question or "是否不包含" in question:
            forbidden_words = self._extract_forbidden_words(question)
            return not any(word in output_text.lower() for word in forbidden_words)
        
        # 策略 3: 长度检查
        if "长度" in question or "字数" in question or "词以内" in question:
            max_length = self._extract_length_limit(question)
            if max_length:
                return len(output_text.split())<= max_length
        
        # 策略 4: 格式检查
        if "格式" in question or "结构" in question:
            return self._check_format(output_text, question)
        
        # 默认：需要 LLM 判断（返回 True 作为占位符）
        # 实际使用时应该调用 LLM API
        print(f"⚠️  清单项需要 LLM 判断：{question}")
        return True
    
    def _extract_keywords(self, question: str) -> List[str]:
        """从问题中提取期望的关键词"""
        # 简化实现，实际应该用 NLP 或规则
        if "数字" in question or "结果" in question:
            # 检查是否包含数字
            import re
            return re.findall(r'\d+', question) or ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9']
        return []
    
    def _extract_forbidden_words(self, question: str) -> List[str]:
        """从问题中提取禁用词汇"""
        # 示例：提取冒号后的词汇列表
        if ":" in question:
            words_part = question.split(":")[1]
            return [w.strip().lower() for w in words_part.replace("?", "").split(",")]
        return []
    
    def _extract_length_limit(self, question: str) -> Optional[int]:
        """从问题中提取长度限制"""
        import re
        match = re.search(r'(\d+)\s*(?:词 | 字 | 个字符)', question)
        return int(match.group(1)) if match else None
    
    def _check_format(self, output_text: str, question: str) -> bool:
        """检查格式要求"""
        # 示例：检查是否包含标题
        if "标题" in question:
            lines = output_text.strip().split('\n')
            return len(lines) > 0 and len(lines[0])< 100
        
        # 示例：检查是否包含列表
        if "列表" in question or "要点" in question:
            return '-' in output_text or '*' in output_text or '•' in output_text
        
        return True
    
    def run_multiple_trials(
        self,
        skill_function,
        n_trials: int = 10
    ) -> Tuple[float, float, List[EvaluationResult]]:
        """
        运行多次测试
        
        Args:
            skill_function: 技能函数，返回输出文本
            n_trials: 测试次数
            
        Returns:
            (average_score, std_deviation, results)
        """
        results = []
        scores = []
        
        for i in range(n_trials):
            try:
                output = skill_function()
                result = self.evaluate_output(output)
                results.append(result)
                scores.append(result.score)
            except Exception as e:
                print(f"❌ Trial {i+1} failed: {e}")
                # 失败计为 0 分
                scores.append(0.0)
        
        avg_score = sum(scores) / len(scores) if scores else 0.0
        std_dev = (sum((s - avg_score) ** 2 for s in scores) / len(scores)) ** 0.5 if scores else 0.0
        
        return avg_score, std_dev, results
    
    def generate_report(self, results: List[EvaluationResult]) -> str:
        """
        生成评估报告
        
        Args:
            results: 评估结果列表
            
        Returns:
            str: Markdown 格式的报告
        """
        if not results:
            return "暂无评估数据"
        
        report = []
        report.append("# 📊 评估报告\n")
        report.append(f"**评估时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        report.append(f"**样本数量**: {len(results)}\n")
        
        # 整体统计
        avg_score = sum(r.score for r in results) / len(results)
        min_score = min(r.score for r in results)
        max_score = max(r.score for r in results)
        
        report.append("\n## 整体表现\n")
        report.append(f"- 平均分数：**{avg_score:.2%}**")
        report.append(f"- 最低分数：{min_score:.2%}")
        report.append(f"- 最高分数：{max_score:.2%}\n")
        
        # 清单项统计
        report.append("\n## 清单项通过率\n")
        for idx, item in enumerate(self.checklist):
            passed_count = sum(1 for r in results if idx in r.passed_items)
            pass_rate = passed_count / len(results)
            status = "✅" if pass_rate >= 0.9 else "⚠️" if pass_rate >= 0.7 else "❌"
            report.append(f"{status} **{item.question}**: {pass_rate:.2%} ({passed_count}/{len(results)})")
        
        # 失败案例分析
        report.append("\n## 典型失败案例\n")
        failed_results = [r for r in results if r.score < 0.8]
        if failed_results:
            for i, result in enumerate(failed_results[:3], 1):  # 只显示前 3 个
                report.append(f"\n### 案例 {i}\n")
                report.append(f"**分数**: {result.score:.2%}\n")
                report.append("**未通过项**:\n")
                for idx in result.failed_items:
                    report.append(f"- {self.checklist[idx].question}")
                report.append(f"\n**输出内容**:\n```\n{result.output_text[:200]}...\n```\n")
        else:
            report.append("所有案例均表现良好！\n")
        
        return "\n".join(report)
    
    def save_results(self, results: List[EvaluationResult], filepath: str):
        """保存结果到 TSV 文件"""
        with open(filepath, 'w', encoding='utf-8') as f:
            # 表头
            headers = [
                'timestamp', 'trial_number', 'score', 
                'passed_count', 'failed_count', 'output_preview'
            ]
            f.write('\t'.join(headers) + '\n')
            
            # 数据行
            for result in results:
                row = [
                    result.timestamp,
                    str(result.trial_number),
                    f"{result.score:.4f}",
                    str(len(result.passed_items)),
                    str(len(result.failed_items)),
                    result.output_text[:100].replace('\t', ' ').replace('\n', ' ')
                ]
                f.write('\t'.join(row) + '\n')


def create_checklist_from_questions(questions: List[str]) -> List[ChecklistItem]:
    """
    从问题列表创建评分清单
    
    Args:
        questions: 是/否问题列表
        
    Returns:
        List[ChecklistItem]: 评分清单
    """
    return [
        ChecklistItem(question=q, category="general", weight=1.0)
        for q in questions
    ]


# 使用示例
if __name__ == "__main__":
    # 示例：创建一个落地页文案的评分清单
    checklist = create_checklist_from_questions([
        "标题是否包含具体数字或可量化的结果？",
        "文案是否避免以下 buzzwords: revolutionary, synergy, cutting-edge?",
        "CTA 按钮是否使用具体动词短语？（避免'了解更多'）",
        "第一行是否以具体痛点场景开场？",
        "总文案长度是否在 150 词以内？"
    ])
    
    evaluator = CheckListEvaluator(checklist)
    
    # 示例输出
    sample_output = """
    🚀 3 倍提升转化率！
    
    厌倦了平庸的落地页效果？我们的客户平均在 30 天内看到 3 倍转化提升。
    
    立即开始免费试用 →
    """
    
    result = evaluator.evaluate_output(sample_output)
    print(f"得分：{result.score:.2%}")
    print(f"通过项：{len(result.passed_items)}/{len(checklist)}")
