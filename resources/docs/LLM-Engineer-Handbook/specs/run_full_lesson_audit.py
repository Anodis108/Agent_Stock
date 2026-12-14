import os, re

slides_dir = r"D:\Hoc_Tap\YOURClass\LLM-Engineer-Handbook\specs\extracted_slides"
hb_dir = r"D:\Hoc_Tap\YOURClass\LLM-Engineer-Handbook"

lessons = [
    ("Lesson1.txt", "module-1-llm-prompt-rag-vectordb.md", "Lesson 1"),
    ("Lesson2.txt", "module-1-llm-prompt-rag-vectordb.md", "Lesson 2"),
    ("Lesson3.txt", "module-1-llm-prompt-rag-vectordb.md", "Lesson 3"),
    ("Lesson4.txt", "module-1-llm-prompt-rag-vectordb.md", "Lesson 4"),
    ("Lesson5.txt", "module-1-llm-prompt-rag-vectordb.md", "Lesson 5"),
    ("Lesson6.txt", "module-1-llm-prompt-rag-vectordb.md", "Lesson 6"),
    ("Lesson7.txt", "module-1-llm-prompt-rag-vectordb.md", "Lesson 7"),
    ("Lesson8.txt", "module-1-llm-prompt-rag-vectordb.md", "Lesson 8"),
    ("Lesson9.txt", "module-2-ai-agent.md", "Lesson 9"),
    ("Lesson10.txt", "module-2-ai-agent.md", "Lesson 10"),
    ("Lesson11.txt", "module-2-ai-agent.md", "Lesson 11"),
    ("Lesson12.txt", "module-2-ai-agent.md", "Lesson 12"),
    ("Lesson13.txt", "module-2-ai-agent.md", "Lesson 13"),
    ("Lesson14.txt", "module-2-ai-agent.md", "Lesson 14"),
    ("Lesson15.txt", "module-2-ai-agent.md", "Lesson 15"),
    ("Lesson17.txt", "module-3-production-llmops.md", "Lesson 17"),
    ("Lesson18.txt", "module-3-production-llmops.md", "Lesson 18"),
    ("Lesson19.txt", "module-3-production-llmops.md", "Lesson 19"),
    ("Lesson20_21.txt", "module-3-production-llmops.md", "Lesson 20_21"),
    ("Lesson22_23.txt", "module-3-production-llmops.md", "Lesson 22_23"),
]

# We want to check:
# 1. Slide title
# 2. Key phrases and takeaways
# 3. Code examples
# 4. Tables / comparisons
# 5. Mock interviews

audit_report = {}

for s_file, m_file, l_name in lessons:
    with open(os.path.join(slides_dir, s_file), encoding="utf-8", errors="ignore") as sf:
        slide_raw = sf.read()
    with open(os.path.join(hb_dir, m_file), encoding="utf-8", errors="ignore") as mf:
        mod_raw = mf.read()
        mod_lower = mod_raw.lower()

    slides = slide_raw.split("--- Slide ")
    slide_records = []
    
    for idx, s in enumerate(slides[1:], 1):
        content = s.strip()
        lines = [l.strip() for l in content.splitlines() if l.strip()]
        if len(lines) <= 1:
            continue
        
        # Get title
        candidates = [l for l in lines[:4] if len(l) > 4 and not l.isdigit() and not l.startswith("0") and not l.startswith("---")]
        title = candidates[0] if candidates else f"Slide {idx}"
        
        # Extract meaningful terms (>4 chars)
        terms = re.findall(r'[a-zA-Z0-9_\-\u00C0-\u024F\u1E00-\u1EFF]{4,}', content)
        # Check matching
        matches = [t for t in terms if t.lower() in mod_lower]
        ratio = len(matches) / len(terms) if terms else 1.0

        # Extract code if present
        has_code = "def " in content or "import " in content or "client." in content or "class " in content or "{" in content

        # Check mock interview
        is_interview = "mock interview" in content.lower() or "câu hỏi phỏng vấn" in content.lower()

        slide_records.append({
            "idx": idx,
            "title": title,
            "lines": lines,
            "ratio": ratio,
            "has_code": has_code,
            "is_interview": is_interview,
            "content": content
        })

    audit_report[l_name] = {
        "file": s_file,
        "module": m_file,
        "total_slides": len(slides) - 1,
        "slides": slide_records
    }

print("Audit data loaded successfully. Analyzing each lesson...")

for l_name, data in audit_report.items():
    slides = data["slides"]
    low_match = [s for s in slides if s["ratio"] < 0.65]
    interview_slides = [s for s in slides if s["is_interview"]]
    print(f"\n[{l_name}] (Total {data['total_slides']} slides in {data['file']})")
    print(f"  Overall avg match: {sum(s['ratio'] for s in slides)/len(slides):.1%}")
    if low_match:
        print(f"  Slides with ratio < 0.65 ({len(low_match)}):")
        for s in low_match:
            print(f"    - Slide {s['idx']}: {s['title']} ({s['ratio']:.1%})")
    if interview_slides:
        print(f"  Interview slides in slide deck: {[s['idx'] for s in interview_slides]}")
