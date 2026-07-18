import re
import os

def analyze_resume(file_path):
    if not os.path.exists(file_path):
        print(f"Error: {file_path} not found.")
        return None

    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()

    print("=" * 60)
    print("           ATS RESUME SCORER & VALIDATOR            ")
    print("=" * 60)
    print(f"Analyzing: {os.path.basename(file_path)}")
    print("-" * 60)

    score = 0
    max_score = 100
    report = []

    # 1. CONTACT INFO CHECK (Max 20 pts)
    contact_score = 0
    has_email = re.search(r"[\w\.-]+@[\w\.-]+\.\w+", content) is not None
    has_phone = re.search(r"\+?\d[\d\-\s\(\)]{8,}\d", content) is not None
    has_linkedin = "linkedin.com" in content.lower()
    has_github = "github.com" in content.lower()
    
    # Check for locations like India, Andhra Pradesh, Tirupati, etc.
    has_location = any(loc in content.lower() for loc in ["tirupati", "andhra pradesh", "india", "vootlavaripalli"])

    if has_email:
        contact_score += 4
    else:
        report.append("[CRITICAL] Email address missing or improperly formatted.")

    if has_phone:
        contact_score += 4
    else:
        report.append("[CRITICAL] Phone number missing or improperly formatted.")

    if has_linkedin:
        contact_score += 4
    else:
        report.append("[WARNING] LinkedIn profile link missing.")

    if has_github:
        contact_score += 4
    else:
        report.append("[WARNING] GitHub profile link missing.")

    if has_location:
        contact_score += 4
    else:
        report.append("[WARNING] Location / City / Country missing.")

    score += contact_score
    print(f"[OK] Contact Information Score: {contact_score}/20")

    # 2. SECTION HEADINGS CHECK (Max 20 pts)
    section_score = 0
    # Common standard headings
    headings = {
        "summary": ["professional summary", "summary", "profile"],
        "skills": ["technical skills", "skills", "skills & tools", "core competencies"],
        "experience": ["work experience", "experience", "professional experience", "employment history"],
        "projects": ["projects", "personal projects", "key projects"],
        "education": ["education", "academic history", "educational qualifications"]
    }

    content_lower = content.lower()
    for category, keywords in headings.items():
        found = False
        for kw in keywords:
            # Look for headers like # Header or ## Header
            pattern = rf"^#+\s+{kw}"
            if re.search(pattern, content_lower, re.MULTILINE) is not None:
                found = True
                break
        if found:
            section_score += 4
        else:
            report.append(f"[CRITICAL] Standard section heading for '{category.upper()}' not found.")

    score += section_score
    print(f"[OK] Section Structure Score: {section_score}/20")

    # 3. ACTION VERBS DENSITY CHECK (Max 20 pts)
    # Common action verbs recommended for ATS resumes
    action_verbs = [
        "led", "engineered", "developed", "designed", "implemented", "built", 
        "collaborated", "optimized", "resolved", "created", "managed", 
        "analyzed", "conducted", "contributed", "programmed", "constructed", 
        "deployed", "integrated", "applied", "visualized"
    ]
    
    words = re.findall(r"\b\w+\b", content_lower)
    found_verbs = set()
    for verb in action_verbs:
        if verb in words:
            found_verbs.add(verb)
            
    verb_count = len(found_verbs)
    # 2 points per unique action verb, max 20
    verb_score = min(verb_count * 2, 20)
    score += verb_score
    print(f"[OK] Action Verbs Usage Score: {verb_score}/20 (Found {verb_count} unique action verbs: {', '.join(found_verbs)})")
    if verb_score < 15:
        report.append(f"[IMPROVEMENT] Use more action-oriented verbs. Currently using: {list(found_verbs)}")

    # 4. FORMATTING compliance (Max 20 pts)
    formatting_score = 0
    
    # A. Word Count Check (Ideal: 350 - 900 words for a 1-page resume)
    total_words = len(words)
    word_count_ok = 350 <= total_words <= 900
    if word_count_ok:
        formatting_score += 5
    else:
        report.append(f"[WARNING] Word count is {total_words}. Ideal ATS length is 350-900 words to fit on a single page.")

    # B. Table avoidance check (tables break parsing)
    no_tables = re.search(r"\|[-:\s]+\|", content) is None
    if no_tables:
        formatting_score += 5
    else:
        report.append("[CRITICAL] Avoid using tables in markdown resume. Use bullets and spacing instead.")

    # C. Image avoidance check (images block parsing of key info)
    no_images = "![" not in content and "<img" not in content_lower
    if no_images:
        formatting_score += 5
    else:
        report.append("[CRITICAL] Avoid using images or icons. ATS cannot parse text inside images.")

    # D. Date consistency check (check for years or standard month/year)
    has_dates = len(re.findall(r"\b(202\d|201\d)\b", content)) >= 3
    if has_dates:
        formatting_score += 5
    else:
        report.append("[WARNING] Could not verify sufficient standard date structures (years e.g., 2023).")

    score += formatting_score
    print(f"[OK] Formatting & Layout Compliance Score: {formatting_score}/20")

    # 5. KEY TECHNICAL KEYWORDS (Max 20 pts)
    keyword_score = 0
    key_tech_words = [
        "python", "javascript", "react", "django", "sql", "mongodb", "git", "api", "framework", 
        "developer", "software", "agile", "machine learning", "data structures", "database"
    ]
    
    found_keywords = []
    for kw in key_tech_words:
        if kw in content_lower:
            keyword_score += 2
            found_keywords.append(kw)
            
    keyword_score = min(keyword_score, 20)
    score += keyword_score
    print(f"[OK] Technical Keywords Density Score: {keyword_score}/20 (Found {len(found_keywords)} key tech terms: {', '.join(found_keywords)})")
    if keyword_score < 16:
        report.append(f"[IMPROVEMENT] Add more relevant technical keywords to match typical JDs. Missing: {set(key_tech_words) - set(found_keywords)}")

    print("-" * 60)
    print(f"TOTAL ATS SCORE: {score}%")
    print("-" * 60)

    if score >= 90:
        print("RESULT: PASS - Highly ATS-Ready Resume (Score >= 90%)")
    else:
        print("RESULT: IMPROVEMENT REQUIRED (Score < 90%)")

    if report:
        print("\nSuggestions for optimization:")
        for item in report:
            print(f" - {item}")
    else:
        print("\nSuggestions for optimization: None! Your resume follows absolute best practices for ATS compatibility.")
    print("=" * 60)

    return score

if __name__ == "__main__":
    analyze_resume("resume.md")
