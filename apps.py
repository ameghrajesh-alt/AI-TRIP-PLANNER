from flask import Flask, render_template_string, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = "travel_secret"

# ------------------ USER STORAGE (TEMP) ------------------
USERS = {}

# ------------------ DESTINATION COST LOGIC ------------------
def generate_plan(destination, days, interest):
    hotel = 2200
    activity = 1000
    cab = 3000

    total = (hotel + activity) * days + cab

    itinerary = [
        f"Day {i}: Sightseeing and local activities in {destination}"
        for i in range(1, days + 1)
    ]

    return {
        "destination": destination,
        "interest": interest,
        "hotel": "3-Star City Hotel",
        "cab": "AC Sedan",
        "itinerary": itinerary,
        "total": total
    }

# ------------------ BASE STYLE ------------------
STYLE = """
<style>
body { margin:0; font-family: 'Segoe UI', sans-serif; background:#f5f7fb; }
header { background:#1f2933; color:white; padding:15px; text-align:center; }
.container { max-width:900px; margin:auto; padding:30px; }
.card { background:white; padding:30px; border-radius:12px; box-shadow:0 10px 25px rgba(0,0,0,0.08); }
input, select, button {
    width:100%; padding:12px; margin-top:12px;
    border-radius:6px; border:1px solid #ccc;
}
button {
    background:#2563eb; color:white; border:none;
    font-size:16px; cursor:pointer;
}
button:hover { background:#1e40af; }
a { text-decoration:none; color:#2563eb; }
.nav { text-align:right; margin-bottom:15px; }
</style>
"""

# ------------------ REGISTER ------------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        USERS[request.form["email"]] = request.form["password"]
        return redirect(url_for("login"))

    return render_template_string(f"""
    {STYLE}
    <header><h2>User Registration</h2></header>
    <div class="container">
    <div class="card">
        <form method="POST">
            <input name="email" placeholder="Email" required>
            <input type="password" name="password" placeholder="Password" required>
            <button>Create Account</button>
        </form>
        <p>Already registered? <a href="/login">Login</a></p>
    </div>
    </div>
    """)

# ------------------ LOGIN ------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if USERS.get(request.form["email"]) == request.form["password"]:
            session["user"] = request.form["email"]
            return redirect(url_for("planner"))

    return render_template_string(f"""
    {STYLE}
    <header><h2>User Login</h2></header>
    <div class="container">
    <div class="card">
        <form method="POST">
            <input name="email" placeholder="Email" required>
            <input type="password" name="password" placeholder="Password" required>
            <button>Login</button>
        </form>
        <p>No account? <a href="/register">Register</a></p>
    </div>
    </div>
    """)

# ------------------ PLANNER PAGE ------------------
@app.route("/planner", methods=["GET", "POST"])
def planner():
    if "user" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        session["plan"] = generate_plan(
            request.form["destination"],
            int(request.form["days"]),
            request.form["interest"]
        )
        session["budget"] = int(request.form["budget"])
        return redirect(url_for("result"))

    return render_template_string(f"""
    {STYLE}
    <header><h2>Travel Planner</h2></header>
    <div class="container">
    <div class="card">
        <form method="POST">
            <input name="destination" placeholder="Enter any destination" required>
            <input type="number" name="budget" placeholder="Budget (₹)" required>
            <input type="number" name="days" placeholder="Days" required>
            <select name="interest">
                <option>Beach</option>
                <option>Hill</option>
                <option>Historical</option>
                <option>Nature</option>
                <option>Adventure</option>
            </select>
            <button>Generate Plan</button>
        </form>
    </div>
    </div>
    """)

# ------------------ RESULT PAGE ------------------
@app.route("/result")
def result():
    plan = session.get("plan")
    budget = session.get("budget")

    return render_template_string(f"""
    {STYLE}
    <header><h2>Travel Plan Details</h2></header>
    <div class="container">
    <div class="card">
        <p><b>Destination:</b> {plan['destination']}</p>
        <p><b>Travel Type:</b> {plan['interest']}</p>
        <p><b>Hotel:</b> {plan['hotel']}</p>
        <p><b>Cab:</b> {plan['cab']}</p>

        <h4>Itinerary</h4>
        <ul>
            {''.join(f"<li>{d}</li>" for d in plan['itinerary'])}
        </ul>

        <h3>Total Cost: ₹ {plan['total']}</h3>

        <p style="color:{'red' if plan['total'] > budget else 'green'}">
            {"Budget Exceeded" if plan['total'] > budget else "Within Budget"}
        </p>
    </div>
    </div>
    """)

# ------------------ LOGOUT ------------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# ------------------ RUN ------------------
if __name__ == "__main__":
    app.run(debug=True)
