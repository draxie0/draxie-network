from flask import Flask,request,redirect,session
import sqlite3

app=Flask(__name__)
app.secret_key="draxie_secret"

db=sqlite3.connect("draxie.db",check_same_thread=False)
cur=db.cursor()

cur.execute("CREATE TABLE IF NOT EXISTS users(email TEXT,password TEXT)")
cur.execute("CREATE TABLE IF NOT EXISTS messages(user TEXT,text TEXT)")
cur.execute("CREATE TABLE IF NOT EXISTS visits(ip TEXT)")
db.commit()

def page(c):

    return f"""
<html>

<head>

<title>DRAXIE NETWORK</title>

<style>

body{{
background:black;
color:#00ff9f;
font-family:monospace;
text-align:center;
}}

h1{{text-shadow:0 0 20px #00ff9f}}

.box{{
border:1px solid #00ff9f;
width:320px;
margin:auto;
margin-top:20px;
padding:20px;
}}

input,button{{
background:black;
border:1px solid #00ff9f;
color:#00ff9f;
padding:8px;
}}

a{{color:#00ff9f}}

</style>

</head>

<body>

<h1>DRAXIE NETWORK</h1>

{c}

</body>

</html>
"""

@app.route("/")
def home():

    ip=request.remote_addr
    cur.execute("INSERT INTO visits VALUES(?)",(ip,))
    db.commit()

    return page("""

<div class=box>

<h2>Login</h2>

<form method=POST action="/login">

<input name=email placeholder=email><br><br>
<input name=password type=password placeholder=password><br><br>

<button>Login</button>

</form>

</div>

<div class=box>

<h2>Register</h2>

<form method=POST action="/register">

<input name=email placeholder=email><br><br>
<input name=password type=password placeholder=password><br><br>

<button>Register</button>

</form>

</div>

""")

@app.route("/register",methods=["POST"])
def register():

    email=request.form["email"]
    pw=request.form["password"]

    cur.execute("INSERT INTO users VALUES(?,?)",(email,pw))
    db.commit()

    return redirect("/")

@app.route("/login",methods=["POST"])
def login():

    email=request.form["email"]
    pw=request.form["password"]

    cur.execute("SELECT * FROM users WHERE email=? AND password=?",(email,pw))
    user=cur.fetchone()

    if user:
        session["user"]=email
        return redirect("/dashboard")

    return "login failed"

@app.route("/dashboard",methods=["GET","POST"])
def dash():

    if "user" not in session:
        return redirect("/")

    if request.method=="POST":

        msg=request.form["msg"]

        cur.execute("INSERT INTO messages VALUES(?,?)",(session["user"],msg))
        db.commit()

    cur.execute("SELECT * FROM messages")
    msgs=cur.fetchall()

    chat=""

    for m in msgs:
        chat+=f"<p><b>{m[0]}</b>: {m[1]}</p>"

    return page(f"""

<div class=box>

<h2>Welcome {session['user']}</h2>

<form method=POST>

<input name=msg placeholder="message">
<button>Send</button>

</form>

{chat}

</div>

<div class=box>

<a href="/members">Members</a>

</div>

""")

@app.route("/members")
def members():

    cur.execute("SELECT email FROM users")
    users=cur.fetchall()

    html=""

    for u in users:
        html+=f"<p>{u[0]}</p>"

    return page(f"""

<div class=box>

<h2>Members</h2>

{html}

</div>

""")

app.run(host="0.0.0.0",port=10000)
