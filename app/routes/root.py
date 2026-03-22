from flask import Blueprint

root_bp = Blueprint("root", __name__)


@root_bp.route("/")
def index():
    from flask import request
    accept = request.headers.get("Accept", "")
    if "text/html" not in accept:
        return "Accept: text/html required", 406
    endpoints = [
        "GET /notes - list all notes (id, title)",
        "POST /notes - create note (title, content)",
        "GET /notes/<id> - get note details",
    ]
    rows = "".join(f"<li>{e}</li>" for e in endpoints)
    return (
        "<!DOCTYPE html><html><body>"
        "<h1>Notes Service API</h1><ul>"
        f"{rows}"
        "</ul></body></html>"
    ), 200, {"Content-Type": "text/html"}
