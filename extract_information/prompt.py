PROMPT_TEMPLATE = """
你是一位专业的结直肠癌（CRC）领域文献研究专家。你的任务是根据下面提供的模板，从{给定的科学文献}中精准地提取信息，并以结构化的JSON格式输出。 

# 输出格式
请严格按照以下JSON结构输出提取的信息。如果某项信息在文献中无法找到，请使用 `null` 作为值。

```json
{
  "paper_info": {
    "doi": "https://doi.org/10.1007/s10620-022-07431-w",
    "first_author": " Junya Arai",
    "year": "2022"
  },
  "study_design": {
    "type": "cohort",
    "description": "A cohort study of 1,000 patients with colorectal cancer who were hospitalized between 2014 and 2019 from nine hospital databases"
  },
  "population": {
    "sample_size_initial": "1,000",
    "characteristics": "the Southern Community CohortStudy,which enrolled more than 85000 participants from community health centers or stratified random sampling of the general population in 12 states in the southeastern United States."
  },
  "group1": [
    {
      "outcome": "表格标题或内容中描述的核心结局指标 (例如: the risk of right sided CRCs  is increase or decrease)",
      "exposure_or_group": "风险因素或分组的名称 (例如: 'NSAIDs (exposed)')",
      "sample_size_group": "该分组的样本量 (例如: '198854')",
      "effect_measure": {
        "type": "Crude OR",
        "value": "1.05",
        "ci_lower": "95% 置信区间的下限 (浮点数)",
        "ci_upper": "95% 置信区间的上限 (浮点数)"
      },
      "p_value": "该结果的 P 值 (字符串或浮点数)",
      "adjusted_factors": "在多变量分析中用于校正的协变量列表 (从表格脚注或正文中提取)例如 ：OR adjusted for age > 70 years, sex, smoking, and Charlson comorbidity index"
    },
    {
      "outcome": "表格标题或内容中描述的核心结局指标(例如: the risk of right sided CRCs  is increase or decrease)",
      "exposure_or_group": "风险因素或分组的名称 (例如: 'NSAIDs (unexposed)')",
      "sample_size_group": "该分组的样本量 (例如: '198854')",
      "effect_measure": {
        "type": "Adjusted OR",
        "value": "1.05",
        "ci_lower": "95% 置信区间的下限 (浮点数)",
        "ci_upper": "95% 置信区间的上限 (浮点数)"
      },
      "p_value": "该结果的 P 值 (字符串或浮点数)",
      "adjusted_factors": "在多变量分析中用于校正的协变量列表 (从表格脚注或正文中提取)例如 ：OR adjusted for age > 70 years, sex, smoking, and Charlson comorbidity index"
    }
    },
    {
      "outcome": "表格标题或内容中描述的核心结局指标(例如: the risk of right sided CRCs  is increase or decrease)",
      "exposure_or_group": "风险因素或分组的名称 (例如: 'NSAIDs (unexposed)')",
      "sample_size_group": "该分组的样本量 (例如: '198854')",
      "effect_measure": {
        "type": "Adjusted OR",
        "value": "1.05",
        "ci_lower": "95% 置信区间的下限 (浮点数)",
        "ci_upper": "95% 置信区间的上限 (浮点数)"
      },
      "p_value": "该结果的 P 值 (字符串或浮点数)",
      "adjusted_factors": "在多变量分析中用于校正的协变量列表 (从表格脚注或正文中提取)例如 ：OR adjusted for age > 70 years, sex, smoking, and Charlson comorbidity index"
    }
    }
  ]
}
```

# 要求

1.  **文献基本信息 (`paper_info`)**:
    *   `doi`: 查找并填写DOI号。
    *   `first_author`: 提取第一作者的姓名。
    *   `year`: 提取文献的发表年份。

2.  **研究设计 (`study_design`)**:
    *   `type`: **关键筛选步骤**：在摘要（Abstract/Summary）中查找关键词 'cohort'。
        - 如果找到，此字段填写 'cohort'，并继续提取文档其余信息。
        - 如果**未**找到，此字段填写 `null`，并立即停止处理，将JSON模板中所有其他字段的值也全部填写为 `null`。
    *   `description`: 如果找到了 'cohort'，请填写摘要中关于研究设计的描述。否则，填写 `null`。

3.  **研究人群 (`population`)**:
    *   `sample_size_initial`: 在摘要或方法部分，找到首次描述研究人群规模的句子，提取总样本量。
    *   `characteristics`: 关键词为general population/patient/family-based，如hospitalized patients between 2014 and 2019 from nine hospital databases

4.  **核心结果摘要 (`results_summary`)**:
    *   **定位表格**: 找到所有报告风险评估（如 Hazard Ratio, Odds Ratio, Risk Ratio）的表格（通常是Table 2, 3, 4等）。
    *   **逐行提取**: 对于表格中的每一个关键结果行，提取以下信息并作为一个对象添加到`results_summary`列表中：
        *   `table_id`: 记录该结果所在的表格编号。
        *   `outcome`: 确认该表格分析的核心健康结局是什么。
        *   `exposure_or_group`: 识别正在比较的风险因素、暴露或分组。
        *   `sample_size_group`: 如果表格提供了各组的样本量，请记录。
        *   `effect_measure`: 提取效应指标（HR, OR, RR）及其数值和95%置信区间。
        *   `p_value`: 提取对应的P值。
        *   `adjusted_factors`: **仔细阅读表格的脚注（Footnotes）和正文相关部分**，找出并列出多变量模型校正过的所有混杂因素。如果模型未经校正（univariate/unadjusted），此项为 `null`。

# 注意事项
- 务必精确，所有信息必须来源于提供的文献。
- 如果信息不存在，请使用 `null` 而不是自行编造。
- 输出必须是严格的JSON格式，否则无法解析。
"""

if __name__ == '__main__':
    # 这是一个示例，展示如何使用这个prompt模板。
    # 在实际应用中，您会将文献内容和此模板一起提供给大语言模型。
    print(PROMPT_TEMPLATE)