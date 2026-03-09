"""
Enhanced Resume Extraction Test Suite

Tests the improved extraction pipeline for:
- Multi-column layouts (2 and 3 columns)
- Table extraction and formatting
- Embedded image OCR
- Scanned PDFs
- Mixed layouts
"""

import os
import sys
from main import extract_resume_text


def print_section(title):
    """Print formatted section header"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def test_extraction(file_path, description):
    """Test extraction on a single file"""
    print_section(f"TEST: {description}")
    
    if not os.path.exists(file_path):
        print(f"❌ File not found: {file_path}")
        print("   Please provide a test file for this scenario")
        return None
    
    print(f"\nFile: {file_path}")
    print("-" * 70)
    
    try:
        # Extract text
        text = extract_resume_text(file_path)
        
        if not text:
            print("❌ Extraction failed - no text returned")
            return None
        
        # Print statistics
        print("\n" + "-" * 70)
        print("EXTRACTION STATISTICS")
        print("-" * 70)
        print(f"Total characters: {len(text)}")
        print(f"Total lines: {len(text.split(chr(10)))}")
        print(f"Total words: {len(text.split())}")
        
        # Check for key sections
        sections_found = []
        sections = ['Contact', 'Skills', 'Education', 'Experience', 'Projects']
        for section in sections:
            if section.lower() in text.lower():
                sections_found.append(section)
        
        print(f"Sections detected: {', '.join(sections_found) if sections_found else 'None'}")
        
        # Print preview
        print("\n" + "-" * 70)
        print("TEXT PREVIEW (first 500 characters)")
        print("-" * 70)
        print(text[:500])
        if len(text) > 500:
            print("...")
        
        print("\n✅ Extraction successful!")
        return text
        
    except Exception as e:
        print(f"\n❌ Extraction failed with error:")
        print(f"   {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return None


def run_test_suite():
    """Run comprehensive test suite"""
    print("\n" + "=" * 70)
    print("  ENHANCED RESUME EXTRACTION TEST SUITE")
    print("=" * 70)
    print("\nThis test suite validates the enhanced extraction pipeline.")
    print("Please provide test files for each scenario when prompted.")
    
    # Test scenarios
    test_cases = [
        {
            'file': 'test_files/single_column.pdf',
            'description': 'Single Column Resume'
        },
        {
            'file': 'test_files/two_column.pdf',
            'description': 'Two Column Resume'
        },
        {
            'file': 'test_files/three_column.pdf',
            'description': 'Three Column Resume'
        },
        {
            'file': 'test_files/table_heavy.pdf',
            'description': 'Table-Heavy Resume (Experience in Tables)'
        },
        {
            'file': 'test_files/with_images.pdf',
            'description': 'Resume with Embedded Images'
        },
        {
            'file': 'test_files/scanned.pdf',
            'description': 'Scanned PDF Resume'
        },
        {
            'file': 'test_files/mixed_layout.pdf',
            'description': 'Mixed Layout (Header + Two Columns)'
        }
    ]
    
    results = []
    
    for test_case in test_cases:
        result = test_extraction(test_case['file'], test_case['description'])
        results.append({
            'description': test_case['description'],
            'success': result is not None,
            'text_length': len(result) if result else 0
        })
    
    # Print summary
    print_section("TEST SUMMARY")
    print()
    
    total_tests = len(results)
    passed_tests = sum(1 for r in results if r['success'])
    
    for i, result in enumerate(results, 1):
        status = "✅ PASS" if result['success'] else "❌ FAIL"
        print(f"{i}. {result['description']:<40} {status}")
        if result['success']:
            print(f"   Extracted {result['text_length']} characters")
    
    print("\n" + "-" * 70)
    print(f"Total: {passed_tests}/{total_tests} tests passed")
    print("=" * 70)


def interactive_test():
    """Interactive test mode - user provides file path"""
    print_section("INTERACTIVE TEST MODE")
    print("\nTest the enhanced extraction pipeline on your own files.")
    print("Enter 'quit' to exit.\n")
    
    while True:
        file_path = input("Enter resume file path (or 'quit'): ").strip().strip('"').strip("'")
        
        if file_path.lower() == 'quit':
            print("\nExiting interactive mode.")
            break
        
        if not file_path:
            continue
        
        test_extraction(file_path, "Custom File Test")


if __name__ == "__main__":
    print("\n" + "=" * 70)
    print("  ENHANCED RESUME EXTRACTION - TEST UTILITY")
    print("=" * 70)
    print("\nChoose test mode:")
    print("1. Run full test suite (requires test files)")
    print("2. Interactive mode (test your own files)")
    print("3. Quick test (provide file path as argument)")
    
    if len(sys.argv) > 1:
        # Quick test mode with file argument
        file_path = sys.argv[1]
        test_extraction(file_path, "Quick Test")
    else:
        choice = input("\nEnter choice (1-2): ").strip()
        
        if choice == '1':
            run_test_suite()
        elif choice == '2':
            interactive_test()
        else:
            print("\nInvalid choice. Exiting.")
