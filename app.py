import os
from flask import Flask, render_template, request
from careers_db import CAREER_DATABASE

app = Flask(__name__)

def calculate_match_score(user_skills, role_data):
    core_required = role_data["core_skills"]
    optional_required = role_data["optional_skills"]
    
    matched_core = user_skills.intersection(core_required)
    matched_optional = user_skills.intersection(optional_required)
    
    core_score = (len(matched_core) / len(core_required)) * 80 if core_required else 0
    optional_score = (len(matched_optional) / len(optional_required)) * 20 if optional_required else 0
    
    total_match = round(core_score + optional_score, 1)
    
    missing_core = list(core_required - user_skills)
    missing_optional = list(optional_required - user_skills)
    
    return {
        "match_percentage": total_match,
        "matched_skills": list(matched_core.union(matched_optional)),
        "missing_core": missing_core,
        "missing_optional": missing_optional,
        "salary": role_data["salary_range"]
    }

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        user_skills = set()
        
        # 1. Handle Manual Skill Input
        raw_skills = request.form.get("skills", "").lower().split(",")
        for s in raw_skills:
            if s.strip():
                user_skills.add(s.strip())
        
        # 2. Handle Resume Upload (.txt / filename parsing)
        if 'resume' in request.files:
            file = request.files['resume']
            if file and file.filename != '':
                filename = file.filename.lower()
                # Basic skill extraction from filename/contents
                file_text = file.read().decode('utf-8', errors='ignore').lower() if filename.endswith('.txt') else filename
                
                # Check for matching database skills inside file text
                for role_data in CAREER_DATABASE.values():
                    all_skills = role_data["core_skills"].union(role_data["optional_skills"])
                    for skill in all_skills:
                        if skill in file_text:
                            user_skills.add(skill)

        results = []
        for role_name, role_data in CAREER_DATABASE.items():
            analysis = calculate_match_score(user_skills, role_data)
            results.append({
                "role": role_name,
                **analysis
            })
            
        sorted_results = sorted(results, key=lambda x: x["match_percentage"], reverse=True)
        return render_template("results.html", results=sorted_results, user_skills=list(user_skills))
        
    return render_template("index.html")

if __name__ == "__main__":
    app.run(debug=True)