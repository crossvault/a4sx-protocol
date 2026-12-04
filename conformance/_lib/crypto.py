# SPDX-License-Identifier: Apache-2.0
"""Client-side crypto a mesh conformance run needs: instance keys and their certificates (§2.5), the mesh aid
(§2.5), request proof of possession (§4.3), and compact JWS parsing with an independent RS256 check (§4.6, §4.8).

Only the Python standard library and pyca `cryptography` are used. RS256 is verified with `pow` (RSA PKCS#1 v1.5),
exactly as §4.8 says a verifier needs, so a token check here does not depend on the implementation under test.
"""
from __future__ import annotations

import base64
import datetime as dt
import hashlib
import json
import os
import secrets
import time
from typing import Any

from cryptography import x509
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.x509.oid import NameOID


def b64u(b: bytes) -> str:
    """base64url without padding (RFC 4648 §5)."""
    return base64.urlsafe_b64encode(b).decode().rstrip("=")


def unb64u(s: str) -> bytes:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def spki_s256(der: bytes) -> str:
    """§2.5 `pop_spki_s256`: base64url SHA-256 of the DER SPKI (also `cnf.spki_s256`, §4.4)."""
    return b64u(hashlib.sha256(der).digest())


def mesh_aid(raw_pub: bytes) -> str:
    """§2.5: `I` + base64url(SHA-256(canonical inception)), the instance key as the only `k`."""
    inception = {"b": [], "bt": 0, "k": [f"ed25519:{b64u(raw_pub)}"], "nt": [], "v": "a4sx-icp-0"}
    canon = json.dumps(inception, sort_keys=True, separators=(",", ":")).encode()
    return "I" + b64u(hashlib.sha256(canon).digest())


def pop_message(method: str, path_and_query: str, ts: int, nonce: str, body: bytes) -> bytes:
    """§4.3: the exact bytes the instance key signs."""
    return ("a4sx-mesh-pop/1\n" + method.upper() + "\n" + path_and_query + "\n" + str(ts) + "\n" + nonce + "\n"
            + hashlib.sha256(body).hexdigest()).encode("utf-8")


def registration_body_bytes(body: dict[str, Any]) -> bytes:
    """The body the registration `proof` signs (§5.6): canonical JSON of the request body WITHOUT `proof` (sorted
    keys, no spaces, ASCII escapes), since a body can't hash itself."""
    rest = {k: v for k, v in body.items() if k != "proof"}
    return json.dumps(rest, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("ascii")


def make_cert(sk: Ed25519PrivateKey) -> bytes:
    """§2.5 `pop_cert`: self-signed by the instance key, `CN=a4sx-mesh` subject and issuer, random 128-bit serial,
    20 years, only basicConstraints CA:FALSE and keyUsage digitalSignature."""
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "a4sx-mesh")])
    nb = dt.datetime.now(dt.timezone.utc) - dt.timedelta(minutes=1)
    b = (x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(sk.public_key())
         .serial_number(secrets.randbits(128) | (1 << 127))
         .not_valid_before(nb).not_valid_after(nb + dt.timedelta(days=7305))
         .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
         .add_extension(x509.KeyUsage(digital_signature=True, content_commitment=False, key_encipherment=False,
                                      data_encipherment=False, key_agreement=False, key_cert_sign=False,
                                      crl_sign=False, encipher_only=False, decipher_only=False), critical=True))
    return b.sign(sk, None).public_bytes(serialization.Encoding.DER)


class InstanceKey:
    """One proxy instance key (Ed25519) with everything registration needs."""

    def __init__(self) -> None:
        self.sk = Ed25519PrivateKey.generate()
        pub = self.sk.public_key()
        self.der = pub.public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
        self.raw = pub.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
        self.spki = b64u(self.der)
        self.cert = b64u(make_cert(self.sk))
        self.aid = mesh_aid(self.raw)
        self.s256 = spki_s256(self.der)

    def pop(self, method: str, path_and_query: str, body: bytes, *, iid: str, ts: int | None = None,
            nonce: str | None = None) -> str:
        """An `A4sx-Mesh-PoP` header value (§4.3)."""
        ts = int(time.time()) if ts is None else ts
        nonce = nonce or b64u(os.urandom(16))
        sig = self.sk.sign(pop_message(method, path_and_query, ts, nonce, body))
        return f"v1.{iid}.{ts}.{nonce}.{b64u(sig)}"

    def registration_body(self, path: str, *, name: str, isolation: str = "sandbox", **over: Any) -> dict[str, Any]:
        body = {"aid": self.aid, "name": name, "key_alg": "ed25519", "pop_spki": self.spki, "pop_cert": self.cert,
                "isolation": isolation, **over}
        body["proof"] = self.pop("POST", path, registration_body_bytes(body), iid="new")
        return body


# --- compact JWS ----------------------------------------------------------------------------------------------------
def jws_parts(tok: str) -> tuple[dict[str, Any], dict[str, Any], bytes]:
    hb, pb, sb = tok.split(".")
    return json.loads(unb64u(hb)), json.loads(unb64u(pb)), unb64u(sb)


_SHA256_PREFIX = bytes.fromhex("3031300d060960864801650304020105000420")


def rs256_verify(tok: str, jwks: dict[str, Any]) -> bool:
    """§4.6 / §4.8 step 3: RS256 only (any other `alg`, `none` and `HS*` included, is refused), `kid` in the JWKS,
    RSA PKCS#1 v1.5 over SHA-256, checked with `pow`."""
    try:
        hb, pb, sb = tok.split(".")
        header = json.loads(unb64u(hb))
    except ValueError:
        return False
    if header.get("alg") != "RS256":
        return False
    k = next((k for k in jwks.get("keys", []) if k.get("kid") == header.get("kid")), None)
    if k is None or k.get("kty") != "RSA":
        return False
    n, e = int.from_bytes(unb64u(k["n"]), "big"), int.from_bytes(unb64u(k["e"]), "big")
    size = (n.bit_length() + 7) // 8
    sig = int.from_bytes(unb64u(sb), "big")
    if sig >= n:
        return False
    em = pow(sig, e, n).to_bytes(size, "big")
    digest = hashlib.sha256(f"{hb}.{pb}".encode()).digest()
    want = b"\x00\x01" + b"\xff" * (size - 3 - len(_SHA256_PREFIX) - 32) + b"\x00" + _SHA256_PREFIX + digest
    return secrets.compare_digest(em, want)


def rsa_bits(jwk: dict[str, Any]) -> int:
    return int.from_bytes(unb64u(jwk["n"]), "big").bit_length()


def tamper_signature(tok: str) -> str:
    """The same token with one bit of its signature flipped."""
    hb, pb, sb = tok.split(".")
    s = bytearray(unb64u(sb))
    s[-1] ^= 1
    return f"{hb}.{pb}.{b64u(bytes(s))}"
