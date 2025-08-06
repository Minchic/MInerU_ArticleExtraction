# 文献信息提取工作流系统

基于 prompt.py 要求构建的专业文献信息提取工作流，专门用于从结直肠癌队列研究文献中提取关键信息并生成结构化分析报告。

## 🎯 功能特性

### 核心功能
- **智能文献筛选**: 自动识别队列研究，过滤非相关文献
- **结构化信息提取**: 提取DOI、作者、年份、研究设计、人群特征等
- **效应指标提取**: 自动提取OR、HR、RR等统计指标及置信区间
- **关键词生成**: 基于提取内容生成分类关键词
- **质量评估**: 多维度评估提取质量和数据完整性
- **Excel报告**: 生成详细的分析报告和统计汇总

### 输出格式
- **Excel分析报告**: 包含6个工作表的详细分析
- **JSON数据**: 结构化的提取结果
- **统计报告**: 文献数量、年份分布、效应指标统计

## 📁 文件结构

```
agentflow/
├── literature_workflow.py          # 主工作流程
├── literature_extractor.py         # 文献信息提取节点
├── literature_reflection.py        # 质量评估节点
├── literature_excel_exporter.py    # Excel导出器
├── literature_demo.py              # 演示脚本
├── base_agent.py                   # 基础Agent类
├── requirements.txt                # 依赖包
└── README.md                       # 使用说明
```

## 🚀 快速开始

### 1. 环境准备

```bash
# 安装依赖
pip install -r requirements.txt

# 主要依赖
# - langgraph: 工作流引擎
# - langchain: LLM框架
# - pandas: 数据处理
# - openpyxl: Excel处理
```

### 2. 配置LLM

在 `base_agent.py` 中配置您的LLM:

```python
# OpenAI 配置
self.llm = ChatOpenAI(
    model="deepseek-chat",  # 或其他模型
    temperature=0,
    api_key="your-api-key",
    base_url="https://api.deepseek.com"
)

# 或 Ollama 配置
self.llm = ChatOllama(
    model="deepseek-r1:70b",
    temperature=0,
    base_url="http://localhost:11434"
)
```

### 3. 准备文献文件

支持的文件格式:
- `.txt` 文本文件
- `.md` Markdown文件

编码要求:
- UTF-8 (推荐)
- GBK (自动检测)

### 4. 运行演示

```bash
python literature_demo.py
```

选择选项1运行演示，查看系统功能。

### 5. 批量处理

```bash
# 修改文献目录路径
# 在 literature_workflow.py 中设置 literature_base_dir

python literature_workflow.py
```

## 📊 输出说明

### Excel报告结构

1. **文献基本信息**: DOI、作者、年份、研究类型汇总
2. **队列研究汇总**: 筛选出的有效队列研究详情
3. **效应指标详细**: 提取的OR、HR、RR等统计数据
4. **质量评估**: 多维度质量评分和验证结果
5. **关键词分析**: 分类关键词提取结果
6. **问题分析**: 详细问题诊断和改进建议

### JSON结果格式

```json
{
  "paper_info": {
    "doi": "https://doi.org/10.1007/s10620-2023-07431-w",
    "first_author": "Jennifer Smith",
    "year": "2023"
  },
  "study_design": {
    "type": "cohort",
    "description": "A prospective cohort study..."
  },
  "population": {
    "sample_size_initial": "198,854",
    "characteristics": "participants from community health centers..."
  },
  "group1": [
    {
      "outcome": "colorectal cancer risk",
      "exposure_or_group": "Regular NSAID users",
      "effect_measure": {
        "type": "HR",
        "value": "0.84",
        "ci_lower": 0.72,
        "ci_upper": 0.98
      },
      "p_value": "0.03",
      "adjusted_factors": "Age, sex, BMI, smoking, education"
    }
  ]
}
```

## 🔧 工作流程

### 1. 文献读取
- 自动检测文件编码
- 支持递归目录扫描
- 过滤空文件和无效文件

### 2. 信息提取
- 基于prompt.py规范提取信息
- 验证队列研究类型
- 解析表格数据和统计指标

### 3. 关键词生成
- 研究类型关键词
- 暴露因素关键词
- 结局指标关键词
- 效应指标关键词
- 人群特征关键词

### 4. 质量评估
- 基本信息完整性
- 数据提取准确性
- 统计指标有效性
- 研究设计合理性

### 5. 报告生成
- Excel多工作表报告
- 统计分析汇总
- JSON详细数据

## ⚙️ 配置选项

### 文件路径配置

```python
# literature_workflow.py
literature_base_dir = '/path/to/your/literature/files'
supported_extensions = ['*.txt', '*.md', '*.pdf']  # 可扩展
```

### 模型配置

```python
# 选择模型类型
model_type = "openai"  # 或 "ollama"
```

### 输出配置

```python
# 自定义输出目录
excel_exporter = LiteratureExcelExporter(output_dir="custom_output")
```

## 📋 质量标准

根据prompt.py要求，系统严格按照以下标准处理:

### 必要条件
1. ✅ 摘要中包含"cohort"关键词
2. ✅ 完整的DOI、作者、年份信息
3. ✅ 清晰的研究人群描述
4. ✅ 可提取的效应指标数据

### 质量评估维度
- **完整性评分** (0-100): 必要信息字段覆盖度
- **准确性评分** (0-100): 提取信息的准确程度
- **数据质量评分** (0-100): 统计数据的合理性

### 数据验证
- DOI格式检查
- 置信区间数值验证
- 样本量合理性检查
- P值格式验证

## 🔍 故障排除

### 常见问题

1. **文件读取失败**
   - 检查文件编码 (UTF-8/GBK)
   - 确认文件路径正确
   - 验证文件访问权限

2. **非队列研究**
   - 系统自动跳过非队列研究
   - 检查摘要中是否包含"cohort"
   - 查看质量评估报告

3. **提取结果不完整**
   - 检查原文是否包含必要信息
   - 查看反思报告的具体建议
   - 考虑调整LLM参数

4. **Excel导出失败**
   - 确认pandas和openpyxl已安装
   - 检查输出目录写权限
   - 验证数据格式正确性

### 日志查看

系统提供详细的处理日志:

```
[1/10] 处理文献: sample_study.txt
文件大小: 15234 字符
文献信息提取完成: sample_study.txt
质量评估完成: sample_study.txt - 良好
  ✓ 队列研究
  ✓ 提取结果数量: 3
```

## 📈 性能优化

### 建议配置
- **并发处理**: 系统设计为单线程，确保LLM调用稳定性
- **批量大小**: 建议每批处理50-100个文献
- **模型选择**: OpenAI API通常比本地Ollama更快更准确

### 处理时间估算
- 小文献 (< 5KB): 30-60秒
- 中等文献 (5-20KB): 1-2分钟  
- 大文献 (> 20KB): 2-5分钟

## 🤝 贡献指南

欢迎提交Issue和Pull Request来改进系统:

1. Fork本项目
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add AmazingFeature'`)
4. 推送分支 (`git push origin feature/AmazingFeature`)
5. 创建Pull Request

## 📄 许可证

本项目采用MIT许可证。详见 `LICENSE` 文件。

## 📞 支持与联系

如有问题或建议，请通过以下方式联系:

- 创建GitHub Issue
- 发送邮件到: [your-email@domain.com]
- 查看文档: [documentation-link]

---

**注意**: 本系统专门针对结直肠癌队列研究文献设计，对其他类型的研究可能不适用。使用前请确保您的文献符合prompt.py中定义的要求。 