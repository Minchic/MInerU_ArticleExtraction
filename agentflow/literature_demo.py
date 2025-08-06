#!/usr/bin/env python3
"""
演示脚本，用于对一个或多个文献文件运行表格提取工作流。
"""
import os
import glob
from literature_workflow import run_literature_workflow
from literature_excel_exporter import LiteratureExcelExporter

# --- 配置 ---
# 将此路径更改为包含你的.md文件的目录，或单个.md文件的路径。
INPUT_PATH = "/data/zhoumin/MinerU/output/2020 - The relationship between members of the canonical NF-kB pathway, tumour microenvironment and cancer/auto/2020 - The relationship between members of the canonical NF-kB pathway, tumour microenvironment and cancer.md"
OUTPUT_DIR = "demo_output"
EXCEL_FILENAME = "final_extraction_report.xlsx"

def read_text_file(file_path: str) -> str:
    """安全地读取文本文件的内容。"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        print(f"❌ 无法读取文件 {file_path}: {e}")
        return ""

def find_files(path: str) -> list[str]:
    """根据输入路径查找所有.md文件。"""
    if os.path.isdir(path):
        return glob.glob(os.path.join(path, "*.md"))
    if os.path.isfile(path) and path.endswith(".md"):
        return [path]
    return []

def main():
    """
    工作流演示的主函数。
    1. 查找所有要处理的文献文件。
    2. 对每个文件运行提取工作流。
    3. 将所有结果收集到一个列表中。
    4. 将合并后的结果导出到一个Excel文件中。
    """
    print("🔬 开始文献提取工作流演示 🔬")
    print("=" * 50)
    
    # 步骤 1: 查找文件
    files_to_process = find_files(INPUT_PATH)
    if not files_to_process:
        print(f"❌ 在 '{INPUT_PATH}' 中未找到.md文件。请检查INPUT_PATH配置。")
        return
        
    print(f"📂 找到了 {len(files_to_process)} 个文件进行处理。")

    # 步骤 2 & 3: 运行工作流并收集结果
    all_extracted_rows = []
    total_files = len(files_to_process)
    
    for i, file_path in enumerate(files_to_process, 1):
        file_name = os.path.basename(file_path)
        print(f"\\n--- 正在处理文件 {i}/{total_files}: {file_name} ---")
        
        content = read_text_file(file_path)
        if not content:
            continue
            
        # 运行核心工作流
        result = run_literature_workflow(content=content, file_name=file_name)
        
        extracted_table = result.get('extracted_table', [])
        if extracted_table:
            all_extracted_rows.extend(extracted_table)
            print(f"  ✅ 提取成功: 找到 {len(extracted_table)} 行相关数据。")
        else:
            print(f"  ℹ️ 在此文件中未提取到相关表格。")

    # 步骤 4: 导出到Excel
    print("\\n" + "=" * 50)
    print("📊 正在将所有提取的数据导出到Excel...")
    
    if not all_extracted_rows:
        print("⚠️ 未从任何文件中提取到数据。将创建一个空的Excel报告。")
    
    exporter = LiteratureExcelExporter(output_dir=OUTPUT_DIR)
    excel_path = exporter.export_literature_results(
        [{'extracted_table': all_extracted_rows}], 
        filename=EXCEL_FILENAME
    )

    # 步骤 5: 最终总结
    print("\\n" + "=" * 50)
    print("🎉 工作流执行完毕! 🎉")
    print(f"  - 处理文件总数: {total_files}")
    print(f"  - 提取数据总行数: {len(all_extracted_rows)}")
    print(f"  - 最终报告已保存至: {excel_path}")
    print("=" * 50)

if __name__ == "__main__":
    main()
