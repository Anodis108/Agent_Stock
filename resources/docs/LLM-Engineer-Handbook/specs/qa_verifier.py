# -*- coding: utf-8 -*-
"""
QA & Review Verifier for LLM Engineer Handbook
Checks:
1. Markdown code fences (properly opened and closed)
2. Markdown tables (uniform column counts, valid header & divider)
3. Mermaid diagrams (supported types, balanced delimiters, quote escaping)
4. GitHub callout blocks (> [!NOTE], etc.)
5. File integrity vs bak/ (ensures no deletions of existing content)
"""

import os
import re
import sys
import difflib

WORKSPACE_DIR = r"D:\Hoc_Tap\YOURClass\LLM-Engineer-Handbook"
MODULES = [
    "module-1-llm-prompt-rag-vectordb.md",
    "module-2-ai-agent.md",
    "module-3-production-llmops.md"
]

def check_code_fences(filepath, lines):
    errors = []
    in_code = False
    fence_start = -1
    fence_lang = ""

    for idx, line in enumerate(lines):
        line_num = idx + 1
        stripped = line.strip()
        if stripped.startswith("```"):
            if not in_code:
                in_code = True
                fence_start = line_num
                fence_lang = stripped[3:].strip()
            else:
                # Closing fence
                closing_extra = stripped[3:].strip()
                if closing_extra:
                    errors.append({
                        "file": filepath,
                        "line": line_num,
                        "type": "CODE_FENCE_EXTRA_CHARS",
                        "msg": f"Closing fence has trailing characters: '{closing_extra}' (opened at line {fence_start})"
                    })
                in_code = False
                fence_start = -1
                fence_lang = ""

    if in_code:
        errors.append({
            "file": filepath,
            "line": fence_start,
            "type": "UNCLOSED_CODE_FENCE",
            "msg": f"Code fence opened at line {fence_start} ({fence_lang}) is never closed."
        })

    return errors

def check_tables(filepath, lines):
    errors = []
    in_table = False
    table_rows = []
    start_line = 0

    def validate_table(rows, s_line):
        errs = []
        if len(rows) < 2:
            return errs
        
        # Count cells in each row
        # Split by '|' and ignore first and last if empty (as in standard | col | col |)
        parsed_rows = []
        for l_num, row_str in rows:
            # Handle escaped pipes \|
            # replace \| with temporary placeholder
            clean_str = row_str.replace(r"\|", "§PIPE§")
            parts = clean_str.split("|")
            # If line starts with | and ends with |
            if row_str.startswith("|") and row_str.endswith("|"):
                cells = parts[1:-1]
            else:
                cells = [p for p in parts if p.strip()]
            parsed_rows.append((l_num, [c.replace("§PIPE§", "|") for c in cells]))

        header_len = len(parsed_rows[0][1])
        # Check divider row
        divider_cells = parsed_rows[1][1]
        is_divider = all(re.match(r"^:?-+:?$", c.strip()) for c in divider_cells)
        if not is_divider:
            errs.append({
                "file": filepath,
                "line": parsed_rows[1][0],
                "type": "INVALID_TABLE_DIVIDER",
                "msg": f"Table line {parsed_rows[1][0]} does not look like a markdown table separator: '{rows[1][1]}'"
            })

        for l_num, cells in parsed_rows:
            if len(cells) != header_len:
                errs.append({
                    "file": filepath,
                    "line": l_num,
                    "type": "TABLE_COLUMN_MISMATCH",
                    "msg": f"Table row at line {l_num} has {len(cells)} columns, expected {header_len}. Content: '{lines[l_num-1].strip()}'"
                })
        return errs

    in_code = False
    for idx, line in enumerate(lines):
        line_num = idx + 1
        stripped = line.strip()
        if stripped.startswith("```"):
            in_code = not in_code
            if in_table:
                errors.extend(validate_table(table_rows, start_line))
                in_table = False
                table_rows = []
            continue

        if in_code:
            continue

        if stripped.startswith("|") and stripped.endswith("|") and len(stripped) > 1:
            if not in_table:
                in_table = True
                start_line = line_num
                table_rows = []
            table_rows.append((line_num, stripped))
        else:
            if in_table:
                errors.extend(validate_table(table_rows, start_line))
                in_table = False
                table_rows = []

    if in_table:
        errors.extend(validate_table(table_rows, start_line))

    return errors

