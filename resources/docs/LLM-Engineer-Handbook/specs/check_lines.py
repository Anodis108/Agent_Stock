import os

slides_dir = r"D:\Hoc_Tap\YOURClass\LLM-Engineer-Handbook\specs\extracted_slides"
hb_dir = r"D:\Hoc_Tap\YOURClass\LLM-Engineer-Handbook"

files = [
    ("module-1-llm-prompt-rag-vectordb.md", ["Lesson1.txt", "Lesson2.txt", "Lesson3.txt", "Lesson4.txt", "Lesson5.txt", "Lesson6.txt", "Lesson7.txt", "Lesson8.txt"]),
    ("module-2-ai-agent.md", ["Lesson9.txt", "Lesson10.txt", "Lesson11.txt", "Lesson12.txt", "Lesson13.txt", "Lesson14.txt", "Lesson15.txt"]),
    ("module-3-production-llmops.md", ["Lesson17.txt", "Lesson18.txt", "Lesson19.txt", "Lesson20_21.txt", "Lesson22_23.txt"])
]

for m_file, s_files in files:
    with open(os.path.join(hb_dir, m_file), encoding="utf-8", errors="ignore") as mf:
        mod_text = mf.read().lower()
    print(f"=== {m_file} ===")
    for s_file in s_files:
        with open(os.path.join(slides_dir, s_file), encoding="utf-8", errors="ignore") as sf:
            s_text = sf.read()
        slides = s_text.split("--- Slide ")
        for idx, s in enumerate(slides[1:], 1):
            lines = [l.strip() for l in s.splitlines() if l.strip()]
            if not lines: continue
            for l in lines:
                if any(k in l for k in ["API", "Algorithm", "Công thức", "Khác biệt", "So sánh", "Quy tắc", "Vấn đề", "Giải pháp"]):
                    words = [w.lower() for w in l.split() if len(w) > 4]
                    if len(words) >= 3:
                        m_cnt = sum(1 for w in words if w in mod_text)
                        if m_cnt / len(words) < 0.4:
                            print(f"  [{s_file} Slide {idx}] Low match on line: '{l[:75]}'")
