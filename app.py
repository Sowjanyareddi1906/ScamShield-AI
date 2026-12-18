
from flask import Flask, render_template, request, jsonify
from datetime import datetime
import re

app = Flask(__name__)

RISK_HIGH = 70
RISK_MEDIUM = 40


def clean(value):
    return str(value or "").strip()


def analyze_offer(data):
    title = clean(data.get("job_title"))
    company = clean(data.get("company"))
    description = clean(data.get("description"))
    email = clean(data.get("contact_email")).lower()
    website = clean(data.get("company_website"))
    job_type = clean(data.get("job_type"))
    salary = clean(data.get("salary"))
    experience = clean(data.get("experience"))
    location = clean(data.get("location"))
    duration = clean(data.get("duration"))
    fee = clean(data.get("registration_fee"))

    text = " ".join([
        title, company, description, email, website,
        job_type, salary, experience, location, duration, fee
    ]).lower()

    score = 0
    reasons = []

    def add(points, reason):
        nonlocal score
        score += points
        reasons.append(reason)

    # Suspicious wording
    indicators = {
        "pay registration fee": 25,
        "registration fee": 15,
        "processing fee": 20,
        "security deposit": 20,
        "guaranteed job": 15,
        "guaranteed placement": 15,
        "no interview": 12,
        "instant selection": 12,
        "limited seats": 8,
        "urgent hiring": 8,
        "work from home": 3,
        "earn money": 4,
        "pay first": 25,
        "whatsapp only": 12,
        "100% guaranteed": 15,
    }

    for phrase, points in indicators.items():
        if phrase in text:
            add(points, f"Suspicious wording detected: '{phrase}'")

    # Registration/application fee
    try:
        fee_value = float(re.sub(r"[^0-9.]", "", fee) or 0)
    except ValueError:
        fee_value = 0

    if fee_value > 0:
        add(20, "Offer requests an application or registration payment.")
        if fee_value >= 5000:
            add(10, "The requested fee is unusually high and needs verification.")

    # Contact email
    personal_domains = [
        "gmail.com", "yahoo.com", "outlook.com",
        "hotmail.com", "rediffmail.com"
    ]

    if email:
        domain = email.split("@")[-1] if "@" in email else ""
        if domain in personal_domains:
            add(12, "Recruiter uses a personal email provider.")
        elif "@" not in email:
            add(8, "Contact email format appears invalid.")
    else:
        add(8, "Contact email is missing.")

    # Website
    if not website:
        add(10, "Company website is missing.")
    elif not website.lower().startswith(("http://", "https://")):
        add(4, "Website address should be independently verified.")

    # Missing offer details
    if not company:
        add(8, "Company name is missing.")

    if not title:
        add(5, "Job title is missing.")

    if not description:
        add(10, "Job description is missing.")

    if not location:
        add(4, "Job location is not specified.")

    if not experience:
        add(3, "Experience requirements are not specified.")

    if not job_type:
        add(3, "Job type is not specified.")

    if not duration and "intern" in text:
        add(3, "Internship duration is not specified.")

    # Salary is not inherently suspicious.
    # Unrealistic guarantees and pay-to-get-job claims are evaluated separately.
    if salary and re.search(r"guaranteed.*salary|salary.*guaranteed", text):
        add(8, "Salary guarantee language requires verification.")

    # Positive indicators reduce risk slightly, but cannot prove legitimacy.
    positive_phrases = [
        "official company website",
        "no application fee",
        "interview process",
        "job responsibilities",
        "company domain email",
    ]

    for phrase in positive_phrases:
        if phrase in text:
            score -= 3
            reasons.append(f"Positive detail found: '{phrase}'")

    score = max(0, min(100, score))

    if score >= RISK_HIGH:
        level = "HIGH RISK"
        verdict = "⚠ DANGER"
        color = "danger"
    elif score >= RISK_MEDIUM:
        level = "SUSPICIOUS"
        verdict = "⚠ CAUTION"
        color = "warning"
    else:
        level = "LOW RISK"
        verdict = "✓ LOWER RISK"
        color = "safe"

    if not reasons:
        reasons.append("No major configured warning indicators were detected.")

    return {
        "score": score,
        "level": level,
        "verdict": verdict,
        "color": color,
        "reasons": reasons,
        "company": company or "Unknown Company",
        "job_title": title or "Unknown Job",
        "timestamp": datetime.now().strftime("%d-%m-%Y %H:%M:%S"),
        "message": (
            "High-risk indicators found. Verify the employer independently "
            "and do not pay money before verification."
            if score >= RISK_HIGH else
            "Review the warning indicators and verify the offer independently."
            if score >= RISK_MEDIUM else
            "No major configured warning indicators were found. "
            "Still verify the employer before sharing sensitive information."
        )
    }


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/analyze", methods=["POST"])
def analyze():
    data = request.get_json(silent=True) or {}

    if not clean(data.get("description")):
        return jsonify({
            "error": "Please enter a job or internship description."
        }), 400

    result = analyze_offer(data)
    return jsonify(result)


@app.route("/api/demo/<demo_id>", methods=["GET"])
def demo(demo_id):
    samples = {
        "legitimate": {
            "job_title": "Python Developer Intern",
            "company": "Example Technologies",
            "job_type": "Internship",
            "salary": "₹15000 per month",
            "experience": "Beginner",
            "location": "Hyderabad",
            "duration": "3 months",
            "registration_fee": "0",
            "contact_email": "careers@exampletech.com",
            "company_website": "https://exampletech.com",
            "description": (
                "Python Developer Internship. Interview process included. "
                "No application fee. Job responsibilities include Python "
                "development, testing and documentation."
            )
        },
        "suspicious": {
            "job_title": "Work From Home Data Entry",
            "company": "Quick Career Solutions",
            "job_type": "Remote",
            "salary": "₹45000 per month",
            "experience": "No experience required",
            "location": "Remote",
            "duration": "1 month",
            "registration_fee": "999",
            "contact_email": "quickcareer@gmail.com",
            "company_website": "",
            "description": (
                "Urgent hiring. Limited seats. Work from home. "
                "Pay registration fee to start. Earn money immediately."
            )
        },
        "scam": {
            "job_title": "Guaranteed Placement Internship",
            "company": "Fast Selection Group",
            "job_type": "Internship",
            "salary": "₹100000 per month guaranteed",
            "experience": "No experience required",
            "location": "Remote",
            "duration": "7 days",
            "registration_fee": "15000",
            "contact_email": "fastselection@yahoo.com",
            "company_website": "",
            "description": (
                "100% guaranteed job. Guaranteed placement. "
                "Pay first and pay processing fee. Security deposit required. "
                "No interview. Instant selection. WhatsApp only."
            )
        }
    }

    if demo_id not in samples:
        return jsonify({"error": "Demo not found"}), 404

    data = samples[demo_id]
    result = analyze_offer(data)
    result["sample_data"] = data
    return jsonify(result)


@app.route("/health")
def health():
    return jsonify({
        "status": "running",
        "system": "ScamShield AI",
        "mode": "Offline heuristic screening prototype"
    })


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
