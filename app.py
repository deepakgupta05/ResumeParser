import os
import spacy
import pdfplumber
import re
from spacy.matcher import PhraseMatcher
import psycopg2
from flask import Flask, render_template, request, jsonify

# -- Flask App Setup --
app = Flask(__name__)

# -- Database Connection Details --
DB_NAME = "resume_db"
DB_USER = "postgres"
# --->>> Apna PostgreSQL password yahan daalein <<<---
DB_PASS = "password"
DB_HOST = "localhost"
DB_PORT = "5432"

# -- spaCy Model aur Skills List --
nlp = spacy.load("en_core_web_sm")
SKILLS_LIST = [
    "Python", "Java", "C++", "JavaScript", "React", "Node.js", "Angular",
    "SQL", "MongoDB", "PostgreSQL", "Database", "Machine Learning", 
    "Data Science", "Data Analysis", "AI", "Flask", "Django", "Spring Boot",
    "Git", "Docker", "Kubernetes", "AWS", "Azure", "Cloud"
]

def db_connect():
    """Database se connection banata hai."""
    conn = psycopg2.connect(database=DB_NAME, user=DB_USER, password=DB_PASS, host=DB_HOST, port=DB_PORT)
    return conn

def insert_data(data):
    """Data ko database table mein insert karta hai."""
    conn = db_connect()
    cur = conn.cursor()
    query = """
    INSERT INTO candidates (name, email, phone, skills, education)
    VALUES (%s, %s, %s, %s, %s)
    """
    cur.execute(query, (data['name'], data['email'], data['phone'], data['skills'], data['education']))
    conn.commit()
    cur.close()
    conn.close()

def parse_resume(file_stream):
    """Resume file stream se data parse karta hai."""
    full_text = ""
    try:
        with pdfplumber.open(file_stream) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    full_text += page_text + "\n"
    except Exception:
        return None

    # --- FINAL INTELLIGENT NAME PARSING LOGIC ---

    # Step 1: Email se naam ke hisse (keywords) nikalein.
    email_match = re.search(r"([a-zA-Z0-9._%+-]+)@", full_text)
    email = "Email not found"
    name_parts_from_email = set()
    
    if email_match:
        full_email_match = re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", full_text)
        if full_email_match:
            email = full_email_match.group(0)

        email_prefix = email_match.group(1).lower()
        clean_prefix = re.sub(r'[\d._%+-]', ' ', email_prefix)
        name_parts_from_email = set(clean_prefix.split())

    # Step 2: spaCy se saare संभावित 'PERSON' naam nikalein.
    doc = nlp(full_text[:1000]) # Sirf shuru mein search karein
    spacy_names = [ent.text.strip() for ent in doc.ents if ent.label_ == "PERSON"]

    # Step 3: spaCy ke naamo ko validate karein.
    valid_names = []
    if name_parts_from_email:
        for name in spacy_names:
            # Core Validation: Kya spaCy ke naam ka koi hissa email ke naam ke hisse se milta hai?
            if any(part in name.lower() for part in name_parts_from_email):
                # Extra checks to remove clearly wrong names
                if len(name.split()) <= 4 and '&' not in name and 'http' not in name:
                    valid_names.append(name)

    # Step 4: Final naam decide karein.
    candidate_name = "Name not found"
    if valid_names:
        # Agar validate kiye gaye naam mile hain, to sabse lamba wala chunein.
        candidate_name = max(valid_names, key=len)
    elif name_parts_from_email:
        # Agar spaCy se kuch aacha nahi mila, to email se banaya gaya naam istemal karein.
        candidate_name = ' '.join([name.capitalize() for name in name_parts_from_email])

    # --- Baki ka code waisa hi hai ---
    phone_match = re.search(r"\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}", full_text)
    phone = phone_match.group(0) if phone_match else "Phone not found"

    full_doc = nlp(full_text)
    matcher = PhraseMatcher(full_doc.vocab, attr='LOWER')
    patterns = [nlp.make_doc(skill) for skill in SKILLS_LIST]
    matcher.add("SKILL", patterns)
    matches = matcher(full_doc)
    found_skills = {full_doc[start:end].text for _, start, end in matches}
    
    education_details = {ent.text for ent in full_doc.ents if ent.label_ == "ORG" and any(keyword in ent.text.lower() for keyword in ['university', 'college', 'institute'])}
    
    return {
        "name": candidate_name,
        "email": email,
        "phone": phone,
        "skills": ', '.join(found_skills),
        "education": ', '.join(education_details)
    }

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'resume' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    file = request.files['resume']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    if file and file.filename.endswith('.pdf'):
        parsed_data = parse_resume(file.stream)
        if parsed_data:
            insert_data(parsed_data)
            return jsonify(parsed_data)
        else:
            return jsonify({'error': 'Could not parse the PDF file.'}), 500
    return jsonify({'error': 'Invalid file type. Please upload a PDF.'}), 400


if __name__ == '__main__':
    app.run(debug=True)

