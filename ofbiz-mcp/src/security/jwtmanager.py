import time
import uuid
import threading
import jwt
from jwt import PyJWKClient
from jwt.exceptions import (
    PyJWTError,
    ExpiredSignatureError,
    InvalidTokenError,
    PyJWKClientError,
)
from cachetools import TTLCache
from auth0.authentication import GetToken
import urllib.request

try:
    from auth0.exceptions import Auth0Error
except ImportError:
    try:
        from auth0.v3.exceptions import Auth0Error
    except ImportError:
        class Auth0Error(Exception):
            """Fallback exception when auth0.exceptions is unavailable."""
            def __init__(self, status_code=None, error_code=None, message=None, content=None):
                self.status_code = status_code
                self.error_code = error_code
                self.message = message or str(content or "Auth0 error")
                super().__init__(self.message)


# ---------------------------------------------------------
# CUSTOM EXCEPTION HIERARCHY
# ---------------------------------------------------------
class TokenError(Exception):
    """Base exception for all JWT and Auth0 token lifecycle operations."""

    def __init__(self, message: str, error_code: str = "token_error", original_error: Exception = None):
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.original_error = original_error

    def to_dict(self) -> dict:
        """Serializes the error into a standard API-friendly dictionary."""
        return {
            "error": self.error_code,
            "error_description": self.message,
        }


class TokenExpiredError(TokenError):
    """Raised when a token's 'exp' claim has passed."""

    def __init__(self, message: str = "Token has expired.", original_error: Exception = None):
        super().__init__(message, error_code="token_expired", original_error=original_error)


class TokenValidationError(TokenError):
    """Raised when token signature, claims, audience, issuer, or revocation check fails."""

    def __init__(self, message: str = "Token validation failed.", original_error: Exception = None):
        super().__init__(message, error_code="invalid_token", original_error=original_error)


class TokenConfigurationError(TokenError):
    """Raised when required keys, client credentials, or parameters are missing."""

    def __init__(self, message: str, original_error: Exception = None):
        super().__init__(message, error_code="configuration_error", original_error=original_error)


class TokenProviderError(TokenError):
    """Raised when an external identity provider (e.g., Auth0) or JWKS endpoint fails."""

    def __init__(self, message: str, original_error: Exception = None):
        super().__init__(message, error_code="provider_error", original_error=original_error)


