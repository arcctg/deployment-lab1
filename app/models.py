import psycopg2
from psycopg2.extras import RealDictCursor


class Db:
    def __init__(self, config):
        self._config = config

    def _conn(self):
        return psycopg2.connect(
            host=self._config.db_host,
            port=self._config.db_port,
            dbname=self._config.db_name,
            user=self._config.db_user,
            password=self._config.db_password,
        )

    def list_notes_summary(self):
        with self._conn() as conn:
            return list_notes_summary(conn)

    def get_note_by_id(self, note_id):
        with self._conn() as conn:
            return get_note_by_id(conn, note_id)

    def create_note(self, title, content):
        with self._conn() as conn:
            return create_note(conn, title, content)


def get_connection(config):
    return psycopg2.connect(
        host=config.db_host,
        port=config.db_port,
        dbname=config.db_name,
        user=config.db_user,
        password=config.db_password,
    )


def get_note_by_id(conn, note_id):
    with conn.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute(
            "SELECT id, title, content, created_at FROM notes WHERE id = %s",
            (note_id,),
        )
        return cur.fetchone()


def create_note(conn, title, content):
    with conn.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute(
            "INSERT INTO notes (title, content) VALUES (%s, %s) RETURNING id, title, content, created_at",
            (title, content),
        )
        conn.commit()
        return cur.fetchone()


def list_notes_summary(conn):
    with conn.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute("SELECT id, title FROM notes ORDER BY created_at DESC")
        return cur.fetchall()
