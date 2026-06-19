import sys
import os

# Add the current directory to path to import app
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import get_release_notes

def main():
    print("Testing BigQuery Release Notes fetch and parse...")
    try:
        notes, was_fetched = get_release_notes(force_refresh=True)
        print("Fetch Status: SUCCESS")
        print(f"Total parsed notes/sub-items: {len(notes)}")
        print(f"Fetched fresh data? {was_fetched}")
        
        if len(notes) > 0:
            print("\n--- SAMPLE ITEM ---")
            sample = notes[0]
            print(f"ID: {sample['id']}")
            print(f"Date: {sample['date']}")
            print(f"Type: {sample['type']}")
            print(f"Link: {sample['link']}")
            print("Content HTML preview:")
            print(sample['content_html'][:200] + "...")
            print("Plain text preview (for tweets):")
            print(sample['plain_text'][:200] + "...")
            print("-------------------")
            
            # Check for specific items
            type_counts = {}
            for item in notes:
                t = item['type']
                type_counts[t] = type_counts.get(t, 0) + 1
            
            print("\nType statistics:")
            for t, count in type_counts.items():
                print(f"  - {t}: {count}")
                
        else:
            print("Warning: Parsed 0 items. Feed might be empty or namespace issue.")
            
    except Exception as e:
        print("Fetch Status: FAILED")
        print("Error details:", e)
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()