def check_mermaid(filepath, lines):
    errors = []
    in_mermaid = False
    mermaid_start = 0
    mermaid_lines = []

    valid_types = (
        "flowchart", "graph", "sequenceDiagram", "stateDiagram",
        "stateDiagram-v2", "classDiagram", "erDiagram", "xychart-beta"
    )

    for idx, line in enumerate(lines):
        line_num = idx + 1
        stripped = line.strip()
        if stripped.startswith("```mermaid"):
            in_mermaid = True
            mermaid_start = line_num
            mermaid_lines = []
            continue
        elif in_mermaid and stripped.startswith("```"):
            in_mermaid = False
            # Validate diagram
            non_empty = [l for l in mermaid_lines if l.strip() and not l.strip().startswith("%%")]
            if not non_empty:
                errors.append({
                    "file": filepath,
                    "line": mermaid_start,
                    "type": "EMPTY_MERMAID",
                    "msg": f"Mermaid block at line {mermaid_start} is empty."
                })
                continue
            first_cmd = non_empty[0].strip()
            if not any(first_cmd.startswith(vt) for vt in valid_types):
                errors.append({
                    "file": filepath,
                    "line": mermaid_start,
                    "type": "UNKNOWN_MERMAID_TYPE",
                    "msg": f"Mermaid block at line {mermaid_start} has unsupported diagram type: '{first_cmd}'"
                })

            # Check each line for common syntax issues
            for m_idx, ml in enumerate(mermaid_lines):
                cur_l_num = mermaid_start + 1 + m_idx
                sml = ml.strip()
                if not sml or sml.startswith("%%"):
                    continue

                # Handle cylinder shape [(...)]
                if "[(" in sml and ")]" in sml:
                    # cylinder node, check inside (...)
                    pass
                else:
                    # Check unquoted parentheses or special chars inside node brackets like: A[Text (detail)]
                    bracket_matches = re.findall(r'\[(.*?)\]', sml)
                    for bm in bracket_matches:
                        if ("(" in bm or ")" in bm or "{" in bm or "}" in bm) and not (bm.startswith('"') and bm.endswith('"')):
                            errors.append({
                                "file": filepath,
                                "line": cur_l_num,
                                "type": "UNQUOTED_MERMAID_LABEL",
                                "msg": f"Label with special characters should be quoted: '[{bm}]' -> '[\"{bm}\"]' at line {cur_l_num}"
                            })

                # Check bracket balance
                if sml.count("[") != sml.count("]"):
                    errors.append({
                        "file": filepath,
                        "line": cur_l_num,
                        "type": "UNBALANCED_BRACKETS",
                        "msg": f"Unbalanced square brackets at line {cur_l_num}: '{sml}'"
                    })
                if sml.count("(") != sml.count(")"):
                    # exclude sequence diagram arrows or strings
                    if not first_cmd.startswith("sequenceDiagram"):
                        errors.append({
                            "file": filepath,
                            "line": cur_l_num,
                            "type": "UNBALANCED_PARENS",
                            "msg": f"Unbalanced parentheses at line {cur_l_num}: '{sml}'"
                        })
            continue

        if in_mermaid:
            mermaid_lines.append(line)

    return errors

def check_callouts(filepath, lines):
    errors = []
    valid_callouts = {"[!NOTE]", "[!TIP]", "[!IMPORTANT]", "[!WARNING]", "[!CAUTION]"}
    for idx, line in enumerate(lines):
        line_num = idx + 1
        stripped = line.strip()
        if stripped.startswith("> [!"):
            tag = stripped[2:].split()[0] if len(stripped) > 2 else ""
            if tag not in valid_callouts:
                errors.append({
                    "file": filepath,
                    "line": line_num,
                    "type": "INVALID_CALLOUT_TAG",
                    "msg": f"Invalid GitHub callout tag '{tag}' at line {line_num}. Valid tags: {valid_callouts}"
                })
    return errors

def get_clean_markdown_headers(content):
    headers = []
    in_code = False
    for line in content.splitlines():
        s = line.strip()
        if s.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        m = re.match(r'^(#{1,3}\s+.*)$', s)
        if m:
            headers.append(m.group(1))
    return headers

def check_integrity_vs_bak(filepath, module_name):
    bak_path = os.path.join(WORKSPACE_DIR, "bak", module_name)
    if not os.path.exists(bak_path):
        return []
    with open(bak_path, "r", encoding="utf-8") as f:
        bak_content = f.read()
    with open(filepath, "r", encoding="utf-8") as f:
        curr_content = f.read()

    errors = []
    bak_headers = get_clean_markdown_headers(bak_content)
    curr_headers = set(get_clean_markdown_headers(curr_content))
    for bh in bak_headers:
        # Check if header is still present or reasonably preserved
        # Ignore numbering changes like '## 5. Landscape 2026' -> '## 6. Landscape Frameworks & Protocols 2026'
        core_topic = re.sub(r'^#{1,3}\s*(\d+(\.\d+)*\s*)?', '', bh).strip().lower()
        found = any(core_topic in ch.lower() for ch in curr_headers)
        if not found:
            errors.append({
                "file": filepath,
                "line": 1,
                "type": "MISSING_HEADER",
                "msg": f"Major header topic was removed from original: '{bh}'"
            })
    return errors

def run_all_checks():
    total_issues = 0
    results = {}

    for mod in MODULES:
        fpath = os.path.join(WORKSPACE_DIR, mod)
        if not os.path.exists(fpath):
            print(f"[MISSING] {mod} not found!")
            continue
        with open(fpath, "r", encoding="utf-8") as f:
            lines = f.readlines()

        fence_errs = check_code_fences(fpath, lines)
        table_errs = check_tables(fpath, lines)
        mermaid_errs = check_mermaid(fpath, lines)
        callout_errs = check_callouts(fpath, lines)
        integrity_errs = check_integrity_vs_bak(fpath, mod)

        all_errs = fence_errs + table_errs + mermaid_errs + callout_errs + integrity_errs
        results[mod] = all_errs
        total_issues += len(all_errs)

        print(f"\n==================================================")
        print(f"File: {mod} ({len(lines)} lines)")
        print(f"==================================================")
        if not all_errs:
            print("  >>> ALL CHECKS PASSED: Code fences, Tables, Mermaid, Callouts, Integrity.")
        else:
            print(f"  >>> FOUND {len(all_errs)} ISSUES:")
            for e in all_errs:
                print(f"    Line {e['line']} [{e['type']}]: {e['msg']}")

    return total_issues, results

if __name__ == "__main__":
    issues_count, _ = run_all_checks()
    sys.exit(1 if issues_count > 0 else 0)
