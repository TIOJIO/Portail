import os
import requests
from jose import jwt
from fastapi import HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

OIDC_ISSUER = os.getenv("OIDC_ISSUER")

security = HTTPBearer()


def get_openid_config():
    url = f"{OIDC_ISSUER}.well-known/openid-configuration"
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"OIDC config unreachable: {str(e)}")


def get_jwks():
    config = get_openid_config()
    jwks_uri = config.get("jwks_uri")

    if not jwks_uri:
        raise HTTPException(status_code=500, detail="jwks_uri not found in OIDC config")

    try:
        response = requests.get(jwks_uri, timeout=5)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"JWKS unreachable: {str(e)}")


def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials

    jwks = get_jwks()  # récupère dynamiquement

    try:
        header = jwt.get_unverified_header(token)

        key = None
        for jwk in jwks["keys"]:
            if jwk["kid"] == header["kid"]:
                key = jwk
                break

        if key is None:
            raise HTTPException(status_code=401, detail="Invalid token key")

        payload = jwt.decode(
            token,
            key,
            algorithms=["RS256"],
            audience=None,
            options={"verify_aud": False},
        )
        return payload

    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired token")