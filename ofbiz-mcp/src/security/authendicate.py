import base64
import hashlib
import hmac
import os
import re


class Authendicate:
    @staticmethod
    def _map_java_digest(java_algo: str) -> str:
        """Maps Java MessageDigest names to Python hashlib names."""
        mapping = {
            "SHA": "sha1",
            "SHA-1": "sha1",
            "SHA-256": "sha256",
            "SHA-384": "sha384",
            "SHA-512": "sha512",
            "MD5": "md5",
        }
        return mapping.get(java_algo.upper(), java_algo.lower().replace("-", ""))

    @staticmethod
    def hash_ofbiz_password(plain_password: str, hash_type: str = "SHA") -> str:
        """
        Generates a modern OFBiz salted password hash: $SHA$<salt>$<urlsafe_b64_hash>
        Replicates org.apache.ofbiz.base.crypto.HashCrypt.cryptUTF8
        """
        # Generate a random 16-character alphanumeric salt (standard in OFBiz)
        salt = base64.urlsafe_b64encode(os.urandom(12)).decode("utf-8").rstrip("=")
        algo = authendicate._map_java_digest(hash_type)

        h = hashlib.new(algo)
        h.update(salt.encode("utf-8"))
        h.update(plain_password.encode("utf-8"))

        computed = (
            base64.urlsafe_b64encode(h.digest())
            .decode("utf-8")
            .rstrip("=")
            .replace("+", ".")
        )
        return f"${hash_type}${salt}${computed}"

    @staticmethod
    def verify_ofbiz_password(
        stored_hash: str, plain_password: str, default_crypt: str = "SHA"
    ) -> bool:
        """
        Replicates org.apache.ofbiz.base.crypto.HashCrypt.comparePassword
        """
        if not stored_hash or plain_password is None:
            return False

        # 1. PBKDF2 Format: {PBKDF2-SHA256}10000$<base64_salt>$<base64_hash>
        if stored_hash.startswith("{PBKDF2"):
            match = re.match(
                r"^\{(PBKDF2-[A-Z0-9]+)\}(\d+)\$([^$]+)\$(.+)$", stored_hash
            )
            if not match:
                return False

            algo_label, iterations_str, b64_salt, b64_hash = match.groups()
            iterations = int(iterations_str)

            digest_map = {
                "PBKDF2-SHA1": "sha1",
                "PBKDF2-SHA256": "sha256",
                "PBKDF2-SHA384": "sha384",
                "PBKDF2-SHA512": "sha512",
            }
            hash_name = digest_map.get(algo_label, "sha1")

            salt = base64.b64decode(b64_salt)
            expected_hash = base64.b64decode(b64_hash)

            derived_key = hashlib.pbkdf2_hmac(
                hash_name,
                plain_password.encode("utf-8"),
                salt,
                iterations,
                dklen=len(expected_hash),
            )
            return hmac.compare_digest(derived_key, expected_hash)

        # 2. Modern Salted POSIX Format (Default in modern OFBiz): $SHA$<salt>$<urlsafe_b64_hash>
        elif stored_hash.startswith("$"):
            parts = stored_hash.split("$")
            if len(parts) != 4:
                return False

            _, hash_type, salt, expected_hash = parts
            algo = Authendicate._map_java_digest(hash_type)

            h = hashlib.new(algo)
            h.update(salt.encode("utf-8"))
            h.update(plain_password.encode("utf-8"))

            # OFBiz uses Base64 URL-safe without padding, replacing '+' with '.'
            computed = (
                base64.urlsafe_b64encode(h.digest())
                .decode("utf-8")
                .rstrip("=")
                .replace("+", ".")
            )
            return hmac.compare_digest(computed, expected_hash)

        # 3. Legacy Prefixed Format: {SHA}<hex_or_base64_hash>
        elif stored_hash.startswith("{"):
            end_idx = stored_hash.find("}")
            if end_idx == -1:
                return False

            hash_type = stored_hash[1:end_idx]
            expected_hash = stored_hash[end_idx + 1 :]
            algo = Authendicate._map_java_digest(hash_type)

            h = hashlib.new(algo)
            h.update(plain_password.encode("utf-8"))

            # Check Hex format first, then Base64 format (used in older OFBiz versions)
            computed_hex = h.hexdigest()
            computed_b64 = base64.b64encode(h.digest()).decode("utf-8")

            return hmac.compare_digest(
                computed_hex.lower(), expected_hash.lower()
            ) or hmac.compare_digest(computed_b64, expected_hash)

        # 4. Plaintext fallback (if password.encrypt=false in security.properties)
        return hmac.compare_digest(stored_hash, plain_password)

    @staticmethod
    async def authendicate_ofbiz_user(
        db_cursor, user_login_id: str, password: str
    ) -> dict:
        """
        Authendicates a user against the OFBiz USER_LOGIN table using asyncpg.
        """
        query = """
            SELECT USER_LOGIN_ID, CURRENT_PASSWORD, ENABLED, PARTY_ID
            FROM USER_LOGIN
            WHERE USER_LOGIN_ID = $1
        """
        row = await db_cursor.fetchrow(query, user_login_id)

        if not row:
            return {"authendicated": False, "reason": "User not found"}

        # asyncpg Record supports both index unpacking and column name access
        db_user_id = row["user_login_id"]
        stored_password = row["current_password"]
        enabled = row["enabled"]
        party_id = row["party_id"]

        # Check if account is disabled (OFBiz stores boolean flags as 'Y' or 'N')
        if enabled == "N":
            return {"authendicated": False, "reason": "Account is disabled"}

        if Authendicate.verify_ofbiz_password(stored_password, password):
            return {
                "authendicated": True,
                "user_login_id": db_user_id,
                "party_id": party_id,
            }

        return {"authenticated": False, "reason": "Invalid credentials"}
