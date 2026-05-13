from flask import Flask, render_template, request, redirect, session, url_for
import random

app = Flask(__name__)
app.secret_key = "dev-secret-key-change-me"  # For demo only

FIXED_TRAINS = [
    {"name": "Shatabdi Exp", "time": "6:00 AM", "fare": 1020, "availability": 12},
    {"name": "Gomti Exp", "time": "10:15 AM", "fare": 850, "availability": 5},
    {"name": "Intercity Exp", "time": "4:30 PM", "fare": 680, "availability": 0},
]

CLASS_OPTIONS = ["Sleeper (SL)", "3AC", "2AC"]

def tatkal_charge_for(quota: str) -> int:
    return 200 if quota == "tatkal" else 0


def ensure_step_context():
    session.setdefault("data", {})


@app.get("/")
def index():
    return redirect(url_for("step_booking"))


@app.route("/step/booking", methods=["GET", "POST"])
def step_booking():
    ensure_step_context()
    if request.method == "POST":
        choice = request.form.get("booking", "yes")
        if choice == "no":
            session.clear()
            return "<h3>Okay! Have a great day 👋</h3>"  # simple end
        return redirect(url_for("step_quota"))
    return render_template("booking.html")


@app.route("/step/quota", methods=["GET", "POST"])
def step_quota():
    ensure_step_context()
    if request.method == "POST":
        quota = request.form.get("quota")
        if quota not in ("general", "tatkal"):
            return render_template("quota.html", error="Choose General or Tatkal")
        session["data"]["quota"] = quota
        return redirect(url_for("step_login"))
    return render_template("quota.html")


@app.route("/step/login", methods=["GET", "POST"])
def step_login():
    ensure_step_context()

    if request.method == "POST":
        action = request.form.get("action")
        if action == "send":
            email = request.form.get("email", "").strip()
            if not email:
                return render_template("login.html", error="Enter your email")
            otp = str(random.randint(100000, 999999))
            session["data"]["email"] = email
            session["data"]["otp"] = otp
            return render_template("login.html", otp=otp, email=email)

        if action == "verify":
            otp_expected = session["data"].get("otp")
            otp_entered = request.form.get("otp", "").strip()
            if not otp_expected:
                return render_template("login.html", error="Click Send OTP first")
            if otp_entered != otp_expected:
                return render_template("login.html", error="Incorrect OTP")
            session["data"]["logged_in"] = True
            return redirect(url_for("step_journey"))

    return render_template("login.html")


@app.route("/step/journey", methods=["GET", "POST"])
def step_journey():
    ensure_step_context()
    if request.method == "POST":
        from_station = request.form.get("from_station", "").strip()
        to_station = request.form.get("to_station", "").strip()
        date = request.form.get("date", "").strip()
        if not from_station or not to_station or not date:
            return render_template("journey.html", error="Fill From, To and Date")
        session["data"].update({
            "from_station": from_station,
            "to_station": to_station,
            "date": date,
        })
        return redirect(url_for("step_train"))
    return render_template("journey.html")


@app.route("/step/train", methods=["GET", "POST"])
def step_train():
    ensure_step_context()
    if request.method == "POST":
        idx = request.form.get("train_idx")
        try:
            idx = int(idx)
            train = FIXED_TRAINS[idx]
        except Exception:
            return render_template("train.html", trains=FIXED_TRAINS, error="Select a train")
        session["data"]["train"] = train
        return redirect(url_for("step_class"))
    return render_template("train.html", trains=FIXED_TRAINS)


@app.route("/step/class", methods=["GET", "POST"])
def step_class():
    ensure_step_context()
    if request.method == "POST":
        idx = request.form.get("class_idx")
        try:
            idx = int(idx)
            class_type = CLASS_OPTIONS[idx]
        except Exception:
            return render_template("class.html", error="Select a class")
        session["data"]["class_type"] = class_type
        return redirect(url_for("step_passenger"))
    return render_template("class.html", classes=CLASS_OPTIONS)


@app.route("/step/passenger", methods=["GET", "POST"])
def step_passenger():
    ensure_step_context()
    if request.method == "POST":
        passenger = {
            "name": request.form.get("name", "").strip(),
            "age": request.form.get("age", "").strip(),
            "gender": request.form.get("gender", "").strip(),
            "id_type": request.form.get("id_type", "").strip(),
            "id_number": request.form.get("id_number", "").strip(),
        }
        if not all(passenger.values()):
            return render_template("passenger.html", error="Fill all passenger fields")
        session["data"]["passenger"] = passenger
        return redirect(url_for("step_summary"))
    return render_template("passenger.html")


@app.route("/step/summary", methods=["GET", "POST"])
def step_summary():
    ensure_step_context()
    data = session.get("data", {})
    if request.method == "POST":
        if request.form.get("proceed") != "yes":
            session.clear()
            return "<h3>Booking Cancelled.</h3>"
        return redirect(url_for("step_payment"))

    quota = data.get("quota")
    train = data.get("train")
    if not quota or not train:
        return redirect(url_for("step_booking"))

    tatkal = tatkal_charge_for(quota)
    total = train["fare"] + tatkal

    summary = {
        "from_station": data.get("from_station"),
        "to_station": data.get("to_station"),
        "date": data.get("date"),
        "train_name": train["name"],
        "quota": quota,
        "class_type": data.get("class_type"),
        "passenger": data.get("passenger"),
        "fare": train["fare"],
        "tatkal": tatkal,
        "total": total,
    }
    return render_template("summary.html", summary=summary)


@app.route("/step/payment", methods=["GET", "POST"])
def step_payment():
    ensure_step_context()
    if request.method == "POST":
        pnr = random.randint(1000000000, 9999999999)
        session["data"]["pnr"] = pnr
        return redirect(url_for("step_done"))
    return render_template("payment.html")


@app.route("/step/done")
def step_done():
    data = session.get("data", {})
    pnr = data.get("pnr")
    return render_template("done.html", pnr=pnr)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

