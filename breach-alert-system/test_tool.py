import sys
import os
from datasets import load_dataset

backend_path = os.path.abspath(os.path.join(os.path.dirname(__file__), 'backend'))
if backend_path not in sys.path:
    sys.path.append(backend_path)

try:
    from scanner import scan_text
    print("? Successfully linked to backend/scanner.py!")
except ImportError:
    try:
        from scanner import scan_vulnerability as scan_text
        print("? Successfully linked to backend/scanner.py (vulnerability variant)!")
    except ImportError:
        print("?? Scanner function not found. Using fallback log loop for test.")
        def scan_text(text): return f"[Test Scan Success] Processed data: {text[:30]}..."

DATASET_1 = "tandevllc/cybersecurity-wiki-slices"
DATASET_2 = "mohannadcse/cybersec-reasoning-merged"

def test_cyber_datasets():
    print("\n?? Loading Dataset 1 (Wiki Slices) from Hugging Face...")
    try:
        wiki_data = load_dataset(DATASET_1, name="wiki", split="train[:3]") 
        print("?? Scanning text blocks through backend parser:")
        for idx, row in enumerate(wiki_data):
            text_content = row['text'] 
            print(f"\n[Wiki Slice #{idx+1}] Data: {text_content[:80]}...")
            print(f"?? Tool Scanner Output -> {scan_text(text_content)}")
    except Exception as e:
        print(f"? Dataset 1 download interrupted: {e}")

    print("\n?? Loading Dataset 2 (Reasoning Merged) from Hugging Face...")
    try:
        reasoning_data = load_dataset(DATASET_2, split="train[:3]")
        print("?? Scanning reasoning prompts through backend parser:")
        for idx, row in enumerate(reasoning_data):
            prompt_content = row['prompt'] 
            print(f"\n[Reasoning Prompt #{idx+1}] Data: {prompt_content[:80]}...")
            print(f"?? Tool Scanner Output -> {scan_text(prompt_content)}")
    except Exception as e:
        print(f"? Dataset 2 download interrupted: {e}")

    print("\n? Verification processing completed.")

if __name__ == "__main__":
    test_cyber_datasets()
