import os, re

slides_dir = r"D:\Hoc_Tap\YOURClass\LLM-Engineer-Handbook\specs\extracted_slides"
hb_dir = r"D:\Hoc_Tap\YOURClass\LLM-Engineer-Handbook"

lessons_audit = [
    # Module 1
    ("Lesson1.txt", "module-1-llm-prompt-rag-vectordb.md", "Module 1 - Bài 1 (Lesson 1)"),
    ("Lesson2.txt", "module-1-llm-prompt-rag-vectordb.md", "Module 1 - Bài 2 (Lesson 2)"),
    ("Lesson3.txt", "module-1-llm-prompt-rag-vectordb.md", "Module 1 - Bài 3 (Lesson 3)"),
    ("Lesson4.txt", "module-1-llm-prompt-rag-vectordb.md", "Module 1 - Bài 4 (Lesson 4)"),
    ("Lesson5.txt", "module-1-llm-prompt-rag-vectordb.md", "Module 1 - Bài 5 (Lesson 5)"),
    ("Lesson6.txt", "module-1-llm-prompt-rag-vectordb.md", "Module 1 - Bài 6 (Lesson 6)"),
    ("Lesson7.txt", "module-1-llm-prompt-rag-vectordb.md", "Module 1 - Bài 7 (Lesson 7)"),
    ("Lesson8.txt", "module-1-llm-prompt-rag-vectordb.md", "Module 1 - Bài 8 (Lesson 8)"),
    # Module 2
    ("Lesson9.txt", "module-2-ai-agent.md", "Module 2 - Bài 1 (Lesson 9)"),
    ("Lesson10.txt", "module-2-ai-agent.md", "Module 2 - Bài 2 (Lesson 10)"),
    ("Lesson11.txt", "module-2-ai-agent.md", "Module 2 - Bài 3 (Lesson 11)"),
    ("Lesson12.txt", "module-2-ai-agent.md", "Module 2 - Bài 4 (Lesson 12)"),
    ("Lesson13.txt", "module-2-ai-agent.md", "Module 2 - Bài 5 (Lesson 13)"),
    ("Lesson14.txt", "module-2-ai-agent.md", "Module 2 - Bài 6 (Lesson 14)"),
    ("Lesson15.txt", "module-2-ai-agent.md", "Module 2 - Bài 7 & 8 (Lesson 15)"),
    # Module 3
    ("Lesson17.txt", "module-3-production-llmops.md", "Module 3 - Bài 1 (Lesson 17)"),
    ("Lesson18.txt", "module-3-production-llmops.md", "Module 3 - Bài 2 (Lesson 18)"),
    ("Lesson19.txt", "module-3-production-llmops.md", "Module 3 - Bài 3 (Lesson 19)"),
    ("Lesson20_21.txt", "module-3-production-llmops.md", "Module 3 - Bài 4 & 5 (Lesson 20_21)"),
    ("Lesson22_23.txt", "module-3-production-llmops.md", "Module 3 - Bài 6 & 7 (Lesson 22_23)"),
]

for s_file, m_file, label in lessons_audit:
    with open(os.path.join(slides_dir, s_file), encoding="utf-8", errors="ignore") as sf:
        slide_text = sf.read()
    with open(os.path.join(hb_dir, m_file), encoding="utf-8", errors="ignore") as mf:
        mod_text = mf.read()
        mod_lower = mod_text.lower()

    slides = slide_text.split("--- Slide ")
    print(f"\n=======================================================")
    print(f"AUDITING: {label} (Total slides: {len(slides)-1})")
    print(f"=======================================================")

    missing_items = []
    for idx, s in enumerate(slides[1:], 1):
        content = s.strip()
        lines = [l.strip() for l in content.splitlines() if l.strip()]
        if len(lines) <= 1:
            continue
        
        # Check title
        title_candidates = [l for l in lines[:4] if len(l) > 4 and not l.isdigit() and not l.startswith("0") and not l.startswith("---")]
        title = title_candidates[0] if title_candidates else f"Slide {idx}"

        # Skip intro/meta slides
        if any(skip in title.lower() for skip in ["mục tiêu", "nội dung bài", "nội dung chương trình", "q & a", "q&a", "giới thiệu"]):
            continue

        # Extract distinctive phrases / terms from the slide
        # Check if key concepts in slide exist in module
        # Let's extract code blocks or distinct technical names
        tech_terms = re.findall(r'`([^`]+)`', content)
        if not tech_terms:
            # find capitalized terms or snake_case or dotted names
            tech_terms = re.findall(r'\b[A-Z][a-zA-Z0-9_]{3,}\b|\b[a-z_]+_[a-z0-9_]+\b', content)

        # Check distinctive terms
        unmatched_terms = [t for t in set(tech_terms) if t.lower() not in mod_lower and len(t) > 3 and t.lower() not in {
            "slide", "class", "module", "engineer", "yourclass", "part", "table", "step"
        }]

        # Check line overlap
        content_words = [w.lower() for w in re.findall(r'[a-zA-Z0-9_\-\u00C0-\u024F\u1E00-\u1EFF]{4,}', content)]
        match_count = sum(1 for w in content_words if w in mod_lower)
        ratio = match_count / len(content_words) if content_words else 1.0

        if ratio < 0.65 or len(unmatched_terms) >= 3:
            missing_items.append((idx, title, ratio, unmatched_terms, content[:180]))

    if missing_items:
        print(f"Found {len(missing_items)} slides with potential gaps:")
        for idx, title, ratio, unmatched_terms, snip in missing_items:
            print(f"  Slide {idx} [{ratio:.1%} match]: {title}")
            if unmatched_terms:
                print(f"    Unmatched terms: {unmatched_terms[:6]}")
            print(f"    Snippet: {snip!r}")
    else:
        print("  --> ALL SLIDES WELL-REPRESENTED (>65% match and terms present)")
