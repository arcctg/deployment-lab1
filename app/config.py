from pathlib import Path

import yaml


CONFIG_PATHS = [
    Path("/etc/mywebapp/config.yaml"),
    Path(__file__).resolve().parent.parent / "config.local.yaml",
]


def load_config():
    for path in CONFIG_PATHS:
        if path.exists():
            with open(path, encoding="utf-8") as f:
                data = yaml.safe_load(f)
            return Config(
                host=data.get("host", "127.0.0.1"),
                port=int(data.get("port", 5000)),
                db_host=data["database"]["host"],
                db_port=int(data["database"].get("port", 5432)),
                db_name=data["database"]["name"],
                db_user=data["database"]["user"],
                db_password=data["database"]["password"],
            )
    raise FileNotFoundError(
        f"No config found. Create /etc/mywebapp/config.yaml or config.local.yaml"
    )


class Config:
    __slots__ = (
        "host",
        "port",
        "db_host",
        "db_port",
        "db_name",
        "db_user",
        "db_password",
    )

    def __init__(
        self,
        host="127.0.0.1",
        port=5000,
        db_host="localhost",
        db_port=5432,
        db_name="mywebapp",
        db_user="mywebapp",
        db_password="",
    ):
        self.host = host
        self.port = port
        self.db_host = db_host
        self.db_port = db_port
        self.db_name = db_name
        self.db_user = db_user
        self.db_password = db_password

    @property
    def db_dsn(self):
        return (
            f"postgresql://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"
        )
