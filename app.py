
from flask import Flask, request, redirect, url_for, session, flash, render_template_string, send_from_directory
import sqlite3, os, hashlib, math
from datetime import datetime
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from PIL import Image

APP_DIR=os.path.dirname(os.path.abspath(__file__))
DB=os.path.join(APP_DIR,"lost_found.db")
UPLOAD_DIR=os.path.join(APP_DIR,"uploads")
os.makedirs(UPLOAD_DIR,exist_ok=True)
app=Flask(__name__)
app.secret_key=os.environ.get("SECRET_KEY","change-this-secret-key-for-production")
app.config["MAX_CONTENT_LENGTH"]=5*1024*1024
ALLOWED={"png","jpg","jpeg","webp"}

def db():
    c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; return c
def init_db():
    with db() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username TEXT UNIQUE, password TEXT, role TEXT);
        CREATE TABLE IF NOT EXISTS items(id INTEGER PRIMARY KEY, user_id INTEGER, kind TEXT, title TEXT, description TEXT, location TEXT, image TEXT, image_hash TEXT, created TEXT);
        CREATE TABLE IF NOT EXISTS notifications(id INTEGER PRIMARY KEY, user_id INTEGER, message TEXT, item_id INTEGER, created TEXT, seen INTEGER DEFAULT 0);
        """)
        if not c.execute("SELECT id FROM users WHERE username='admin'").fetchone():
            c.execute("INSERT INTO users(username,password,role) VALUES(?,?,?)",("admin",generate_password_hash("Admin@123"),"admin"))
def login_required(f):
    @wraps(f)
    def w(*a,**k):
        if "uid" not in session: return redirect(url_for("login"))
        return f(*a,**k)
    return w
def image_hash(path):
    try:
        im=Image.open(path).convert("L").resize((8,8))
        px=list(im.getdata()); avg=sum(px)/len(px)
        return "".join("1" if p>=avg else "0" for p in px)
    except: return ""
def hash_distance(a,b):
    return sum(x!=y for x,y in zip(a,b)) if a and b and len(a)==len(b) else 64
def notify(uid,msg,item_id):
    with db() as c: c.execute("INSERT INTO notifications(user_id,message,item_id,created) VALUES(?,?,?,?)",(uid,msg,item_id,datetime.now().strftime("%d %b %Y, %I:%M %p")))
def current_user():
    with db() as c: return c.execute("SELECT * FROM users WHERE id=?",(session["uid"],)).fetchone()
def layout(content):
    return render_template_string(BASE,content=content,user=current_user() if "uid" in session else None)
BASE="""<!doctype html><html><head><meta charset=utf-8><meta name=viewport content='width=device-width, initial-scale=1'><title>Campus Lost & Found</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f3f6fb;color:#17243a;font:15px Arial,sans-serif}.top{background:#142b4a;color:white;padding:18px 5%;display:flex;justify-content:space-between;align-items:center}.brand{font-size:21px;font-weight:700}.top a{color:#dce8f8;text-decoration:none;margin-left:18px}.wrap{max-width:1100px;margin:30px auto;padding:0 18px}.card{background:white;border:1px solid #e3eaf2;border-radius:14px;padding:24px;margin-bottom:20px;box-shadow:0 5px 20px #19385b0b}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:18px}h1{font-size:28px;margin:0 0 8px}h2{font-size:20px;margin-top:0}.muted{color:#718096}.btn{display:inline-block;background:#1767c2;color:white;padding:11px 16px;border:0;border-radius:8px;text-decoration:none;cursor:pointer;font-weight:600}.btn.alt{background:#eaf2fc;color:#175ba5}.btn.red{background:#bd3545}input,textarea,select{width:100%;padding:12px;border:1px solid #ccd7e4;border-radius:8px;margin:7px 0 15px;font:inherit}label{font-weight:600}.item img{width:100%;height:180px;object-fit:cover;border-radius:9px;background:#edf1f6}.tag{display:inline-block;background:#e9f3ff;color:#145ca6;padding:5px 9px;border-radius:20px;font-size:12px;font-weight:bold}.notice{padding:12px;background:#fff7df;border-radius:8px;margin:10px 0}.success{background:#e8f8ef}.navsmall{font-size:13px}.empty{padding:25px;text-align:center;color:#718096}@media(max-width:600px){.top{display:block}.top nav{margin-top:12px}.top a{margin:0 12px 0 0}}
</style></head><body><header class=top><div class=brand>◈ Campus Lost & Found</div><nav>{% if user %}<span class=navsmall>{{user['username']}} · {{user['role']|title}}</span><a href='/'>Dashboard</a><a href='/add'>Report item</a><a href='/notifications'>Notifications</a>{% if user['role']=='admin' %}<a href='/admin'>Admin</a>{% endif %}<a href='/logout'>Logout</a>{% endif %}</nav></header><main class=wrap>{{content|safe}}</main></body></html>"""
@app.route("/")
@login_required
def home():
    u=current_user()
    with db() as c:
        items=c.execute("SELECT items.*,users.username FROM items JOIN users ON users.id=items.user_id ORDER BY items.id DESC").fetchall()
        unread=c.execute("SELECT COUNT(*) n FROM notifications WHERE user_id=? AND seen=0",(u["id"],)).fetchone()["n"]
    cards=""
    for x in items:
        cards+=f"""<div class='card item'><img src='/uploads/{x['image']}'><p><span class=tag>{x['kind'].upper()}</span></p><h2>{x['title']}</h2><p>{x['description']}</p><p class=muted>📍 {x['location']} · Posted by {x['username']}</p></div>"""
    content=f"""<div class=card><h1>Find what matters. Return what belongs.</h1><p class=muted>Report lost or found belongings on campus. When a likely match is detected, both reporters receive an in-app notification.</p><a class=btn href='/add'>＋ Report an item</a> <a class='btn alt' href='/notifications'>Notifications ({unread})</a></div><h2>Recent reports</h2><div class=grid>{cards or '<div class="card empty">No reports yet. Be the first to add one.</div>'}</div>"""
    return layout(content)
@app.route("/register",methods=["GET","POST"])
def register():
    if request.method=="POST":
        name=request.form["username"].strip(); pw=request.form["password"]
        if len(name)<3 or len(pw)<6: flash("Username must be 3+ characters and password 6+ characters.")
        else:
            try:
                with db() as c: c.execute("INSERT INTO users(username,password,role) VALUES(?,?,?)",(name,generate_password_hash(pw),"student"))
                flash("Account created. Please log in."); return redirect(url_for("login"))
            except sqlite3.IntegrityError: flash("That username is already taken.")
    return layout("""<div class=card style='max-width:480px;margin:auto'><h1>Create student account</h1><form method=post><label>Username</label><input name=username required minlength=3><label>Password</label><input type=password name=password required minlength=6><button class=btn>Create account</button></form><a href=/login>Already registered? Log in</a></div>""")
@app.route("/login",methods=["GET","POST"])
def login():
    if request.method=="POST":
        with db() as c: u=c.execute("SELECT * FROM users WHERE username=?",(request.form["username"].strip(),)).fetchone()
        if u and check_password_hash(u["password"],request.form["password"]):
            session["uid"]=u["id"]; return redirect(url_for("home"))
        flash("Incorrect username or password.")
    return layout("""<div class=card style='max-width:480px;margin:auto'><h1>Welcome back</h1><p class=muted>Sign in to your campus account.</p><form method=post><label>Username</label><input name=username required><label>Password</label><input type=password name=password required><button class=btn>Log in</button></form><p>New student? <a href=/register> Create an account</a></p><div class=notice><b>Demo admin login</b><br>Username: admin<br>Password: Admin@123</div></div>""")
@app.route("/logout")
def logout(): session.clear(); return redirect(url_for("login"))
@app.route("/add",methods=["GET","POST"])
@login_required
def add():
    if request.method=="POST":
        f=request.files.get("image"); title=request.form["title"].strip()
        if not f or not f.filename or f.filename.rsplit(".",1)[-1].lower() not in ALLOWED:
            flash("Please upload a JPG, PNG, or WEBP image.")
        else:
            fn=hashlib.sha256(os.urandom(16)).hexdigest()[:18]+"_"+secure_filename(f.filename)
            path=os.path.join(UPLOAD_DIR,fn); f.save(path); ih=image_hash(path)
            kind=request.form["kind"]; u=current_user()
            with db() as c:
                cur=c.execute("INSERT INTO items(user_id,kind,title,description,location,image,image_hash,created) VALUES(?,?,?,?,?,?,?,?)",(u["id"],kind,title,request.form["description"],request.form["location"],fn,ih,datetime.now().isoformat()))
                new_id=cur.lastrowid
                opposite="found" if kind=="lost" else "lost"
                candidates=c.execute("SELECT * FROM items WHERE id<>? AND kind=?",(new_id,opposite)).fetchall()
                matches=[]
                for old in candidates:
                    textscore=(title.lower() in (old["title"]+" "+old["description"]).lower() or old["title"].lower() in (title+" "+request.form["description"]).lower())
                    dist=hash_distance(ih,old["image_hash"])
                    if textscore or dist<=10: matches.append(old)
                for old in matches:
                    msg=f"Possible match: '{title}' may match '{old['title']}'. Please review the reports."
                    notify(u["id"],msg,new_id); notify(old["user_id"],msg,new_id)
            flash("Report submitted successfully." + (f" {len(matches)} possible match(es) found; notifications sent to both reporters." if matches else " We will check for matching reports when another item is submitted."))
            return redirect(url_for("home"))
    return layout("""<div class=card style='max-width:650px;margin:auto'><h1>Report an item</h1><p class=muted>Use a clear photo and add useful details. Do not include private or sensitive information.</p><form method=post enctype=multipart/form-data><label>Report type</label><select name=kind><option value=lost>Lost item</option><option value=found>Found item</option></select><label>Item name</label><input name=title placeholder='e.g. Black leather wallet' required><label>Description</label><textarea name=description rows=4 placeholder='Colour, brand, distinctive features...' required></textarea><label>Last seen / found location</label><input name=location placeholder='e.g. Library, Block A' required><label>Upload item picture</label><input type=file name=image accept='.jpg,.jpeg,.png,.webp' required><button class=btn>Submit report</button></form></div>""")
@app.route("/notifications")
@login_required
def notifications():
    u=current_user()
    with db() as c:
        rows=c.execute("SELECT * FROM notifications WHERE user_id=? ORDER BY id DESC",(u["id"],)).fetchall()
        c.execute("UPDATE notifications SET seen=1 WHERE user_id=?",(u["id"],))
    html="".join(f"<div class='card {'success' if not n['seen'] else ''}'><b>{n['message']}</b><p class=muted>{n['created']}</p></div>" for n in rows)
    return layout("<h1>Notifications</h1>"+(html or "<div class='card empty'>You have no notifications yet.</div>"))
@app.route("/admin")
@login_required
def admin():
    if current_user()["role"]!="admin": return "Access denied",403
    with db() as c:
        users=c.execute("SELECT id,username,role FROM users ORDER BY id").fetchall()
        items=c.execute("SELECT items.*,users.username FROM items JOIN users ON users.id=items.user_id ORDER BY items.id DESC").fetchall()
    uhtml="".join(f"<p>{x['username']} — {x['role']}</p>" for x in users)
    ihtml="".join(f"<tr><td>{x['id']}</td><td>{x['title']}</td><td>{x['kind']}</td><td>{x['username']}</td></tr>" for x in items)
    return layout(f"<div class=card><h1>Admin dashboard</h1><h2>Users</h2>{uhtml}</div><div class=card><h2>All item reports</h2><table width=100%>{ihtml}</table></div>")
@app.route("/uploads/<path:filename>")
@login_required
def uploads(filename): return send_from_directory(UPLOAD_DIR,filename)
@app.errorhandler(413)
def too_large(e): return "Image too large. Maximum upload size is 5 MB.",413
@app.context_processor
def inject_flash():
    from flask import get_flashed_messages
    msgs=get_flashed_messages()
    return {"flash_messages":msgs}
@app.after_request
def add_flash(r):
    if r.content_type and "text/html" in r.content_type:
        # Inject flash messages into rendered pages
        pass
    return r
# Flash display helper added to base template
BASE=BASE.replace("<main class=wrap>{{content|safe}}</main>","<main class=wrap>{% for m in get_flashed_messages() %}<div class='notice'>{{m}}</div>{% endfor %}{{content|safe}}</main>")
init_db()
if __name__=="__main__":
    print("\\nCampus Lost & Found is starting...")
    print("Open http://127.0.0.1:5000 in your browser")
    print("Admin login: admin / Admin@123\\n")
    app.run(host="127.0.0.1",port=5000,debug=False)
