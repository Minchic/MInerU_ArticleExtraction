from typing import Literal
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import StrOutputParser
import re
from openai import OpenAI
import json

class BaseAgent:
    def __init__(self, model_type: Literal["deepseek", "deepseek-chat", "deepseek-reasoner"] = "deepseek"):
        """
        初始化基础agent，使用DeepSeek API
        
        Args:
            model_type: 模型类型，支持 "deepseek", "deepseek-chat", "deepseek-reasoner"
        """
        self.model_type = model_type
        
        # DeepSeek API 配置
        api_key = "sk-636c00f6ab8942719c83aa9e78348368"
        base_url = "https://api.deepseek.com"
        
        # 根据模型类型选择相应的DeepSeek模型
        if model_type == "deepseek-reasoner":
            model_name = "deepseek-reasoner"
        elif model_type == "deepseek-chat":
            model_name = "deepseek-chat"
        else:
            model_name = "deepseek-reasoner"  # 默认使用reasoner模型
        
        self.llm = ChatOpenAI(
            model=model_name,
            temperature=1.0,
            api_key=api_key,
            base_url=base_url,
            # 可以根据需要调整其他参数
            max_tokens=4096,  # 最大输出token数
        )

    def invoke(self, prompt):
        if self.model_type == "openrouter":
            openai_messages = [
                {
                    "role": "user",
                    "content": prompt
                }
            ]


            completion = client.chat.completions.create(
                extra_headers={
                    "HTTP-Referer": "<YOUR_SITE_URL>",
                    "X-Title": "<YOUR_SITE_NAME>",
                },
                extra_body={},
                # model="deepseek/deepseek-r1-0528:free",
                model="google/gemini-2.5-pro-preview",
                messages=openai_messages
            )

            print(completion.choices[0].message.content)
            result = eval(self.clean_output(completion.choices[0].message.content))
        else:
            response = self.llm.invoke(prompt)
            # 对于表格格式，直接返回响应内容，不进行JSON解析
            return response

    def clean_output(self, text: str) -> str:
        """
        清理模型输出，移除<think>标签及其内容和其他不需要的内容
        
        Args:
            text: 原始输出文本
            
        Returns:
            str: 清理后的文本
        """
        # 移除<think>标签及其内容
        text = re.sub(r'<think>.*?</think>', '', text, flags=re.DOTALL)
        # 移除多余的空行
        text = re.sub(r'\n\s*\n', '\n\n', text)
        # 移除开头和结尾的空白字符
        text = text.strip()
        
        # 尝试提取JSON格式（用于其他模块）
        match = re.search(r'\{.*\}', text, re.DOTALL)
        if match:
            return match.group(0)
        
        # 如果没有找到JSON，返回原始文本（用于表格格式）
        return text
    
