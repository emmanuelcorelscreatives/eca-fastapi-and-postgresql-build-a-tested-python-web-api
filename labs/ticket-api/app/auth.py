from dataclasses import dataclass
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

bearer = HTTPBearer(auto_error=False)

@dataclass(frozen=True)
class Verifier:
    public_key: object
    issuer: str = 'https://fixture.invalid/'
    audience: str = 'ticket-api-local'

    def verify(self, token):
        claims = jwt.decode(token, self.public_key, algorithms=['RS256'],
                            issuer=self.issuer, audience=self.audience,
                            options={'require': ['iss','aud','sub','exp','iat']})
        if not isinstance(claims['sub'], str) or not claims['sub'].strip():
            raise jwt.InvalidTokenError('Subject required')
        return claims['sub']


def identity_dependency(verifier):
    def identity(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)):
        try:
            if credentials is None:
                raise jwt.InvalidTokenError('Missing credentials')
            return verifier.verify(credentials.credentials)
        except jwt.InvalidTokenError:
            raise HTTPException(401, 'Invalid credentials', headers={'WWW-Authenticate':'Bearer'}) from None
    return identity
