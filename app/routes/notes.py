from flask import Blueprint, request, jsonify

notes_bp = Blueprint("notes", __name__)


def notes_list_html(notes):
    rows = "".join(
        f"<tr><td>{n['id']}</td><td>{n['title']}</td></tr>" for n in notes
    )
    return f"<!DOCTYPE html><html><body><table><tr><th>id</th><th>title</th></tr>{rows}</table></body></html>"


def note_detail_html(note):
    if not note:
        return None
    return (
        "<!DOCTYPE html><html><body>"
        f"<p>id: {note['id']}</p>"
        f"<p>title: {note['title']}</p>"
        f"<p>created_at: {note['created_at']}</p>"
        f"<p>content: {note['content']}</p>"
        "</body></html>"
    )


@notes_bp.route("/notes", methods=["GET"])
def list_notes():
    from flask import g
    notes = g.db.list_notes_summary()
    accept = request.headers.get("Accept", "application/json")
    if "text/html" in accept:
        return notes_list_html(notes), 200, {"Content-Type": "text/html"}
    return jsonify([{"id": n["id"], "title": n["title"]} for n in notes])


@notes_bp.route("/notes", methods=["POST"])
def create_note():
    from flask import g
    data = request.get_json(force=True, silent=True) or request.form
    title = data.get("title")
    content = data.get("content", "")
    if not title:
        return jsonify({"error": "title required"}), 400
    note = g.db.create_note(title, content)
    accept = request.headers.get("Accept", "application/json")
    if "text/html" in accept:
        html = note_detail_html(note)
        return html, 201, {"Content-Type": "text/html"}
    return jsonify(dict(note)), 201


@notes_bp.route("/notes/<int:note_id>")
def get_note(note_id):
    from flask import g
    note = g.db.get_note_by_id(note_id)
    if not note:
        return jsonify({"error": "not found"}), 404
    accept = request.headers.get("Accept", "application/json")
    if "text/html" in accept:
        html = note_detail_html(note)
        return html, 200, {"Content-Type": "text/html"}
    return jsonify(dict(note))
