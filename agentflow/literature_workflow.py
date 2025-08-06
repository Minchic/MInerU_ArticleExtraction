import os
import sys
from typing import Dict, Any, List, TypedDict

# 将当前目录添加到Python路径以进行本地导入
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from langgraph.graph import StateGraph, END
from literature_extractor import LiteratureExtractorNode

class LiteratureState(TypedDict):
    """
    定义文献处理工作流的状态。
    """
    content: str  # 输入的文献文本
    file_name: str  # 原始文件名
    
    # 提取器节点的输出
    extracted_table: List[Dict[str, Any]]  # 提取出的、包含15个字段的行列表
    table_output: str  # 来自LLM的原始Markdown表格输出
    extraction_error: str | None # 如果发生错误，则为错误信息

def create_literature_extraction_flow(model_type: str = "deepseek") -> StateGraph:
    """
    创建一个简单的工作流，该工作流只有一个负责所有提取逻辑的节点。
    """
    # 初始化我们强大的提取器节点
    literature_extractor = LiteratureExtractorNode(model_type)

    def extract_info_node(state: LiteratureState) -> LiteratureState:
        """
        这个节点封装了所有的提取逻辑：获取全局信息，
        查找表格，过滤它们，并从相关表格中提取数据。
        """
        # 'process'方法现在包含了所有的核心逻辑
        return literature_extractor.process(state)

    # 定义工作流
    workflow = StateGraph(LiteratureState)
    workflow.add_node("extractor", extract_info_node)
    workflow.set_entry_point("extractor")
    workflow.add_edge("extractor", END)
    
    return workflow.compile()

def run_literature_workflow(
    content: str,
    file_name: str,
    model_type: str = "deepseek"
) -> Dict[str, Any]:
    """
    运行文献提取工作流。
    """
    workflow = create_literature_extraction_flow(model_type)
    
    initial_state = {
        "content": content,
        "file_name": file_name,
    }
    
    # 调用工作流并返回最终状态
    return workflow.invoke(initial_state)
