from flask import Blueprint

health_bp = Blueprint("health", __name__)


@health_bp.route("/health/alive")
def alive():
    return "OK", 200


@health_bp.route("/health/ready")
def ready():
    from flask import g
    try:
        with g.db._conn() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
        return "OK", 200
    except Exception as e:
        return str(e), 500
