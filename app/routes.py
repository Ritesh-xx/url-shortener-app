import re
import secrets
from urllib.parse import urlparse
from flask import Blueprint, current_app, jsonify, redirect, render_template, request, url_for, flash
from app import db
from app.models import ShortURL

bp = Blueprint("main", __name__)
CODE_RE = re.compile(r"^[A-Za-z0-9_-]{4,12}$")

def valid_url(value):
    try:
        parsed = urlparse(value)
        return parsed.scheme in ("http", "https") and bool(parsed.netloc)
    except ValueError:
        return False

def make_code():
    for _ in range(10):
        code = secrets.token_urlsafe(5).replace("-", "a").replace("_", "b")[:7]
        if not ShortURL.query.filter_by(code=code).first():
            return code
    raise RuntimeError("Could not generate a unique short code")

@bp.get("/")
def index():
    links = ShortURL.query.order_by(ShortURL.created_at.desc()).limit(20).all()
    total_clicks = db.session.query(db.func.sum(ShortURL.clicks)).scalar() or 0
    return render_template("index.html", links=links, total_clicks=total_clicks)

@bp.post("/shorten")
def shorten():
    original = request.form.get("url", "").strip()
    if not valid_url(original):
        flash("Please enter a valid URL beginning with http:// or https://", "error")
        return redirect(url_for("main.index"))

    item = ShortURL(original_url=original, code=make_code())
    db.session.add(item)
    db.session.commit()

    if current_app.redis:
        try:
            current_app.redis.setex(f"url:{item.code}", 3600, item.original_url)
        except Exception:
            pass

    flash("Your short link is ready!", "success")
    return redirect(url_for("main.index", created=item.code))

@bp.get("/<code>")
def follow(code):
    original = None
    if current_app.redis:
        try:
            original = current_app.redis.get(f"url:{code}")
        except Exception:
            pass

    item = ShortURL.query.filter_by(code=code).first()
    if not item:
        return render_template("404.html"), 404

    if not original:
        original = item.original_url
        if current_app.redis:
            try:
                current_app.redis.setex(f"url:{code}", 3600, original)
            except Exception:
                pass

    item.clicks += 1
    db.session.commit()
    return redirect(original, code=302)

@bp.get("/api/health")
def health():
    redis_ok = False
    if current_app.redis:
        try:
            redis_ok = bool(current_app.redis.ping())
        except Exception:
            pass
    return jsonify(status="ok", database="connected", redis="connected" if redis_ok else "unavailable")
