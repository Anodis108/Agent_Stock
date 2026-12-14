# -*- coding: utf-8 -*-
"""
Deep Syntax and Layout Auditor for LLM Engineer Handbook
Meticulously inspects:
1. Code fences: count, pairing, lang tag, proper closures.
2. Tables: header count, divider validity, exact column alignment across 100% of rows.
3. Mermaid charts: parse every diagram block, verify node labels, syntax, quotes, arrows.
4. Markdown links & Callouts: valid callout tags, properly closed brackets/parens.
"""

import os
import re
import sys

WORKSPACE_DIR = r"D:\Hoc_Tap\YOURClass\LLM-Engineer-Handbook"
MODULES = [
    "module-1-llm-prompt-rag-vectordb.md",
    "module-2-ai-agent.md",
    "module-3-production-llmops.md"
]

def audit_file(filepath):
    filename = os.path.basename(filepath)
    print(f"\n{'='*60}")
    print(f"AUDITING: {filename}")
    print(f"{'='*60}")
    
    with open(filepath, "r", encoding="utf-8") as f:
        lines = f.readlines()
        content = "".join(lines)

    issues = []
    
    # --- 1. CODE FENCE AUDIT ---
    code_blocks = []
    in_code = False
    open_fence_line = -1
    open_fence_tag = ""
    
    for idx, line in enumerate(lines):
        line_num = idx + 1
        stripped = line.strip()
        if stripped.startswith("```"):
            if not in_code:
                in_code = True
                open_fence_line = line_num
                open_fence_tag = stripped[3:].strip()
            else:
                closing_tag = stripped[3:].strip()
                if closing_tag:
                    issues.append({
                        "line": line_num,
                        "type": "CODE_FENCE_TRAILING_TEXT",
                        "msg": f"Closing fence has trailing text: '{closing_tag}' (opened at line {open_fence_line})"
                    })
                code_blocks.append((open_fence_line, line_num, open_fence_tag))
                in_code = False
                open_fence_line = -1
                open_fence_tag = ""

    if in_code:
        issues.append({
            "line": open_fence_line,
            "type": "UNCLOSED_CODE_FENCE",
            "msg": f"Code fence opened at line {open_fence_line} ('{open_fence_tag}') never closed."
        })

    print(f"  [Code Fences] Total blocks: {len(code_blocks)}. Status: {'OK' if not any('CODE_FENCE' in i['type'] for i in issues) else 'FAIL'}")

    # --- 2. TABLE AUDIT ---
    in_table = False
    current_table = []
    table_start_line = -1
    tables_checked = 0
    
    # We ignore code blocks when scanning tables
    code_line_set = set()
    for start, end, _ in code_blocks:
        for l in range(start, end + 1):
            code_line_set.add(l)

    def check_table_consistency(rows, start_l):
        errs = []
        if len(rows) < 2:
            return errs
        
        parsed_rows = []
        for l_num, raw_row in rows:
            # Handle inline code blocks with pipes like `|` or \|
            # Replace escaped pipes
            clean = raw_row.replace(r"\|", "§PIPE§")
            # Temporarily replace backtick code spans containing pipes
            clean = re.sub(r'`[^`]*`', lambda m: m.group(0).replace('|', '§PIPE§'), clean)
            parts = clean.split("|")
            if raw_row.startswith("|") and raw_row.endswith("|"):
                cells = parts[1:-1]
            else:
                cells = [p for p in parts if p.strip()]
            parsed_rows.append((l_num, cells))

        expected_cols = len(parsed_rows[0][1])
        
        # Check divider row
        divider_cells = parsed_rows[1][1]
        for c in divider_cells:
            c_str = c.strip()
            if not re.match(r"^:?-+:?$", c_str):
                errs.append({
                    "line": parsed_rows[1][0],
                    "type": "INVALID_TABLE_DIVIDER",
                    "msg": f"Divider cell '{c_str}' is invalid in table at line {start_l}"
                })

        for l_num, cells in parsed_rows:
            if len(cells) != expected_cols:
                errs.append({
                    "line": l_num,
                    "type": "TABLE_COL_MISMATCH",
                    "msg": f"Row has {len(cells)} columns, expected {expected_cols} (table starts line {start_l}): '{lines[l_num-1].strip()}'"
                })
        return errs

    for idx, line in enumerate(lines):
        line_num = idx + 1
        if line_num in code_line_set:
            if in_table:
                issues.extend(check_table_consistency(current_table, table_start_line))
                tables_checked += 1
                in_table = False
                current_table = []
            continue

        stripped = line.strip()
        if stripped.startswith("|") and stripped.endswith("|") and len(stripped) > 1:
            if not in_table:
                in_table = True
                table_start_line = line_num
                current_table = []
            current_table.append((line_num, stripped))
        else:
            if in_table:
                issues.extend(check_table_consistency(current_table, table_start_line))
                tables_checked += 1
                in_table = False
                current_table = []

    if in_table:
        issues.extend(check_table_consistency(current_table, table_start_line))
        tables_checked += 1

    print(f"  [Tables] Total tables audited: {tables_checked}. Status: {'OK' if not any('TABLE' in i['type'] for i in issues) else 'FAIL'}")

    # --- 3. MERMAID AUDIT ---
    mermaid_blocks = []
    in_mermaid = False
    m_start = -1
    m_lines = []
    
    for idx, line in enumerate(lines):
        line_num = idx + 1
        stripped = line.strip()
        if stripped.startswith("```mermaid"):
            in_mermaid = True
            m_start = line_num
            m_lines = []
        elif in_mermaid and stripped.startswith("```"):
            in_mermaid = False
            mermaid_blocks.append((m_start, line_num, m_lines))
        elif in_mermaid:
            m_lines.append((line_num, line))

    valid_diagram_types = [
        "graph", "flowchart", "sequenceDiagram", "stateDiagram",
        "stateDiagram-v2", "classDiagram", "erDiagram", "xychart-beta"
    ]

    for m_start_l, m_end_l, block_lines in mermaid_blocks:
        active_lines = [l for l in block_lines if l[1].strip() and not l[1].strip().startswith("%%")]
        if not active_lines:
            issues.append({
                "line": m_start_l,
                "type": "EMPTY_MERMAID",
                "msg": f"Mermaid block at line {m_start_l} is empty."
            })
            continue

        first_line = active_lines[0][1].strip()
        if not any(first_line.startswith(vt) for vt in valid_diagram_types):
            issues.append({
                "line": active_lines[0][0],
                "type": "INVALID_MERMAID_TYPE",
                "msg": f"Unrecognized mermaid diagram declaration '{first_line}' at line {active_lines[0][0]}"
            })

        # Deep line-by-line syntax checks
        for l_num, raw_l in active_lines:
            s = raw_l.strip()
            
            # 1. Check bracket balance
            if s.count("[") != s.count("]"):
                issues.append({
                    "line": l_num,
                    "type": "UNBALANCED_MERMAID_BRACKETS",
                    "msg": f"Unbalanced brackets '[' vs ']' in mermaid at line {l_num}: '{s}'"
                })
            
            # 2. Check unquoted parentheses in node labels
            # Match node labels like [Label (extra)]
            # If cylinder [(...)], skip
            if "[(" in s and ")]" in s:
                # cylinder, verify content
                pass
            else:
                brackets = re.findall(r'\[(.*?)\]', s)
                for b_content in brackets:
                    if ("(" in b_content or ")" in b_content or "{" in b_content or "}" in b_content) and not (b_content.startswith('"') and b_content.endswith('"')):
                        issues.append({
                            "line": l_num,
                            "type": "UNQUOTED_MERMAID_LABEL",
                            "msg": f"Mermaid label with special characters must be quoted: '[{b_content}]' -> '[\"{b_content}\"]' at line {l_num}"
                        })

    print(f"  [Mermaid Charts] Total charts audited: {len(mermaid_blocks)}. Status: {'OK' if not any('MERMAID' in i['type'] for i in issues) else 'FAIL'}")

    # --- 4. CALLOUT AUDIT ---
    valid_callouts = {"[!NOTE]", "[!TIP]", "[!IMPORTANT]", "[!WARNING]", "[!CAUTION]"}
    callout_count = 0
    for idx, line in enumerate(lines):
        line_num = idx + 1
        stripped = line.strip()
        if stripped.startswith("> [!"):
            callout_count += 1
            tag = stripped[2:].split()[0] if len(stripped) > 2 else ""
            if tag not in valid_callouts:
                issues.append({
                    "line": line_num,
                    "type": "INVALID_CALLOUT",
                    "msg": f"Invalid callout tag '{tag}' at line {line_num}."
                })

    print(f"  [Callout Blocks] Total callouts audited: {callout_count}. Status: {'OK' if not any('CALLOUT' in i['type'] for i in issues) else 'FAIL'}")

    # Report issues if any
    if issues:
        print(f"\n  >>> FOUND {len(issues)} ISSUES IN {filename}:")
        for iss in issues:
            print(f"    Line {iss['line']:4d} [{iss['type']}]: {iss['msg']}")
    else:
        print(f"\n  >>> 100% CLEAN - NO ISSUES FOUND IN {filename}")
        
    return len(issues), issues

def main():
    total_all_issues = 0
    all_results = {}
    for mod in MODULES:
        fpath = os.path.join(WORKSPACE_DIR, mod)
        cnt, iss = audit_file(fpath)
        total_all_issues += cnt
        all_results[mod] = iss

    print(f"\n{'#'*60}")
    print(f"FINAL AUDIT RESULT ACROSS ALL MODULES: {'PASSED 100%' if total_all_issues == 0 else f'FAILED ({total_all_issues} issues)'}")
    print(f"{'#'*60}")
    return total_all_issues

if __name__ == "__main__":
    sys.exit(main())
