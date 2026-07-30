from flask import Flask, render_template, request, redirect
from flask_pymongo import PyMongo

app = Flask(__name__)

app.config["MONGO_URI"] = "mongodb://localhost:27017/courier_db"
mongo = PyMongo(app)


@app.route("/")
def home():
    return render_template("home.html")

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        user = mongo.db.customers.find_one({
            "email": email,
            "password": password
        })

        if user:
            return redirect("/dashboard")

    return render_template("login.html")

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        phone = request.form["phone"]
        password = request.form["password"]

        mongo.db.customers.insert_one({
            "name": name,
            "email": email,
            "phone": phone,
            "password": password
        })

        return redirect("/login")

    return render_template("register.html")

@app.route("/booking", methods=["GET", "POST"])
def booking():

    if request.method == "POST":

        sender = request.form["sender"]
        receiver = request.form["receiver"]
        pickup = request.form["pickup"]
        delivery = request.form["delivery"]
        weight = request.form["weight"]
        shipment_type = request.form["type"]

        count = mongo.db.shipments.count_documents({})
        tracking_id = "CTS" + str(1001 + count)

        mongo.db.shipments.insert_one({
            "tracking_id": tracking_id,
            "sender": sender,
            "receiver": receiver,
            "pickup": pickup,
            "delivery": delivery,
            "weight": weight,
            "shipment_type": shipment_type,
            "status": "Booked"
        })

        return render_template(
            "booking_success.html",
            tracking_id=tracking_id
        )

    return render_template("booking.html")

@app.route("/tracking", methods=["GET", "POST"])
def tracking():

    shipment = None

    if request.method == "POST":

        tracking_id = request.form["tracking_id"]

        shipment = mongo.db.shipments.find_one(
            {"tracking_id": tracking_id}
        )

    
        return render_template(
                "tracking.html",
                shipment=shipment)
            

    return render_template(
        "tracking.html",
        shipment=shipment,
        show_next=False
    )

@app.route("/dashboard")
def dashboard():

    shipments = mongo.db.shipments.find()

    return render_template(
        "dashboard.html",
        shipments=shipments
    )


@app.route("/branch", methods=["GET", "POST"])
def branch():

    if request.method == "POST":

        branch_name = request.form["branch_name"]
        city = request.form["city"]

        mongo.db.branches.insert_one({
            "branch_name": branch_name,
            "city": city
        })

        return redirect("/delivery")

    return render_template("branch.html")


@app.route("/delivery", methods=["GET", "POST"])
def delivery():

    if request.method == "POST":

        tracking_id = request.form["tracking_id"]
        location = request.form["location"]
        status = request.form["status"]

        mongo.db.shipments.update_one(
            {"tracking_id": tracking_id},
            {
                "$set": {
                    "location": location,
                    "status": status
                }
            }
        )

        return redirect("/tracking")

    return render_template("delivery.html")


@app.route("/notifications")
def notifications():
    return render_template("notifications.html")

@app.route("/reports")
def reports():

    total = mongo.db.shipments.count_documents({})

    booked = mongo.db.shipments.count_documents({
        "status": "Booked"
    })

    transit = mongo.db.shipments.count_documents({
        "status": "In Transit"
    })

    delivered = mongo.db.shipments.count_documents({
        "status": "Delivered"
    })

    return render_template(
        "reports.html",
        total=total,
        booked=booked,
        transit=transit,
        delivered=delivered
    )

if __name__ == "__main__":
    app.run(debug=True)