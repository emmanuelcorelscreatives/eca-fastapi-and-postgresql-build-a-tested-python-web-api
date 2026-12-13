"""Local fixture ONLY. Never deploy this module or expose its token command."""
import argparse
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
import jwt
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session
from .auth import Verifier
from .db import configured_engine
from .main import create_app
from .models import Account


def key_path():
    return Path(os.environ.get('LAB_KEY_FILE', '.local/fixture-key.pem'))


def verifier():
    key = serialization.load_pem_private_key(key_path().read_bytes(), password=None)
    return key, Verifier(key.public_key())


def app():
    _, verify = verifier()
    return create_app(configured_engine(), verify)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['init-key','seed','token'])
    parser.add_argument('--subject', choices=['alice','bob','agent','admin'], default='alice')
    args = parser.parse_args()
    if args.command == 'init-key':
        path = key_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        # Exclusive create: never overwrite a previous fixture signing key.
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, 'wb') as stream:
            stream.write(key.private_bytes(serialization.Encoding.PEM,
                         serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
    elif args.command == 'seed':
        engine = configured_engine()
        try:
            with Session(engine) as db, db.begin():
                for subject, role in [('alice','requester'),('bob','requester'),
                                      ('agent','agent'),('admin','administrator')]:
                    db.execute(insert(Account).values(subject=subject, role=role)
                               .on_conflict_do_nothing(index_elements=['subject']))
        finally:
            engine.dispose()
    else:
        key, verify = verifier()
        now = datetime.now(timezone.utc)
        print(jwt.encode({'sub':args.subject, 'iss':verify.issuer, 'aud':verify.audience,
                          'iat':now, 'exp':now+timedelta(minutes=5)}, key, algorithm='RS256'))


if __name__ == '__main__':
    main()
