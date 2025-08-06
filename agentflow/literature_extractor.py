from typing import Dict, Any, List
import json
import re
from base_agent import BaseAgent

class LiteratureExtractorNode(BaseAgent):
    def __init__(self, model_type: str = "deepseek"):
        super().__init__(model_type)

    def _get_global_info_prompt(self, content: str) -> str:
        """Creates a prompt to extract global info: title, author, study design, and population."""
        return f"""
You are a research assistant. Your task is to extract four key pieces of information from the abstract or methods section of the provided scientific paper.

1.  **article_title**: The full title of the paper.
2.  **first_author_and_year**: The first author's name and year (e.g., "John Doe 2020"), usually year is extracted from the filename.
3.  **study_design**: The study design. Look for keywords in the abstract or methods section and classify it as one of: `cohort study`, `RCT` (randomised controlled trial), or `case-control study`. If none of these are explicitly mentioned, use "-".
4.  **population_characteristics**: A brief description of the study population. Find the first mention of sample size (keywords: `participants`, `people`, `patients`) and combine it with a description of the population (keywords: `general`, `population-based`, `patient`, `family`). Example: "117,345 participants from a population-based cohort".

Provide the output in JSON format.

Example:
{{
  "article_title": "The Title of the Paper",
  "first_author_and_year": "Author One 2020",
  "study_design": "cohort study",
  "population_characteristics": "242 patients from a single surgical unit"
}}

---
Paper Content Start:
{content}
---
Paper Content End. Please provide the JSON.
"""

    def _get_table_extraction_prompt(self, file_name: str, global_info: Dict[str, str], table_content: str) -> str:
        """Creates a prompt to filter and extract content from a single table, now with more context."""
        return f"""
You are an expert in Colorectal Cancer (CRC) literature. Your task is to analyze a single table from a scientific paper and extract specific information if it is relevant.

**# Context (already extracted for you)**
- **Article Title**: {global_info['article_title']}
- **Author and Year**: {global_info['first_author_and_year']}
- **Study Design**: {global_info['study_design']}
- **Population Characteristics**: {global_info['population_characteristics']}

**# Your Task**

You are given one single table below. Follow these steps:

**1. Determine Relevance:**
   - Examine the table's title and contents. Is it a regression analysis table?
   - The table MUST report HR (Hazard Ratio), OR (Odds Ratio), or RR (Risk Ratio) to be relevant. Columns like "HR (95% CI)" are a strong signal.
   - **If the table is IRRELEVANT (e.g., it shows only baseline characteristics, demographics, p-values without HR/OR/RR, or other non-regression data), you MUST stop and output ONLY the exact phrase `IRRELEVANT_TABLE` and nothing else.**

**2. Extract Data (ONLY if relevant):**
   - If the table is relevant, extract its data.
   - For each row in the table, you must fill the following 17 columns.
   - The first four columns are provided for you in the context above.
   - All other information MUST come from the table provided below.
   - `outcome` should be derived from the table's title or caption.
   - If information for a column cannot be found, you **MUST** fill it with a hyphen `-`.

**# Output Format (if relevant)**

- The output must be a single Markdown table.
- The table MUST have these 17 columns in this exact order.

```markdown
|article_title|first_author_and_year|study_design|population_characteristics|arm|outcome|effect measure|sample size|crude OR/HR/RR(95% CI)|adjusted OR/HR/RR(95% CI)|crude 下限|adjusted 下限|crude 上限|adjusted 上限|crude P_value|adjusted P_value|Footnotes|
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| [Title from Context] | [Author/Year from Context] | [Study Design from Context] | [Population from Context] | [Table Col 1] | [From Table Title] | [HR/OR/RR] | [N] | [Crude (95% CI)] | [Adjusted (95% CI)] | [Crude Low] | [Adjusted Low] | [Crude High] | [Adjusted High] | [Crude P] | [Adjusted P] | [Footnotes] |
```

**# Table to Analyze**

This table is from the file '{file_name}':
{table_content}

---
Now, perform the task. Remember: Your entire output must be either the single phrase `IRRELEVANT_TABLE` or one complete Markdown table.
"""

    def _pre_extract_tables(self, content: str) -> List[str]:
        """Extracts all HTML table blocks from the document content."""
        return re.findall(r'<html><body><table>.*?</table></body></html>', content, re.DOTALL)
    
    def _extract_year_from_filename(self, file_name: str) -> str:
        """Extracts a four-digit year from the filename."""
        match = re.search(r'\b(19|20)\d{2}\b', file_name)
        return match.group(0) if match else "Year N/A"

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """The main processing workflow."""
        content = context.get('content', '')
        file_name = context.get('file_name', 'N/A')
        print(f"--- Starting extraction for {file_name} ---")

        # Step 1: Extract global info (now includes study design and population)
        global_info = {}
        try:
            prompt = self._get_global_info_prompt(content)
            response_str = self.invoke(prompt).content
            json_match = re.search(r'\{.*\}', response_str, re.DOTALL)
            if json_match:
                extracted_data = json.loads(json_match.group(0))
                year = self._extract_year_from_filename(file_name)
                author = extracted_data.get("first_author", "Author N/A")
                
                global_info = {
                    "article_title": extracted_data.get("article_title", "Title N/A"),
                    "first_author_and_year": f"{author} {year}",
                    "study_design": extracted_data.get("study_design", "-"),
                    "population_characteristics": extracted_data.get("population_characteristics", "-")
                }
                print(f"📝 Global info extracted for: '{global_info['article_title']}'")
            else:
                raise ValueError("No JSON object found in global info response.")
        except (json.JSONDecodeError, ValueError) as e:
            print(f"⚠️ Could not extract global info for {file_name}: {e}. Using placeholders.")
            global_info = {
                "article_title": "Title N/A", "first_author_and_year": "Author/Year N/A",
                "study_design": "-", "population_characteristics": "-"
            }

        # Step 1b: Filter based on study design
        study_design = global_info.get("study_design", "").lower()
        if 'cohort' not in study_design:
            print(f"⏭️ Skipping file: Study design '{global_info.get('study_design')}' is not a cohort study.")
            context['extracted_table'] = []
            context['table_output'] = ""
            context['extraction_error'] = "Skipped: Not a cohort study"
            return context

        # Step 2: Pre-extract all raw tables from the document
        raw_tables = self._pre_extract_tables(content)
        print(f"Found {len(raw_tables)} potential tables in the document.")

        # Step 3: Loop through each table and use LLM for filtering and extraction
        final_extracted_data = []
        all_markdown_outputs = []
        
        for i, table_html in enumerate(raw_tables, 1):
            print(f"  - Processing table {i}/{len(raw_tables)}...")
            extraction_prompt = self._get_table_extraction_prompt(file_name, global_info, table_html)
            response_text = self.invoke(extraction_prompt).content.strip()
            
            if 'IRRELEVANT_TABLE' in response_text:
                print(f"  ⏭️ Table {i} identified as irrelevant by LLM.")
                continue
            
            print(f"  ✅ Table {i} is relevant. Parsing extracted data.")
            all_markdown_outputs.append(response_text)
            try:
                table_data = self.parse_markdown_table(response_text)
                if table_data:
                    final_extracted_data.extend(table_data)
                    print(f"    - Successfully parsed {len(table_data)} rows.")
                else:
                    print(f"    - ⚠️ Warning: LLM returned markdown, but no data rows were parsed.")
            except Exception as e:
                print(f"    - ❌ Error parsing markdown for table {i}: {e}")

        # Step 4: Collate results into context
        context['extracted_table'] = final_extracted_data
        context['table_output'] = "\\n\\n---\\n\\n".join(all_markdown_outputs)
        context['extraction_error'] = None
        print(f"--- Finished extraction for {file_name}. Total rows extracted: {len(final_extracted_data)} ---")
        
        return context

    def parse_markdown_table(self, markdown_text: str) -> List[Dict[str, Any]]:
        """Robustly parses Markdown-formatted table text into a list of dictionaries."""
        all_tables_data = []
        lines = markdown_text.strip().splitlines()
        current_table_lines = []
        in_table = False

        for line in lines:
            stripped_line = line.strip()
            if stripped_line.startswith('|') and stripped_line.endswith('|'):
                if not in_table:
                    in_table = True
                    current_table_lines = []
                current_table_lines.append(stripped_line)
            elif in_table:
                # End of the current table
                if len(current_table_lines) >= 2: # Header + at least one data row
                    parsed_data = self._parse_single_table(current_table_lines)
                    if parsed_data:
                        all_tables_data.extend(parsed_data)
                current_table_lines = []
                in_table = False

        # Process a table that ends at the end of the text
        if in_table and len(current_table_lines) >= 2:
            parsed_data = self._parse_single_table(current_table_lines)
            if parsed_data:
                all_tables_data.extend(parsed_data)

        return all_tables_data

    def _parse_single_table(self, table_lines: List[str]) -> List[Dict[str, Any]]:
        """Parses the lines of a single table."""
        if len(table_lines) < 2:
            return []

        headers = [h.strip() for h in table_lines[0].split('|')[1:-1]]
        separator_pattern = re.compile(r'^\s*\|(?:\s*:?--+:?\s*\|)+')
        
        data_rows = []
        for line in table_lines[1:]:
            if separator_pattern.match(line):
                continue # Skip separator line
            
            cells = [cell.strip() for cell in line.split('|')[1:-1]]
            if len(cells) == len(headers):
                data_rows.append(dict(zip(headers, cells)))
        
        return data_rows
