import pandas as pd
from typing import Dict, Any, List
import os
from datetime import datetime

class LiteratureExcelExporter:
    """
    一个简化的Excel导出器，设计用于处理具有固定、已知列结构的数据。
    """
    def __init__(self, output_dir: str = "demo_output"):
        self.output_dir = output_dir
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

        # 根据literature_extractor.py中的prompt，定义固定的15列。
        self.EXPECTED_COLUMNS = [
            'article_title', 'first_author_and_year', 'study_design', 
            'population_characteristics', 'arm', 'outcome', 'effect measure', 
            'sample size', 'crude OR/HR/RR(95% CI)', 'adjusted OR/HR/RR(95% CI)', 
            'crude 下限', 'adjusted 下限', 'crude 上限', 'adjusted 上限', 
            'crude P_value', 'adjusted P_value', 'Footnotes'
        ]

    def export_literature_results(self, results: List[Dict[str, Any]], filename: str = "table_extraction_result.xlsx") -> str:
        """
        将文献分析结果导出到一个Excel文件中。
        这个函数现在期望'results'是一个字典列表，每个字典都是一个数据行。
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"literature_table_extraction_{timestamp}.xlsx"
        
        excel_file = os.path.join(self.output_dir, filename)
        
        all_table_data = []
        for result in results:
            # result现在是单个工作流运行的输出，包含'extracted_table'
            extracted_table = result.get('extracted_table', [])
            if isinstance(extracted_table, list):
                all_table_data.extend(extracted_table)
        
        # 如果没有提取到任何数据，创建一个带有正确表头的空Excel文件
        if not all_table_data:
            print("未提取到数据。将创建一个空的Excel文件，包含预期的表头。")
            df = pd.DataFrame(columns=self.EXPECTED_COLUMNS)
        else:
            # 将字典列表转换为DataFrame
            df = pd.DataFrame(all_table_data)

            # 确保所有预期的列都存在，如果缺少则用'-'填充
            for col in self.EXPECTED_COLUMNS:
                if col not in df.columns:
                    df[col] = '-'
            
            # 按照预定义的顺序重新排列各列
            df = df[self.EXPECTED_COLUMNS]

        # 写入Excel文件
        with pd.ExcelWriter(excel_file, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Extracted Data', index=False)

        print(f"✅ Excel文件已成功保存至: {excel_file}")
        return excel_file
