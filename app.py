import os

import pymysql
from dotenv import load_dotenv
from flask import Flask, abort, redirect, render_template, request, url_for

load_dotenv()

app = Flask(__name__)

STAGES = ["初步接触", "需求确认", "方案报价", "已成交", "已流失"]


def get_conn():
    """每次请求新建连接，用完即关。小项目够用，也方便看清连接这件事。"""
    return pymysql.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "clientflow"),
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=False,
    )


@app.route("/")
def index():
    q = request.args.get("q", "").strip()
    db = get_conn()
    try:
        with db.cursor() as cur:
            base = """
                SELECT c.id, c.name, c.company, c.owner, c.stage, c.phone,
                       c.last_contact_at, COUNT(f.id) AS followup_count
                FROM customers c
                LEFT JOIN followups f ON f.customer_id = c.id
                {where}
                GROUP BY c.id
                ORDER BY c.id DESC
                LIMIT 50
            """
            if q:
                kw = f"%{q}%"
                cur.execute(base.format(where="WHERE c.name LIKE %s OR c.company LIKE %s OR c.owner LIKE %s"), (kw, kw, kw))
            else:
                cur.execute(base.format(where=""))
            rows = cur.fetchall()
    finally:
        db.close()
    return render_template("index.html", rows=rows, q=q, stages=STAGES)


@app.route("/customer/new", methods=["GET", "POST"])
def customer_new():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        owner = request.form.get("owner", "").strip()
        stage = request.form.get("stage", "初步接触")
        if not name or not owner:
            return render_template("customer_new.html", stages=STAGES, error="客户名称和跟进人必填"), 400
        if stage not in STAGES:
            stage = "初步接触"
        db = get_conn()
        try:
            with db.cursor() as cur:
                cur.execute(
                    "INSERT INTO customers (name, company, phone, owner, stage) VALUES (%s, %s, %s, %s, %s)",
                    (
                        name,
                        request.form.get("company", "").strip() or None,
                        request.form.get("phone", "").strip() or None,
                        owner,
                        stage,
                    ),
                )
            db.commit()
        finally:
            db.close()
        return redirect(url_for("index"))
    return render_template("customer_new.html", stages=STAGES, error=None)


@app.route("/customer/<int:cid>")
def customer_detail(cid):
    db = get_conn()
    try:
        with db.cursor() as cur:
            cur.execute("SELECT * FROM customers WHERE id = %s", (cid,))
            customer = cur.fetchone()
            if not customer:
                abort(404)
            cur.execute(
                "SELECT * FROM followups WHERE customer_id = %s ORDER BY created_at DESC, id DESC",
                (cid,),
            )
            followups = cur.fetchall()
    finally:
        db.close()
    return render_template("customer_detail.html", customer=customer, followups=followups, stages=STAGES)


@app.route("/customer/<int:cid>/followup", methods=["POST"])
def add_followup(cid):
    content = request.form.get("content", "").strip()
    if not content:
        return redirect(url_for("customer_detail", cid=cid))
    db = get_conn()
    try:
        with db.cursor() as cur:
            cur.execute("UPDATE customers SET last_contact_at = NOW() WHERE id = %s", (cid,))
            cur.execute("INSERT INTO followups (customer_id, content) VALUES (%s, %s)", (cid, content))
        db.commit()
    finally:
        db.close()
    return redirect(url_for("customer_detail", cid=cid))


@app.route("/stats")
def stats():
    db = get_conn()
    try:
        with db.cursor() as cur:
            cur.execute(
                """
                SELECT owner, COUNT(*) AS customer_count,
                       SUM(stage = '已成交') AS won_count
                FROM customers
                GROUP BY owner
                ORDER BY customer_count DESC
                """
            )
            by_owner = cur.fetchall()
            cur.execute(
                """
                SELECT id, name, company, owner, last_contact_at
                FROM customers
                WHERE last_contact_at IS NULL
                   OR last_contact_at < DATE_SUB(NOW(), INTERVAL 30 DAY)
                ORDER BY last_contact_at IS NULL DESC, last_contact_at ASC
                """
            )
            silent = cur.fetchall()
    finally:
        db.close()
    return render_template("stats.html", by_owner=by_owner, silent=silent)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
