import json
import time
import concurrent.futures
from typing import List, Dict, Any

# ==========================================
# 0. 模拟 LLM 基础调用接口
# 实际生产中，请替换为 OpenAI、Gemini 或其他大模型 API 的真实调用
# ==========================================
def call_llm(system_prompt: str, user_prompt: str) -> str:
    """模拟大模型 API 调用"""
    print(f"  [LLM Request] 正在思考: {system_prompt[:20]}...")
    time.sleep(1) # 模拟网络延迟
    
    # 模拟 Planner 拆解任务的返回
    if "拆解为 3 个子任务" in system_prompt:
        return json.dumps([
            {"task_id": 1, "agent_type": "web_search", "query": f"{user_prompt} 政策背景与宏观环境"},
            {"task_id": 2, "agent_type": "web_search", "query": f"{user_prompt} 市场规模与技术路径"},
            {"task_id": 3, "agent_type": "finance", "query": f"{user_prompt} 核心企业财报与估值分析"}
        ], ensure_ascii=False)
    
    # 模拟最终合成的返回
    if "撰写最终的 Markdown 研报" in system_prompt:
        return f"# {user_prompt} 深度行业研报\n\n## 1. 政策与宏观环境\n(基于 Agent 检索的数据生成的政策分析...)\n\n## 2. 市场规模预估\n(交叉验证后的市场数据...)\n\n## 3. 核心标的财务分析\n(主要上市公司的关键指标...)\n\n> 本报告由多 Agent 协作网络自动化生成。"

    return f"模拟的分析结果，针对：{user_prompt}"

# ==========================================
# 1. 定义基础 Agent 协议
# ==========================================
class BaseAgent:
    def __init__(self, name: str):
        self.name = name

    def execute(self, task: Dict[str, Any]) -> str:
        raise NotImplementedError("Subclasses must implement execute method")

# ==========================================
# 2. 具体的垂直领域 Agent
# ==========================================
class WebSearchAgent(BaseAgent):
    def __init__(self):
        super().__init__("🔍 WebSearch_Agent")

    def execute(self, task: Dict[str, Any]) -> str:
        query = task.get("query", "")
        print(f"[{self.name}] 开始全网检索: {query}")
        # 实际开发中，这里应调用 Serper、Bing Search API 或本地 RAG 接口
        time.sleep(1.5) 
        mock_search_data = f"【新闻数据】{query} 呈爆发式增长，政策利好频出。"
        print(f"[{self.name}] 检索完成。")
        return mock_search_data

class FinanceAgent(BaseAgent):
    def __init__(self):
        super().__init__("📈 Finance_Agent")

    def execute(self, task: Dict[str, Any]) -> str:
        query = task.get("query", "")
        print(f"[{self.name}] 正在调取金融数据库/财报: {query}")
        # 实际开发中，这里应调用 Wind、同花顺、Tushare 或 Yahoo Finance API
        time.sleep(2)
        mock_finance_data = f"【财务数据】头部企业 Q3 营收同比增长 45%，毛利率维持在 25% 以上。"
        print(f"[{self.name}] 数据抓取完成。")
        return mock_finance_data

# ==========================================
# 3. 高级调度与合成 Agent
# ==========================================
class PlannerAgent(BaseAgent):
    def __init__(self):
        super().__init__("🧠 Planner_Agent")

    def plan(self, topic: str) -> List[Dict[str, Any]]:
        print(f"[{self.name}] 接收到宏观指令，开始使用思维链 (CoT) 拆解任务...")
        prompt = "你是一个行业研究主编。请将用户的研究主题拆解为 3 个子任务，并以 JSON 数组返回，包含 task_id, agent_type, query。"
        response = call_llm(prompt, topic)
        tasks = json.loads(response)
        print(f"[{self.name}] 任务拆解完成: 共 {len(tasks)} 个并行子任务。")
        return tasks

class SynthesisAgent(BaseAgent):
    def __init__(self):
        super().__init__("✍️ Synthesis_Agent")

    def synthesize(self, topic: str, context_list: List[str]) -> str:
        print(f"[{self.name}] 接收到 {len(context_list)} 份多源数据，开始交叉验证与研报撰写...")
        merged_context = "\n".join(context_list)
        prompt = f"你是一个资深分析师。请基于以下多源数据，撰写最终的 Markdown 研报。确保数据没有逻辑冲突。数据来源：\n{merged_context}"
        report = call_llm(prompt, topic)
        return report

# ==========================================
# 4. 主控系统工作流 (Supervisor)
# ==========================================
class AutoReportSystem:
    def __init__(self):
        self.planner = PlannerAgent()
        self.synthesizer = SynthesisAgent()
        # 注册可用的工作 Agent
        self.worker_agents = {
            "web_search": WebSearchAgent(),
            "finance": FinanceAgent()
        }

    def run(self, topic: str):
        print(f"========== 🚀 启动自动化研报系统 ==========")
        print(f"目标课题: {topic}\n")

        # Step 1: 意图拆解
        tasks = self.planner.plan(topic)
        
        # Step 2: 多 Agent 并发执行任务
        print("\n--- 启动并行执行矩阵 ---")
        results = []
        # 使用线程池实现真正的并发，模拟多 Agent 同时工作
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            future_to_task = {}
            for task in tasks:
                agent_type = task["agent_type"]
                agent = self.worker_agents.get(agent_type)
                if agent:
                    # 将任务提交给线程池并行处理
                    future = executor.submit(agent.execute, task)
                    future_to_task[future] = task
            
            # 收集并发执行的结果
            for future in concurrent.futures.as_completed(future_to_task):
                try:
                    result_data = future.result()
                    results.append(result_data)
                except Exception as exc:
                    print(f"任务执行引发异常: {exc}")

        # Step 3: 长文本合并与输出
        print("\n--- 启动合成与输出 ---")
        final_report = self.synthesizer.synthesize(topic, results)
        
        print("\n========== 📝 最终研报输出 ==========\n")
        print(final_report)
        print("\n=============================================")

# ==========================================
# 5. 执行测试
# ==========================================
if __name__ == "__main__":
    system = AutoReportSystem()
    target_topic = "2025年中国低空经济（eVTOL）行业深度分析"
    system.run(target_topic)