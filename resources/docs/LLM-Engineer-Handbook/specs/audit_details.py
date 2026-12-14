import os

slides_dir = r"D:\Hoc_Tap\YOURClass\LLM-Engineer-Handbook\specs\extracted_slides"
hb_dir = r"D:\Hoc_Tap\YOURClass\LLM-Engineer-Handbook"

def print_slide_and_search(slide_file, slide_num, mod_file, search_terms):
    with open(os.path.join(slides_dir, slide_file), encoding="utf-8", errors="ignore") as sf:
        slides = sf.read().split("--- Slide ")
    print(f"=== {slide_file} Slide {slide_num} ===")
    if slide_num < len(slides):
        print(slides[slide_num][:600])
    print("--- SEARCH IN HANDBOOK ---")
    with open(os.path.join(hb_dir, mod_file), encoding="utf-8", errors="ignore") as mf:
        text = mf.read()
    for term in search_terms:
        count = text.lower().count(term.lower())
        print(f"Term '{term}': {count} occurrences in {mod_file}")
    print("\n" + "="*50 + "\n")

print_slide_and_search("Lesson1.txt", 22, "module-1-llm-prompt-rag-vectordb.md", ["chain of thought", "cot", "zero-shot cot", "từng bước"])
print_slide_and_search("Lesson7.txt", 28, "module-1-llm-prompt-rag-vectordb.md", ["content safety", "toxic", "moderation", "guardrail"])
print_slide_and_search("Lesson13.txt", 24, "module-2-ai-agent.md", ["opentelemetry", "tracer", "trace", "span", "langfuse"])
print_slide_and_search("Lesson19.txt", 21, "module-3-production-llmops.md", ["semantic cache", "hit rate", "cache hit", "tỷ lệ hit"])