# ---------------------------------------------------------
# ENTERPRISE JWT TOKEN MANAGER
# ---------------------------------------------------------
class EnterpriseJWTTokenManager:
    def __init__(
        self,
        audience: str,
        issuer: str,
        auth0_domain: str = None,
        private_key_pem: str = None,
        public_key_pem: str = None,
        client_id: str = None,
        client_secret: str = None,
        algorithm: str = "RS256",
        refresh_buffer_seconds: int = 60,
    ):
        clean_domain = (
            (auth0_domain or "")
            .replace("https://", "")
            .replace("http://", "")
            .strip("/")
        )
        # Treat empty or localhost domains as local-only mode (no Auth0 JWKS calls)
        self.auth0_domain = None if clean_domain in ("", "localhost", "127.0.0.1") else clean_domain
        self.audience = audience
        self.issuer = issuer
        self.private_key = private_key_pem
        self.public_key = public_key_pem
        self.client_id = client_id
        self.client_secret = client_secret
        self.algorithm = algorithm
        self.refresh_buffer = refresh_buffer_seconds

        # Thread lock to prevent stampedes during token refresh
        self._lock = threading.RLock()

        # In-memory cache for outbound M2M tokens (auto-evicts after 1 hour)
        self._outbound_token_cache = TTLCache(maxsize=100, ttl=3600)

        # In-memory denylist for rotated/revoked refresh token JTIs (7-day TTL)
        self._revoked_refresh_jtis = TTLCache(maxsize=10000, ttl=604800)

        # Only initialize Auth0 JWKS client if a real Auth0 domain is provided
        if self.auth0_domain:
            jwks_url = f"https://{self.auth0_domain}/.well-known/jwks.json"
            self._jwks_client = PyJWKClient(
                jwks_url,
                cache_keys=True,
                lifespan=300,
                timeout=10,
                headers={"User-Agent": "EnterpriseJWTTokenManager/1.0"},
            )
        else:
            self._jwks_client = None

    # ---------------------------------------------------------
    # 1. CREATE TOKEN & TOKEN PAIR (Local Enterprise Minting)
    # ---------------------------------------------------------
    def create_token(
        self,
        subject: str,
        custom_claims: dict = None,
        expires_in_seconds: int = 900,
        key_id: str = "v1",
    ) -> str:
        """Creates a signed JWT access token locally."""
        if not self.private_key:
            raise TokenConfigurationError("Private key is required to mint tokens locally.")

        now = int(time.time())
        payload = {
            "iss": self.issuer,
            "sub": subject,
            "aud": self.audience,
            "iat": now,
            "nbf": now,
            "exp": now + expires_in_seconds,
            "jti": str(uuid.uuid4()),
            "token_use": "access",
        }
        if custom_claims:
            payload.update(custom_claims)

        try:
            return jwt.encode(
                payload,
                self.private_key,
                algorithm=self.algorithm,
                headers={"kid": key_id},
            )
        except Exception as exc:
            raise TokenError(
                f"Failed to sign local access token: {exc}",
                error_code="token_creation_error",
                original_error=exc,
            ) from exc

    def create_token_pair(
        self,
        subject: str,
        custom_claims: dict = None,
        access_expires_in: int = 900,       # 15 minutes
        refresh_expires_in: int = 604800,   # 7 days
        key_id: str = "v1",
    ) -> dict:
        """
        Creates both an access_token and a refresh_token for a logged-in user
        (e.g., after OFBiz authentication succeeds).
        """
        if not self.private_key:
            raise TokenConfigurationError("Private key is required to mint tokens locally.")

        access_token = self.create_token(
            subject=subject,
            custom_claims=custom_claims,
            expires_in_seconds=access_expires_in,
            key_id=key_id,
        )

        now = int(time.time())
        refresh_payload = {
            "iss": self.issuer,
            "sub": subject,
            "aud": self.audience,
            "iat": now,
            "nbf": now,
            "exp": now + refresh_expires_in,
            "jti": str(uuid.uuid4()),
            "token_use": "refresh",
        }
        # Preserve minimal claims (like party_id) needed when minting the next access token
        if custom_claims:
            refresh_payload["claims"] = custom_claims

        try:
            refresh_token = jwt.encode(
                refresh_payload,
                self.private_key,
                algorithm=self.algorithm,
                headers={"kid": key_id},
            )
        except Exception as exc:
            raise TokenError(
                f"Failed to sign local refresh token: {exc}",
                error_code="token_creation_error",
                original_error=exc,
            ) from exc

        return {
            "accesstoken": access_token,
            "refreshtoken": refresh_token,
            "tokentype": "Bearer",
            "expiresin": access_expires_in,
        }

    # ---------------------------------------------------------
    # 2. REFRESH TOKEN HANDLERS (Local Rotation & Auth0 Grant)
    # ---------------------------------------------------------
    def refresh_local_token(
        self,
        refresh_token: str,
        access_expires_in: int = 900,
        refresh_expires_in: int = 604800,
        rotate_refresh_token: bool = True,
        key_id: str = "v1",
    ) -> dict:
        """
        Validates a local refresh token and issues a new access token
        (and optionally rotates the refresh token) without re-authenticating.
        """
        if not self.public_key or not self.private_key:
            raise TokenConfigurationError(
                "Both public and private keys are required to refresh local tokens."
            )

        try:
            decoded = jwt.decode(
                refresh_token,
                self.public_key,
                algorithms=[self.algorithm],
                audience=self.audience,
                issuer=self.issuer,
                options={
                    "require": ["exp", "iat", "iss", "aud", "sub", "jti", "token_use"],
                    "verify_exp": True,
                    "verify_nbf": True,
                },
            )
        except ExpiredSignatureError as exc:
            raise TokenExpiredError("Refresh token has expired.", original_error=exc) from exc
        except InvalidTokenError as exc:
            raise TokenValidationError(f"Invalid refresh token: {exc}", original_error=exc) from exc

        if decoded.get("token_use") != "refresh":
            raise TokenValidationError("Provided token is not a refresh token.")

        jti = decoded["jti"]
        with self._lock:
            if jti in self._revoked_refresh_jtis:
                raise TokenValidationError("Refresh token has already been used or revoked.")

            if rotate_refresh_token:
                # Invalidate the old refresh token so it cannot be reused
                self._revoked_refresh_jtis[jti] = True

        subject = decoded["sub"]
        custom_claims = decoded.get("claims")

        if rotate_refresh_token:
            return self.create_token_pair(
                subject=subject,
                custom_claims=custom_claims,
                access_expires_in=access_expires_in,
                refresh_expires_in=refresh_expires_in,
                key_id=key_id,
            )

        new_access_token = self.create_token(
            subject=subject,
            custom_claims=custom_claims,
            expires_in_seconds=access_expires_in,
            key_id=key_id,
        )
        return {
            "accesstoken": new_access_token,
            "refreshtoken": refresh_token,
            "tokentype": "Bearer",
            "expiresin": access_expires_in,
        }

    def refresh_auth0_token(self, refresh_token: str) -> dict:
        """
        Exchanges an Auth0 user refresh_token for a new access_token
        (and rotated refresh_token, if enabled in Auth0) via OAuth2 refresh_token grant.
        """

        if not self.auth0_domain:
            raise TokenConfigurationError("auth0_domain is not configured for Auth0 token refresh.")
        if not self.client_id:
            raise TokenConfigurationError("client_id is required to refresh Auth0 tokens.")

        try:
            get_token = GetToken(self.auth0_domain, self.client_id, client_secret=self.client_secret)
            token_response = get_token.refresh_token(refresh_token)
        except Auth0Error as exc:
            raise TokenProviderError(
                f"Auth0 refresh token exchange failed: {exc.message}",
                original_error=exc,
            ) from exc
        except Exception as exc:
            raise TokenProviderError(
                f"Unexpected error communicating with Auth0: {exc}",
                original_error=exc,
            ) from exc

        access_token = token_response.get("access_token") or token_response.get("accesstoken")
        if not access_token:
            raise TokenProviderError("Auth0 response did not contain an access token.")

        return {
            "accesstoken": access_token,
            "refreshtoken": (
                token_response.get("refresh_token")
                or token_response.get("refreshtoken")
                or refresh_token
            ),
            "id_token": token_response.get("id_token"),
            "tokentype": token_response.get("token_type") or token_response.get("tokentype", "Bearer"),
            "expiresin": token_response.get("expires_in") or token_response.get("expiresin", 3600),
        }

    # ---------------------------------------------------------
    # 3. RETAIN & PROACTIVELY REFRESH (Outbound Auth0 M2M Tokens)
    # ---------------------------------------------------------
    def get_managed_auth0_token(self, target_audience: str = None) -> str:
        """
        Retains an Auth0 M2M token in RAM and automatically refreshes it
        before expiration without touching a database.
        """
        if not self.auth0_domain:
            raise TokenConfigurationError("auth0_domain is not configured for Auth0 M2M tokens.")
        if not self.client_id or not self.client_secret:
            raise TokenConfigurationError(
                "client_id and client_secret are required for M2M client credentials flow."
            )

        aud = target_audience or self.audience
        cache_key = f"{self.client_id}:{aud}"

        with self._lock:
            cached = self._outbound_token_cache.get(cache_key)
            now = time.time()

            if cached and now < (cached["expires_at"] - self.refresh_buffer):
                return cached["accesstoken"]

            try:
                get_token = GetToken(self.auth0_domain, self.client_id, client_secret=self.client_secret)
                token_response = get_token.client_credentials(audience=aud)
            except Auth0Error as exc:
                raise TokenProviderError(
                    f"Auth0 M2M token acquisition failed: {exc.message}",
                    original_error=exc,
                ) from exc
            except Exception as exc:
                raise TokenProviderError(
                    f"Unexpected error acquiring Auth0 M2M token: {exc}",
                    original_error=exc,
                ) from exc

            access_token = token_response.get("access_token") or token_response.get("accesstoken")
            if not access_token:
                raise TokenProviderError("Auth0 M2M response did not contain an access token.")

            expires_in = token_response.get("expires_in") or token_response.get("expiresin", 3600)

            self._outbound_token_cache[cache_key] = {
                "accesstoken": access_token,
                "expires_at": now + expires_in,
            }
            return access_token

    # ---------------------------------------------------------
    # 4. VALIDATE TOKEN (Auth0 JWKS or Local Public Key)
    # ---------------------------------------------------------
    def validate_token(self, token: str, use_auth0_jwks: bool = None) -> dict:
        """
        Validates signature, expiration, issuer, and audience.
        Defaults to local public_key validation when auth0_domain is not configured.
        """
        if not token:
            raise TokenValidationError("No token provided for validation.")

        # Default to Auth0 JWKS only if auth0_domain is configured; otherwise use local public key
        if use_auth0_jwks is None:
            use_auth0_jwks = bool(self._jwks_client)

        if use_auth0_jwks:
            if not self._jwks_client:
                raise TokenConfigurationError(
                    "Auth0 JWKS validation requested, but auth0_domain is not configured."
                )
            try:
                signing_key = self._jwks_client.get_signing_key_from_jwt(token).key
            except PyJWKClientError as exc:
                raise TokenProviderError(
                    f"Failed to retrieve signing key from Auth0 JWKS ({self.auth0_domain}): {exc}",
                    original_error=exc,
                ) from exc
            except PyJWTError as exc:
                raise TokenValidationError(
                    f"Malformed JWT header or unable to match JWKS key: {exc}",
                    original_error=exc,
                ) from exc
        else:
            if not self.public_key:
                raise TokenConfigurationError("Public key is required for local token validation.")
            signing_key = self.public_key

        try:
            decoded = jwt.decode(
                token,
                signing_key,
                algorithms=[self.algorithm],
                audience=self.audience,
                issuer=self.issuer,
                options={
                    "require": ["exp", "iat", "iss", "aud", "sub"],
                    "verify_exp": True,
                    "verify_nbf": True,
                },
            )
        except ExpiredSignatureError as exc:
            raise TokenExpiredError("Access token has expired.", original_error=exc) from exc
        except InvalidTokenError as exc:
            raise TokenValidationError(f"Token validation failed: {exc}", original_error=exc) from exc

        if decoded.get("token_use") == "refresh":
            raise TokenValidationError("Refresh tokens cannot be used as access tokens.")

        return decoded