from flask import Flask, request, jsonify, render_template, redirect, url_for
from flask_cors import CORS
import sqlite3
import openai
import os

app = Flask(__name__)
CORS(app)

# OpenAI Configuration
openai.api_key = os.getenv('OPENAI_API_KEY', 'your-api-key-here')

# --- Database Setup ---
def init_db():
    conn = sqlite3.connect("products.db")
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS products (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        product_name TEXT,
                        sustainability_score REAL,
                        rating TEXT,
                        issues TEXT
                      )''')
    conn.commit()
    
    # Insert sample data if table is empty
    cursor.execute("SELECT COUNT(*) FROM products")
    if cursor.fetchone()[0] == 0:
        sample_products = [
            ("Product A", 85, "A", "Slow, Crash"),
            ("Product B", 70, "B", "UI"),
            ("Product C", 60, "C", "Crash, Slow")
        ]
        cursor.executemany(
            "INSERT INTO products (product_name, sustainability_score, rating, issues) VALUES (?, ?, ?, ?)",
            sample_products
        )
        conn.commit()
    
    conn.close()

init_db()

# --- Utility functions ---
def calculate_score(gwp, circularity, cost, weights=None):
    if weights is None:
        weights = {"gwp": 0.4, "circularity": 0.4, "cost": 0.2}
    score = (
        (100 - float(gwp)) * weights["gwp"] +
        float(circularity) * weights["circularity"] +
        (100 - float(cost)) * weights["cost"]
    )
    return round(score, 2)

def get_rating(score):
    if score >= 80: return "A"
    if score >= 65: return "B"
    if score >= 50: return "C"
    return "D"

def generate_suggestions(data):
    """Generate AI-powered sustainability suggestions based on product data"""
    try:
        # First, get basic rule-based suggestions
        basic_suggestions = []
        if data.get("transport") == "air":
            basic_suggestions.append("Avoid air transport")
        if "plastic" in [m.lower() for m in data.get("materials", [])]:
            basic_suggestions.append("Reduce or replace plastic usage")
        if data.get("packaging", "").lower() not in ["recyclable", "biodegradable"]:
            basic_suggestions.append("Use recyclable/biodegradable packaging")

        # Use AI for advanced insights
        prompt = f"""
        Analyze this product's sustainability data and provide 2-3 specific, actionable suggestions:

        Product: {data.get('product_name')}
        Materials: {', '.join(data.get('materials', []))}
        Transport: {data.get('transport')}
        Packaging: {data.get('packaging')}
        GWP (Global Warming Potential): {data.get('gwp')}
        Cost: ${data.get('cost')}
        Circularity Score: {data.get('circularity')}/100
        Weight: {data.get('weight_grams', 'Not specified')}g

        Current sustainability score: {calculate_score(data.get('gwp'), data.get('circularity'), data.get('cost'))}

        Please provide specific, actionable suggestions to improve sustainability.
        Focus on materials, transport, packaging, and manufacturing choices.
        """

        if openai.api_key != 'your-api-key-here':
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=200,
                temperature=0.7
            )
            ai_suggestions = response.choices[0].message.content.strip().split('\n')
            # Filter out empty suggestions and combine with basic ones
            ai_suggestions = [s.strip('- ').strip() for s in ai_suggestions if s.strip()]
            all_suggestions = basic_suggestions + ai_suggestions[:2]  # Limit to 2 AI suggestions
        else:
            all_suggestions = basic_suggestions

        return all_suggestions[:5]  # Limit to 5 total suggestions

    except Exception as e:
        print(f"AI suggestion error: {e}")
        # Fallback to basic suggestions if AI fails
        return basic_suggestions

def validate_input(data):
    required_fields = ["product_name", "materials", "transport", "packaging", "gwp", "cost", "circularity"]
    for field in required_fields:
        if field not in data:
            return False, f"Missing field: {field}"
    try:
        float(data["gwp"])
        float(data["cost"])
        float(data["circularity"])
    except ValueError:
        return False, "GWP, cost, and circularity must be numbers"
    if not isinstance(data.get("materials"), list):
        return False, "Materials must be a list"
    # weight_grams is optional
    if "weight_grams" in data:
        try:
            int(data["weight_grams"])
        except ValueError:
            return False, "weight_grams must be a number"
    return True, ""

# --- Routes ---
@app.route("/", methods=["GET"])
def home():
    return redirect(url_for('dashboard'))

@app.route("/score", methods=["POST"])
def score():
    data = request.get_json()
    is_valid, msg = validate_input(data)
    if not is_valid:
        return jsonify({"error": msg}), 400

    weights = data.get("weights", None)
    if weights:
        try:
            weights = {k: float(weights[k]) for k in ["gwp", "circularity", "cost"]}
        except Exception:
            return jsonify({"error": "Weights must include gwp, circularity, cost as numbers"}), 400

    score_val = calculate_score(data["gwp"], data["circularity"], data["cost"], weights)
    rating = get_rating(score_val)
    suggestions = generate_suggestions(data)

    conn = sqlite3.connect("products.db")
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO products (product_name, sustainability_score, rating, issues) VALUES (?, ?, ?, ?)",
        (data["product_name"], score_val, rating, ", ".join(suggestions))
    )
    conn.commit()
    conn.close()

    return jsonify({
        "product_name": data["product_name"],
        "sustainability_score": score_val,
        "rating": rating,
        "suggestions": suggestions
    })

@app.route("/dashboard")
def dashboard():
    conn = sqlite3.connect("products.db")
    cursor = conn.cursor()

    # Get products
    cursor.execute("SELECT product_name, sustainability_score, rating, issues FROM products ORDER BY id DESC")
    rows = cursor.fetchall()
    products = [
        {"product_name": r[0], "sustainability_score": r[1], "rating": r[2], "issues": r[3].split(", ")}
        for r in rows
    ]

    # Ratings distribution
    cursor.execute("SELECT rating, COUNT(*) FROM products GROUP BY rating")
    ratings = dict(cursor.fetchall())

    # Top issues
    cursor.execute("SELECT issues FROM products")
    all_issues = cursor.fetchall()
    issues_list = []
    for (issues,) in all_issues:
        if issues:
            issues_list.extend([i.strip() for i in issues.split(",")])
    # Count occurrences
    issue_counts = {}
    for issue in issues_list:
        if issue:
            issue_counts[issue] = issue_counts.get(issue, 0) + 1
    # Sort top 5
    top_issues = sorted(issue_counts, key=issue_counts.get, reverse=True)[:5]

    conn.close()
    return render_template('dashboard.html', 
                           products=products,
                           ratings=ratings,
                           top_issues=top_issues)

@app.route("/history", methods=["GET"])
def history():
    """Returns recent product submissions"""
    conn = sqlite3.connect("products.db")
    cursor = conn.cursor()
    cursor.execute("SELECT product_name, sustainability_score, rating, issues FROM products ORDER BY id DESC LIMIT 20")
    rows = cursor.fetchall()
    conn.close()

    products = [
        {
            "product_name": r[0],
            "sustainability_score": r[1],
            "rating": r[2],
            "issues": r[3].split(", ") if r[3] else []
        }
        for r in rows
    ]

    return jsonify({"recent_submissions": products})

@app.route("/score-summary", methods=["GET"])
def score_summary():
    """Returns statistics across all submitted products"""
    conn = sqlite3.connect("products.db")
    cursor = conn.cursor()

    # Total products
    cursor.execute("SELECT COUNT(*) FROM products")
    total_products = cursor.fetchone()[0]

    # Average score
    cursor.execute("SELECT AVG(sustainability_score) FROM products")
    avg_score = round(cursor.fetchone()[0], 2) if total_products > 0 else 0

    # Ratings distribution
    cursor.execute("SELECT rating, COUNT(*) FROM products GROUP BY rating")
    ratings = dict(cursor.fetchall())

    # Top issues
    cursor.execute("SELECT issues FROM products")
    all_issues = cursor.fetchall()
    issues_list = []
    for (issues,) in all_issues:
        if issues:
            issues_list.extend([i.strip() for i in issues.split(",")])
    # Count occurrences
    issue_counts = {}
    for issue in issues_list:
        if issue:
            issue_counts[issue] = issue_counts.get(issue, 0) + 1
    # Sort top 5
    top_issues = sorted(issue_counts, key=issue_counts.get, reverse=True)[:5]

    conn.close()

    return jsonify({
        "total_products": total_products,
        "average_score": avg_score,
        "ratings": ratings,
        "top_issues": top_issues
    })

if __name__ == "__main__":
    app.run(debug=True)
