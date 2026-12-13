import os
from pathlib import Path
from urllib.parse import quote

environment = os.environ["APP_ENV"]
host = os.environ["DATABASE_HOST"]
user = os.environ["DATABASE_USER"]
name = os.environ["DATABASE_NAME"]
secret_path = Path(os.environ["DATABASE_PASSWORD_FILE"])
password = secret_path.read_text(encoding="utf-8")
if not password:
    raise ValueError("missing database password")

database_url = (
    f"postgresql+psycopg://{quote(user, safe='')}:"
    f"{quote(password, safe='')}@{host}:5432/{quote(name, safe='')}"
)
print(
    f"environment={environment}; host={host}; secret_read=yes; "
    f"database_url=constructed (not printed)"
)
