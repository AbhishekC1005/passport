import re

import jwt
import httpx
from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
from config import tp_config
from loguru import logger
from typing import Dict, Any, Optional, List
from threading import Lock

# Module-level cache for public keys
public_keys_cache: Dict[str, Any] = {}
jwks_url: Optional[str] = None
cache_lock = Lock()


class JWTMiddleware(BaseHTTPMiddleware):
    def __init__(self, app: Any) -> None:
        super().__init__(app)
        self.excluded_paths: List[str] = tp_config["JWT"]["EXCLUDED_PATHS"]
        self.issuer: str = tp_config["JWT"]["ISSUER"]
        self.audience: str = tp_config["JWT"]["AUDIENCE"]
        self.algorithm: str = tp_config["JWT"]["ALGORITHM"]

    async def fetch_openid_config(self) -> None:
        global jwks_url
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{self.issuer}.well-known/openid-configuration")
            response.raise_for_status()
            config: Dict[str, Any] = response.json()
            jwks_url = config.get("jwks_uri")
            if not jwks_url:
                raise HTTPException(status_code=500, detail="Unable to obtain jwks_uri from OpenID Connect configuration")

    def get_signing_key(self, token: str) -> Any:
        global public_keys_cache, jwks_url
        with cache_lock:
            if not jwks_url:
                return JSONResponse(status_code=500, content={"detail": "JWKS URL is not set"})

            try:
                jwks_client = jwt.PyJWKClient(jwks_url)
                header: Dict[str, Any] = jwt.get_unverified_header(token)
                key: Any = public_keys_cache.get(header["kid"])
                if not key:
                    key = jwks_client.get_signing_key(header["kid"]).key
                    public_keys_cache[header["kid"]] = key
            except httpx.RequestError as exc:
                logger.error(f"An error occurred while requesting JWKS: {exc}")
                return JSONResponse(status_code=500, content={"detail": "Unable to fetch public keys from JWKS URL"})
            except httpx.HTTPStatusError as exc:
                logger.error(f"HTTP error occurred while requesting JWKS: {exc}")
                return JSONResponse(status_code=500, content={"detail": "Unable to fetch public keys from JWKS URL"})
            except Exception as exc:
                logger.error(f"An unexpected error occurred: {exc}")
                return JSONResponse(status_code=500,
                                    content={"detail": "An unexpected error occurred while fetching public keys"})
            return key

    async def dispatch(self, request: Request, call_next: Any) -> Any:

        # path = request.url.path
        # if any(re.match(pattern, path) for pattern in self.excluded_paths):
        #     response = await call_next(request)
        #     return response

        if request.url.path in self.excluded_paths:
            return await call_next(request)

        if not jwks_url:
            await self.fetch_openid_config()

        token: Optional[str] = request.headers.get("Authorization")
        if token is None:
            return JSONResponse(status_code=401, content={"detail": "Authorization header missing"})

        try:
            token = token.split(" ")[1]  # Assuming the token is in the format "Bearer <token>"
            unvalidated: Dict[str, Any] = jwt.decode(token, options={"verify_signature": False})

            unverified_header: Dict[str, Any] = jwt.get_unverified_header(token)
            rsa_key: Any = public_keys_cache.get(unverified_header["kid"])
            if rsa_key is None:
                rsa_key = self.get_signing_key(token)

            if rsa_key is None:
                raise HTTPException(status_code=401, detail="Invalid token")

            payload: Dict[str, Any] = jwt.decode(token, rsa_key, algorithms=[self.algorithm], audience=self.audience,
                                                 issuer=self.issuer)
            request.state.user = payload  # Store the payload in request state for later use
        # except jwt.ExpiredSignatureError as ex:
        #     return JSONResponse(status_code=401, content={"detail": "Token has expired: " + str(ex)})
        # except jwt.InvalidTokenError as ex:
        #     return JSONResponse(status_code=401, content={"detail": "Invalid token: " + str(ex)})
        except Exception as e:
            print(e)
        response = await call_next(request)
        return response
