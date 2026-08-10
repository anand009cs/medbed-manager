import json
from flask import Flask, flash, redirect, render_template, request, session, url_for
from flask_login import (
    LoginManager,
    UserMixin,
    current_user,
    login_required,
    login_user,
    logout_user,
)
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash

# App Setup
app = Flask(__name__)
app.secret_key = "Anandkaushik"

# Flask-Login Configuration
login_manager = LoginManager(app)
login_manager.login_view = "login"

# Database Configuration
app.config["SQLALCHEMY_DATABASE_URI"] = "mysql://root:@localhost/covid"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id)) or Hospitaluser.query.get(int(user_id))


# --- Models ---

class Test(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50))


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    srfid = db.Column(db.String(20), unique=True)
    email = db.Column(db.String(50))
    dob = db.Column(db.String(1000))


class Hospitaluser(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    hcode = db.Column(db.String(20))
    email = db.Column(db.String(50))
    password = db.Column(db.String(1000))


class Hospitaldata(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    hcode = db.Column(db.String(20), unique=True)
    hname = db.Column(db.String(100))
    normalbed = db.Column(db.Integer)
    hicubed = db.Column(db.Integer)
    icubed = db.Column(db.Integer)
    vbed = db.Column(db.Integer)


class Trig(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    hcode = db.Column(db.String(20))
    normalbed = db.Column(db.Integer)
    hicubed = db.Column(db.Integer)
    icubed = db.Column(db.Integer)
    vbed = db.Column(db.Integer)
    querys = db.Column(db.String(50))
    date = db.Column(db.String(50))


class Bookingpatient(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    srfid = db.Column(db.String(20), unique=True)
    bedtype = db.Column(db.String(100))
    hcode = db.Column(db.String(20))
    spo2 = db.Column(db.Integer)
    pname = db.Column(db.String(100))
    pphone = db.Column(db.String(100))
    paddress = db.Column(db.String(100))


# --- Routes ---

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/trigers")
def trigers():
    query = Trig.query.all()
    return render_template("trigers.html", query=query)


@app.route("/signup", methods=["POST", "GET"])
def signup():
    if request.method == "POST":
        srfid = request.form.get("srf")
        email = request.form.get("email")
        dob = request.form.get("dob")

        user = User.query.filter_by(srfid=srfid).first()
        email_user = User.query.filter_by(email=email).first()

        if user or email_user:
            flash("Email or SRFID is already taken", "warning")
            return render_template("usersignup.html")

        new_user = User(srfid=srfid, email=email, dob=dob)
        db.session.add(new_user)
        db.session.commit()

        flash("SignUp Success! Please Login", "success")
        return render_template("userlogin.html")

    return render_template("usersignup.html")


@app.route("/login", methods=["POST", "GET"])
def login():
    if request.method == "POST":
        srfid = request.form.get("srf")
        dob = request.form.get("dob")
        user = User.query.filter_by(srfid=srfid).first()

        # Fixed syntax error (changed '=' assignment to '==' equality check)
        if user and user.dob == dob:
            login_user(user)
            flash("Login Success", "info")
            return render_template("index.html")
        else:
            flash("Invalid Credentials", "danger")
            return render_template("userlogin.html")

    return render_template("userlogin.html")


@app.route("/hospitallogin", methods=["POST", "GET"])
def hospitallogin():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        user = Hospitaluser.query.filter_by(email=email).first()

        if user and user.password == password:
            login_user(user)
            flash("Login Success", "info")
            return render_template("index.html")
        else:
            flash("Invalid Credentials", "danger")
            return render_template("hospitallogin.html")

    return render_template("hospitallogin.html")


@app.route("/admin", methods=["POST", "GET"])
def admin():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        if username == "admin" and password == "admin":
            session["user"] = username
            flash("Login Success", "info")
            return render_template("addHosUser.html")
        else:
            flash("Invalid Credentials", "danger")

    return render_template("admin.html")


@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Logout Successful", "warning")
    return redirect(url_for("login"))


@app.route("/addHospitalUser", methods=["POST", "GET"])
def hospitalUser():
    if "user" in session and session["user"] == "admin":
        if request.method == "POST":
            hcode = (request.form.get("hcode") or "").upper()
            email = request.form.get("email")
            password = request.form.get("password")

            email_user = Hospitaluser.query.filter_by(email=email).first()
            if email_user:
                flash("Email or Hospital code is already taken", "warning")
                return render_template("addHosUser.html")

            query = Hospitaluser(hcode=hcode, email=email, password=password)
            db.session.add(query)
            db.session.commit()

            flash("Data Sent and Inserted Successfully", "success")
            return render_template("addHosUser.html")
    else:
        flash("Login and try Again", "warning")
        return render_template("admin.html")

    return render_template("addHosUser.html")


@app.route("/test")
def test():
    try:
        a = Test.query.all()
        return "MY DATABASE IS CONNECTED"
    except Exception as e:
        return f"MY DATABASE IS NOT CONNECTED: {e}"


@app.route("/logoutadmin")
def logoutadmin():
    session.pop("user", None)
    flash("You are logged out as admin", "primary")
    return redirect("/admin")


@app.route("/addhospitalinfo", methods=["POST", "GET"])
@login_required
def addhospitalinfo():
    email = current_user.email
    posts = Hospitaluser.query.filter_by(email=email).first()
    code = posts.hcode if posts else None
    postsdata = Hospitaldata.query.filter_by(hcode=code).first() if code else None

    if request.method == "POST":
        hcode = (request.form.get("hcode") or "").upper()
        hname = request.form.get("hname")
        nbed = request.form.get("normalbed")
        hbed = request.form.get("hicubeds")
        ibed = request.form.get("icubeds")
        vbed = request.form.get("ventbeds")

        huser = Hospitaluser.query.filter_by(hcode=hcode).first()
        hduser = Hospitaldata.query.filter_by(hcode=hcode).first()

        if hduser:
            flash("Data is already Present, you can update it.", "primary")
            return render_template("hospitaldata.html", postsdata=postsdata)

        if huser:
            query = Hospitaldata(
                hcode=hcode,
                hname=hname,
                normalbed=nbed,
                hicubed=hbed,
                icubed=ibed,
                vbed=vbed,
            )
            db.session.add(query)
            db.session.commit()
            flash("Data Is Added", "primary")
            return redirect("/addhospitalinfo")
        else:
            flash("Hospital Code does not exist", "warning")
            return redirect("/addhospitalinfo")

    return render_template("hospitaldata.html", postsdata=postsdata)


@app.route("/hedit/<string:id>", methods=["POST", "GET"])
@login_required
def hedit(id):
    posts = Hospitaldata.query.filter_by(id=id).first()

    if request.method == "POST":
        posts.hcode = (request.form.get("hcode") or "").upper()
        posts.hname = request.form.get("hname")
        posts.normalbed = request.form.get("normalbed")
        posts.hicubed = request.form.get("hicubeds")
        posts.icubed = request.form.get("icubeds")
        posts.vbed = request.form.get("ventbeds")

        db.session.commit()
        flash("Slot Updated", "info")
        return redirect("/addhospitalinfo")

    return render_template("hedit.html", posts=posts)


@app.route("/hdelete/<string:id>", methods=["POST", "GET"])
@login_required
def hdelete(id):
    post = Hospitaldata.query.filter_by(id=id).first()
    if post:
        db.session.delete(post)
        db.session.commit()
        flash("Data Deleted", "danger")
    return redirect("/addhospitalinfo")


@app.route("/pdetails", methods=["GET"])
@login_required
def pdetails():
    code = getattr(current_user, "srfid", None)
    data = Bookingpatient.query.filter_by(srfid=code).first() if code else None
    return render_template("detials.html", data=data)


@app.route("/slotbooking", methods=["POST", "GET"])
@login_required
def slotbooking():
    query1 = Hospitaldata.query.all()
    query = Hospitaldata.query.all()

    if request.method == "POST":
        srfid = request.form.get("srfid")
        bedtype = request.form.get("bedtype")
        hcode = request.form.get("hcode")
        spo2 = request.form.get("spo2")
        pname = request.form.get("pname")
        pphone = request.form.get("pphone")
        paddress = request.form.get("paddress")

        hospital = Hospitaldata.query.filter_by(hcode=hcode).first()
        checkpatient = Bookingpatient.query.filter_by(srfid=srfid).first()

        if checkpatient:
            flash("Already SRFID is registered", "warning")
            return render_template("booking.html", query=query, query1=query1)

        if not hospital:
            flash("Hospital Code does not exist", "warning")
            return render_template("booking.html", query=query, query1=query1)

        # Fixed iteration over single object instance
        seat = 0
        if bedtype == "NormalBed":
            seat = hospital.normalbed or 0
            if seat > 0:
                hospital.normalbed = seat - 1
        elif bedtype == "HICUBed":
            seat = hospital.hicubed or 0
            if seat > 0:
                hospital.hicubed = seat - 1
        elif bedtype == "ICUBed":
            seat = hospital.icubed or 0
            if seat > 0:
                hospital.icubed = seat - 1
        elif bedtype == "VENTILATORBed":
            seat = hospital.vbed or 0
            if seat > 0:
                hospital.vbed = seat - 1

        if seat > 0:
            res = Bookingpatient(
                srfid=srfid,
                bedtype=bedtype,
                hcode=hcode,
                spo2=spo2,
                pname=pname,
                pphone=pphone,
                paddress=paddress,
            )
            db.session.add(res)
            db.session.commit()
            flash("Slot is Booked. Kindly visit hospital for further procedure.", "success")
        else:
            flash("No available beds of this type.", "danger")

        return render_template("booking.html", query=query, query1=query1)

    return render_template("booking.html", query=query, query1=query1)


if __name__ == "__main__":
    app.run(debug=True)