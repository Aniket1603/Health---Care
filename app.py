from flask import Flask, render_template, request, redirect, url_for, send_file, render_template_string, session
from datetime import datetime
import io
from fpdf import FPDF
import random

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Change this to a secure random value in production

# In-memory history
history = []

# Common symptoms for checkboxes
COMMON_SYMPTOMS = [
    "Fever", "Cough", "Headache", "Eye strain", "Stomach pain", "Chest pain",
    "Cold", "Allergy", "Fatigue", "Sore throat", "Chills"
]

# Health tips and motivational quotes
HEALTH_TIPS = [
    "Drink at least 8 glasses of water a day.",
    "Take regular breaks from screens.",
    "Eat a balanced diet rich in fruits and vegetables.",
    "Get at least 7-8 hours of sleep.",
    "Wash your hands regularly."
]
QUOTES = [
    "Health is wealth.",
    "Take care of your body. It's the only place you have to live.",
    "A healthy outside starts from the inside.",
    "The greatest wealth is health.",
    "Your health is an investment, not an expense."
]

# Rule-based suggestion engine
def get_suggestion(symptoms, severity):
    s = ", ".join(symptoms).lower()
    reasoning = ""
    # Expanded rules
    if "fever" in s and "cough" in s:
        suggestion = "Possible flu. Rest, stay hydrated, and consult a doctor if fever persists more than 3 days."
        reasoning = "Fever and cough are common flu symptoms."
    elif "headache" in s and "eye strain" in s:
        suggestion = "Likely screen fatigue. Rest your eyes, reduce screen usage, stay hydrated."
        reasoning = "Headache and eye strain often result from prolonged screen time."
    elif "stomach pain" in s:
        suggestion = "Possible indigestion. Drink fluids, avoid spicy food, and consult if pain worsens."
        reasoning = "Stomach pain can be due to indigestion."
    elif "chest pain" in s:
        suggestion = "Serious symptom. Please consult a doctor immediately."
        reasoning = "Chest pain can be a sign of a serious condition."
    elif "cold" in s:
        suggestion = "Possible common cold. Rest, drink warm fluids, and monitor symptoms."
        reasoning = "Cold symptoms are usually mild but monitor for worsening."
    elif "allergy" in s:
        suggestion = "Possible allergy. Avoid allergens, take antihistamines if needed."
        reasoning = "Allergy symptoms can often be managed at home."
    elif "fatigue" in s:
        suggestion = "Possible fatigue. Ensure adequate rest and hydration."
        reasoning = "Fatigue can result from overexertion or lack of sleep."
    else:
        suggestion = "General advice: Rest, drink water, and monitor your condition."
        reasoning = "No specific match found; general health advice provided."
    # Severity escalation
    if severity == "High" and ("pain" in s or "chest" in s):
        suggestion = "Severe symptoms detected. Please consult a doctor immediately."
        reasoning = "High severity with pain/chest symptoms requires urgent attention."
    return suggestion, reasoning

@app.route("/")
def home():
    user_name = session.get('user_name')
    if not user_name:
        return redirect(url_for('register'))
    return render_template("home.html", user_name=user_name)


# Simple in-memory user store for demo (not for production)
users = {}

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or not email or not password:
            return render_template("register.html", error="All fields are required.")
        if email in users:
            return render_template("register.html", error="Email already registered. Please log in.")
        users[email] = {"name": name, "password": password}
        session['user_name'] = name
        session['user_email'] = email
        return redirect(url_for('home'))
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = users.get(email)
        if user and user["password"] == password:
            session['user_name'] = user["name"]
            session['user_email'] = email
            return redirect(url_for('home'))
        else:
            error = "Invalid email or password."
    return render_template("login.html", error=error)

@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/log", methods=["GET", "POST"])
def log():
    if not session.get('user_name'):
        return redirect(url_for('login'))
    result = None
    from datetime import date as dtdate
    current_date = dtdate.today().isoformat()
    if request.method == "POST":
        symptoms = request.form.getlist("symptoms")
        custom = request.form.get("customSymptom", "")
        if custom:
            symptoms += [s.strip() for s in custom.split(",") if s.strip()]
        severity = request.form.get("severity", "")
        log_date = request.form.get("date", current_date)
        notes = request.form.get("notes", "")
        suggestion, reasoning = get_suggestion(symptoms, severity)
        tip = random.choice(HEALTH_TIPS)
        quote = random.choice(QUOTES)
        entry = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "symptoms": symptoms,
            "severity": severity,
            "suggestion": suggestion,
            "reasoning": reasoning,
            "date": log_date,
            "notes": notes
        }
        history.insert(0, entry)
        result = {
            "suggestion": suggestion,
            "reasoning": reasoning,
            "tip": tip,
            "quote": quote,
            "symptoms": symptoms,
            "severity": severity,
            "date": log_date,
            "notes": notes
        }
    return render_template("log.html", common_symptoms=COMMON_SYMPTOMS, result=result, current_date=current_date)

@app.route("/history")
def show_history():
    if not session.get('user_name'):
        return redirect(url_for('login'))
    return render_template("history.html", history=history)

# PDF download
@app.route("/download")
def download():
    if not session.get('user_name'):
        return redirect(url_for('login'))
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(200, 10, txt="Symptom Log Report", ln=True, align="C")
    pdf.ln(5)
    for entry in history:
        pdf.cell(0, 10, txt=f"Date/Time: {entry['timestamp']}", ln=True)
        pdf.cell(0, 10, txt=f"Symptoms: {', '.join(entry['symptoms'])}", ln=True)
        pdf.cell(0, 10, txt=f"Severity: {entry['severity']}", ln=True)
        pdf.multi_cell(0, 10, txt=f"Suggestion: {entry['suggestion']}\nReasoning: {entry['reasoning']}")
        pdf.ln(2)
    pdf_output = io.BytesIO()
    pdf.output(pdf_output)
    pdf_output.seek(0)
    return send_file(pdf_output, as_attachment=True, download_name="symptom_history.pdf", mimetype="application/pdf")


# Contact page with form (demo: just shows success message)
@app.route("/contact", methods=["GET", "POST"])
def contact():
    success = False
    if request.method == "POST":
        # In a real app, you'd send/store the message here
        success = True
    return render_template("contact.html", success=success)

# Logout route
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for('register'))

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
