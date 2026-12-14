import re
import ast
import yaml

def validate():
    file_path = 'LLM-Engineer-Handbook/module-3-production-llmops.md'
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    print(f"Auditing {file_path} ({len(lines)} lines)...")
    
    # 1. Code fences & syntax
    in_code = False
    code_lang = ''
    code_buf = []
    start_line = 0
    code_blocks = []
    
    for idx, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith('```'):
            if in_code:
                in_code = False
                code_blocks.append((code_lang, start_line, idx, '\n'.join(code_buf)))
                code_buf = []
            else:
                in_code = True
                code_lang = stripped[3:].strip()
                start_line = idx
                code_buf = []
        elif in_code:
            code_buf.append(line)

    assert not in_code, "Unclosed code fence found!"
    print(f"[PASSED] Code fences: {len(code_blocks)} blocks, all properly closed.")

    # 2. Python syntax
    py_errors = []
    for lang, s, e, code in code_blocks:
        if lang.lower() in ['python', 'py']:
            try:
                ast.parse(code)
            except SyntaxError as err:
                py_errors.append((s, e, str(err)))

    assert len(py_errors) == 0, f"Python syntax errors: {py_errors}"
    print(f"[PASSED] Python AST parsing: 0 errors across all Python code blocks.")

    # 3. YAML syntax
    yaml_errors = []
    for lang, s, e, code in code_blocks:
        if lang.lower() in ['yaml', 'yml']:
            try:
                # filter github expressions like ${{ secrets.FOO }}
                clean_yaml = re.sub(r'\$\{\{.*?\}\}', 'DUMMY_VAR', code)
                yaml.safe_load(clean_yaml)
            except Exception as err:
                yaml_errors.append((s, e, str(err)))

    assert len(yaml_errors) == 0, f"YAML syntax errors: {yaml_errors}"
    print(f"[PASSED] YAML parsing: 0 errors across all YAML code blocks.")

    # 4. Tables validation
    table_errors = []
    in_code = False
    for idx, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith('```'):
            in_code = not in_code
            continue
        if in_code:
            continue
        if stripped.startswith('|') and ('---' in stripped or ':---' in stripped):
            div_cols = len([c for c in stripped.split('|') if c.strip()])
            header_line = lines[idx-2].strip()
            header_cols = len([c for c in header_line.split('|') if c.strip()])
            if div_cols != header_cols:
                table_errors.append((idx, f"Header cols {header_cols} != Divider cols {div_cols}"))
    
    assert len(table_errors) == 0, f"Table errors: {table_errors}"
    print(f"[PASSED] Tables: All table dividers match headers.")

    # 5. Callouts validation
    callout_errors = []
    in_code = False
    for idx, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith('```'):
            in_code = not in_code
            continue
        if in_code:
            continue
        if stripped.startswith('> [!'):
            if not re.match(r'> \[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]', stripped):
                callout_errors.append((idx, stripped))

    assert len(callout_errors) == 0, f"Callout errors: {callout_errors}"
    print(f"[PASSED] Callouts: All GitHub alert callout blocks are valid.")

    print("\nALL SYSTEM AUDITS PASSED WITH 100% SUCCESS!")

if __name__ == '__main__':
    validate()
