import json
from pathlib import Path
from datasets import Dataset
from ragas import evaluate
from ragas.metrics import (
    faithfulness,
    answer_relevancy,
    context_precision,
    context_recall,
    context_entity_recall,
    answer_correctness,
    context_relevancy
)


class RAGASEvaluator:
    """完整的RAGAS评估器 - 包含所有7个指标"""
    
    # 指标说明
    METRICS_INFO = {
        "faithfulness": {
            "name": "忠实度",
            "description": "答案是否基于检索的上下文，无幻觉",
            "requires": ["question", "answer", "contexts"]
        },
        "answer_relevancy": {
            "name": "答案相关性",
            "description": "答案是否真正回答了问题",
            "requires": ["question", "answer", "contexts"]
        },
        "context_precision": {
            "name": "上下文精确度",
            "description": "检索到的文档中相关信息占比",
            "requires": ["question", "contexts", "ground_truth"]
        },
        "context_recall": {
            "name": "上下文召回率 ⭐",
            "description": "是否检索到所有相关信息",
            "requires": ["question", "contexts", "ground_truth"]
        },
        "context_entity_recall": {
            "name": "实体召回",
            "description": "关键实体（地名、人名等）是否完整",
            "requires": ["question", "contexts", "ground_truth"]
        },
        "answer_correctness": {
            "name": "答案正确性 ⭐",
            "description": "答案与参考答案的匹配度",
            "requires": ["question", "answer", "ground_truth"]
        },
        "context_relevancy": {
            "name": "上下文相关性",
            "description": "检索的上下文与问题的相关程度",
            "requires": ["question", "contexts"]
        }
    }
    
    def __init__(self, agent):
        self.agent = agent

    def _resolve_ground_truth(self, task: dict) -> str:
        """Resolve ground truth from task with backward-compatible keys."""
        return (
            task.get("ground_truth")
            or task.get("reference_answer")
            or task.get("expected_answer")
            or ""
        )
    
    def prepare_dataset(
        self,
        tasks_file: Path,
        sample_size: int = None,
        require_ground_truth: bool = False
    ) -> Dataset:
        """
        准备RAGAS数据集
        
        ⚠️ 注意：部分指标需要 ground_truth（参考答案）
        """
        data_rows = []
        
        with tasks_file.open("r", encoding="utf-8") as f:
            lines = f.readlines()
            
            if sample_size:
                lines = lines[:sample_size]

        missing_gt_count = 0

        for line in lines:
            task = json.loads(line)
            
            # 运行系统
            result = self.agent.run(task)
            
            # 提取上下文 - 根据你的实际格式调整
            contexts = self._extract_contexts(result)
            ground_truth = self._resolve_ground_truth(task)
            if not ground_truth:
                missing_gt_count += 1
            
            # 构建数据行
            row = {
                "question": task["instruction"],
                "answer": result.final_answer,
                "contexts": contexts,
                # ⭐ ground_truth 对某些指标很重要
                "ground_truth": ground_truth
            }
            
            data_rows.append(row)
        
        if require_ground_truth and missing_gt_count > 0:
            raise ValueError(
                f"Missing ground_truth in {missing_gt_count} task(s). "
                "Please add `ground_truth` (or `reference_answer`) in your tasks jsonl."
            )

        return Dataset.from_list(data_rows)
    
    def _extract_contexts(self, result) -> list[str]:
        """从结果中提取上下文"""
        contexts = []
        
        if hasattr(result, 'memory_hits') and result.memory_hits:
            for hit in result.memory_hits:
                if isinstance(hit, dict):
                    # 根据你的数据结构调整
                    contexts.append(hit.get('content') or hit.get('text') or str(hit))
                else:
                    contexts.append(str(hit))
        
        return contexts
    
    def evaluate(
        self,
        tasks_file: Path,
        sample_size: int = None,
        output_file: Path = None,
        use_all_metrics: bool = True
    ):
        """
        运行完整评估
        
        Args:
            tasks_file: 任务文件路径
            sample_size: 采样数量
            output_file: 结果保存路径
            use_all_metrics: 是否使用所有7个指标（False则只用不需要ground_truth的指标）
        """
        
        # 1. 准备数据
        print("📊 准备评估数据...")
        require_ground_truth = use_all_metrics
        dataset = self.prepare_dataset(
            tasks_file,
            sample_size=sample_size,
            require_ground_truth=require_ground_truth
        )
        print(f"✅ 加载了 {len(dataset)} 个样本")
        
        # 2. 选择指标
        if use_all_metrics:
            # 使用所有7个指标（需要有ground_truth）
            metrics = [
                faithfulness,
                answer_relevancy,
                context_precision,
                context_recall,
                context_entity_recall,
                answer_correctness,
                context_relevancy
            ]
            print("⚠️  使用所有7个指标（需要ground_truth）")
        else:
            # 只使用不需要ground_truth的指标
            metrics = [
                faithfulness,
                answer_relevancy,
                context_relevancy
            ]
            print("✅ 使用基础指标（不需要ground_truth）")
        
        # 3. 运行评估
        print("🔍 开始RAGAS评估...")
        results = evaluate(
            dataset=dataset,
            metrics=metrics
        )
        
        # 4. 处理结果
        df = results.to_pandas()
        
        # 5. 保存结果
        if output_file:
            output_file.parent.mkdir(parents=True, exist_ok=True)
            df.to_csv(output_file, index=False)
            print(f"✅ 结果已保存到: {output_file}")
        
        # 6. 打印摘要
        self._print_summary(df)
        
        return df
    
    def _print_summary(self, df):
        """打印评估摘要"""
        print("\n" + "="*80)
        print("📊 RAGAS 评估结果摘要")
        print("="*80)
        
        # 计算各指标平均值
        summary = df.mean(numeric_only=True)
        
        print(f"\n{'指标':<25} {'平均分':<10} {'评级':<10}")
        print("-" * 50)
        
        for metric_name, value in summary.items():
            grade = self._get_grade(value)
            # 翻译指标名
            metric_display = self.METRICS_INFO.get(metric_name, {}).get("name", metric_name)
            print(f"{metric_display:<25} {value:<10.4f} {grade:<10}")
        
        print("="*80)
    
    def _get_grade(self, score: float) -> str:
        """评级"""
        if score >= 0.9:
            return "优秀 ⭐⭐⭐"
        elif score >= 0.8:
            return "良好 ⭐⭐"
        elif score >= 0.7:
            return "中等 ⭐"
        elif score >= 0.6:
            return "及格"
        else:
            return "需改进 ❌"


# 使用示例
if __name__ == "__main__":
    from travel_agent.agent.react import CustomReActAgent
    from travel_agent.memory.hybrid_rag import HybridRAGMemory
    from travel_agent.tools.registry import ToolRegistry
    
    # 初始化系统
    memory = HybridRAGMemory()
    tools = ToolRegistry(memory=memory)
    agent = CustomReActAgent(tools=tools, memory=memory)
    
    # 创建评估器
    evaluator = RAGASEvaluator(agent)
    
    # 运行评估
    results = evaluator.evaluate(
        tasks_file=Path("data/tasks/travel_tasks.jsonl"),
        sample_size=5,  # 先测试5个
        output_file=Path("results/ragas_full_evaluation.csv"),
        use_all_metrics=True  # 使用所有7个指标
    )
    
    print("\n🎉 评估完成！")
