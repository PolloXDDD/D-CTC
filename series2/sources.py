"""Verify separate drand and NIST v2 pulses before the P22 intervention."""

import json
from datetime import UTC, datetime, timedelta
from hashlib import sha256, sha512
from pathlib import Path

import requests
from cryptography import x509
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from py_ecc.bls import G2Basic

from dctc.beacon import CHAIN, GENESIS, PUBLIC_KEY, release, require

HERE = Path(__file__).resolve().parent / "data"
NIST = json.loads((HERE / "nist-signature.json").read_text())
NIST_ROOT = "https://beacon.nist.gov/beacon/2.0/"
NIST_ID = NIST["source"].rsplit("/", 1)[1]
PULSES = 8
N = PULSES * 256


def check_certificate():
    """An HTTPS copy is compared with the pinned public verification parameters."""
    r = requests.get(NIST["source"], timeout=45)
    r.raise_for_status()
    cert = x509.load_pem_x509_certificate(r.content)
    pub = cert.public_key().public_numbers()
    require(
        cert.fingerprint(hashes.SHA512()).hex() == NIST_ID
        and format(pub.n, "x") == NIST["public_modulus_hex"]
        and pub.e == NIST["public_exponent"]
        and cert.not_valid_before_utc.isoformat() == NIST["valid_from"]
        and cert.not_valid_after_utc.isoformat() == NIST["valid_until"],
        "NIST verification certificate changed",
    )


def clock(push):
    """First minute at least 180 seconds after public server acknowledgement."""
    stamp = datetime.fromisoformat(push["timestamp"])
    first = stamp.replace(second=0, microsecond=0) + timedelta(minutes=3)
    if first - stamp < timedelta(seconds=180):
        first += timedelta(minutes=1)
    rd = 1 + (int(first.timestamp()) - GENESIS) // 30
    require(
        release(rd) == first and first.utcoffset() == timedelta(0),
        "unmatched release clocks",
    )
    return first, rd


def number(x, size=4):
    return x.to_bytes(size, "big")


def field(x):
    return number(len(x)) + x


def digest_field(s):
    x = bytes.fromhex(s)
    require(len(x) == 64, "NIST digest size")
    return field(x)


def nist_payload(p):
    """NIST operational version 2.0 cipherSuite 0. Lengths are big-endian uint32."""
    prev = p["listValues"]
    require(
        [v["type"] for v in prev] == ["previous", "hour", "day", "month", "year"],
        "bad link order",
    )
    ext = p["external"]
    return b"".join(
        [
            field(p["uri"].encode()),
            field(p["version"].encode()),
            number(p["cipherSuite"]),
            number(p["period"]),
            digest_field(p["certificateId"]),
            number(p["chainIndex"], 8),
            number(p["pulseIndex"], 8),
            field(p["timeStamp"].encode()),
            digest_field(p["localRandomValue"]),
            digest_field(ext["sourceId"]),
            number(ext["statusCode"]),
            digest_field(ext["value"]),
            *(digest_field(item["value"]) for item in prev),
            digest_field(p["precommitmentValue"]),
            number(p["statusCode"]),
        ]
    )


def verify_nist(p, stamp):
    require(
        datetime.fromisoformat(NIST["valid_from"])
        <= stamp
        <= datetime.fromisoformat(NIST["valid_until"]),
        "certificate time",
    )
    require(
        p["certificateId"] == NIST_ID
        and p["statusCode"] == 0
        and p["chainIndex"] == 2
        and p["version"] == "2.0"
        and p["cipherSuite"] == 0
        and p["period"] == 60000
        and p["uri"] == NIST_ROOT + "chain/2/pulse/" + str(p["pulseIndex"])
        and datetime.fromisoformat(p["timeStamp"]) == stamp,
        "NIST source, clock or status",
    )
    msg = nist_payload(p)
    sig = bytes.fromhex(p["signatureValue"])
    pub = rsa.RSAPublicNumbers(
        NIST["public_exponent"], int(NIST["public_modulus_hex"], 16)
    ).public_key()
    pub.verify(sig, msg, padding.PKCS1v15(), hashes.SHA512())
    require(
        sha512(msg + sig).digest() == bytes.fromhex(p["outputValue"]), "NIST digest"
    )
    return bytes.fromhex(p["outputValue"])


def download(push):
    start, rd = clock(push)
    require(
        datetime.now(UTC) >= release(rd + 2 * PULSES - 1),
        "designated choices not yet due",
    )
    data = {"nist": [], "drand": []}
    with requests.Session() as http:
        for i in range(PULSES):
            stamp = start + timedelta(minutes=i)
            url = NIST_ROOT + "pulse/time/" + str(1000 * int(stamp.timestamp()))
            resp = http.get(url, timeout=45)
            resp.raise_for_status()
            data["nist"].append(resp.json()["pulse"])
        for i in range(2 * PULSES):
            resp = http.get(f"https://api.drand.sh/{CHAIN}/public/{rd + i}", timeout=20)
            resp.raise_for_status()
            packet = resp.json()
            data["drand"].append(
                {
                    k: packet[k]
                    for k in ("round", "randomness", "signature", "previous_signature")
                }
            )
    return data


def verify_sources(push, data):
    start, rd = clock(push)
    require(
        len(data["nist"]) == PULSES and len(data["drand"]) == 2 * PULSES,
        "challenge length",
    )
    last = None
    route = ""
    for i, p in enumerate(data["nist"]):
        output = verify_nist(p, start + timedelta(minutes=i))
        if last:
            require(
                p["pulseIndex"] == last["pulseIndex"] + 1
                and p["listValues"][0]["value"] == last["outputValue"],
                "NIST chain mismatch",
            )
        route += format(int.from_bytes(output[:32], "big"), "0256b")
        last = p
    payload = ""
    sig = None
    for i, p in enumerate(data["drand"]):
        prev = bytes.fromhex(p["previous_signature"])
        require(
            p["round"] == rd + i and len(prev) == 96 and (sig is None or sig == prev),
            "drand chain",
        )
        sig = bytes.fromhex(p["signature"])
        msg = sha256(prev + number(rd + i, 8)).digest()
        require(
            G2Basic.Verify(PUBLIC_KEY, msg, sig)
            and sha256(sig).hexdigest() == p["randomness"],
            "drand signature or digest",
        )
        payload += format(int(p["randomness"], 16), "0256b")
    require(len(route) == N and len(payload) == 2 * N, "choice length")
    return [(int(route[i]), int(payload[2 * i : 2 * i + 2], 2)) for i in range(N)]


if __name__ == "__main__":
    check_certificate()
    print("Verified NIST public parameters against certificate")
