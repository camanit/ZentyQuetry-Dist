#!/usr/bin/env python3
"""
ZentyQuetry Phase 8.6 Hardening Engine
======================================
Provides deterministic security & governance hardening utilities:
1. Algorithmic Monoculture Detection (Lattice vs Hash-Based SLH-DSA vs Hybrid)
2. Cross-Family MTU & Handshake Overhead Simulation
3. Threat Feed & Re-Evaluation Hook
4. Vendor & Supply-Chain Cryptographic Dependency Inference
5. Telemetry Secret Scrubbing & Anonymization (Zero Credential Leakage)
6. Compliance Terminology Guardrails
"""

import hashlib
import math
import re
from copy import deepcopy
from datetime import datetime, timezone

ACTIVE_THREAT_FEED_VERSION = "NIST-PQC-FEED-2026.1"

COMPLIANCE_GUARDRAILS = {
    "classification": "INTERNAL_POSTURE_BENCHMARK",
    "certified_by_third_party": False,
    "terminology": {
        "fips_140_3": "Hybrid-Ready Architectural Alignment (Not Third-Party CMVP Certification)",
        "nist_pqc": "Aligned with NIST FIPS 203 (ML-KEM), FIPS 204 (ML-DSA), and FIPS 205 (SLH-DSA)",
        "iso_iec": "Aligned with ISO/IEC 18033-2 & Validated via Internal Test Suite",
        "regional": "Aligned with ETSI TS 103 744, BSI TR-02102-1, UU PDP No. 27/2022 & BSSN Guidance"
    }
}

# Representative cryptographic wire sizes (Public Key + Ciphertext/Signature overhead in bytes)
CROSS_FAMILY_PROFILES = [
    {
        "scheme": "RSA-2048 (Classical Legacy)",
        "family": "CLASSICAL_FACTORING",
        "standard": "PKCS#1 / X.509",
        "key_or_ct_bytes": 256,
        "sig_bytes": 256,
        "tls_handshake_bytes": 1450,
        "base_cpu_ms": 1.1,
        "quantum_safe": False,
    },
    {
        "scheme": "ML-KEM-768 (NIST FIPS 203)",
        "family": "LATTICE",
        "standard": "FIPS 203",
        "key_or_ct_bytes": 1088,
        "sig_bytes": 0,
        "tls_handshake_bytes": 2480,
        "base_cpu_ms": 0.42,
        "quantum_safe": True,
    },
    {
        "scheme": "Hybrid X25519 + ML-KEM-768",
        "family": "HYBRID_LATTICE_CLASSICAL",
        "standard": "FIPS 203 + RFC 7748 Hybrid",
        "key_or_ct_bytes": 1120,
        "sig_bytes": 0,
        "tls_handshake_bytes": 2620,
        "base_cpu_ms": 0.58,
        "quantum_safe": True,
    },
    {
        "scheme": "ML-DSA-65 (NIST FIPS 204)",
        "family": "LATTICE",
        "standard": "FIPS 204",
        "key_or_ct_bytes": 1952,
        "sig_bytes": 3309,
        "tls_handshake_bytes": 5480,
        "base_cpu_ms": 0.85,
        "quantum_safe": True,
    },
    {
        "scheme": "SLH-DSA-SHA2-128s (Hash-Based)",
        "family": "HASH_BASED",
        "standard": "FIPS 205",
        "key_or_ct_bytes": 32,
        "sig_bytes": 7856,
        "tls_handshake_bytes": 8240,
        "base_cpu_ms": 14.5,
        "quantum_safe": True,
    },
    {
        "scheme": "SLH-DSA-SHA2-256f (Fast Hash-Based)",
        "family": "HASH_BASED",
        "standard": "FIPS 205",
        "key_or_ct_bytes": 64,
        "sig_bytes": 49856,
        "tls_handshake_bytes": 50320,
        "base_cpu_ms": 6.2,
        "quantum_safe": True,
    },
]

SECRET_PATTERNS = [
    (re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z0-9 ]*PRIVATE KEY-----", re.IGNORECASE), "[REDACTED_PRIVATE_KEY]"),
    (re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\b"), "[REDACTED_JWT]"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "[REDACTED_AWS_KEY]"),
    (re.compile(r"(?i)(bearer\s+)[A-Za-z0-9\-._~+/]+=*"), r"\1[REDACTED_TOKEN]"),
    (re.compile(r"(?i)(password|passwd|secret|api_key|apikey|token)\s*[:=]\s*[^\s,;\"']+"), r"\1=[REDACTED]"),
    (re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"), "[REDACTED_EMAIL]"),
]


def classify_algorithm_family(algo_name: str) -> str:
    """Classify an algorithm string into its mathematical cryptography family."""
    algo = (algo_name or "").upper()
    if not algo:
        return "UNKNOWN"
    if any(k in algo for k in ("SLH-DSA", "SPHINCS", "XMSS", "LMS")):
        return "HASH_BASED"
    if "HYBRID" in algo or ("+" in algo and any(k in algo for k in ("ML-KEM", "KYBER", "ML-DSA", "DILITHIUM"))):
        return "HYBRID_LATTICE_CLASSICAL"
    if any(k in algo for k in ("ML-KEM", "KYBER", "ML-DSA", "DILITHIUM", "FALCON")):
        return "LATTICE"
    if any(k in algo for k in ("RSA", "DSA")):
        return "CLASSICAL_FACTORING"
    if any(k in algo for k in ("EC", "ECDSA", "ED25519", "ED448", "X25519", "SECP")):
        return "CLASSICAL_ECDLP"
    return "UNKNOWN"


def detect_algorithmic_monoculture(assets: list) -> dict:
    """
    Detect cryptographic monoculture risk across CBOM inventory.
    Flags when PQC assets depend solely on structured lattices (ML-KEM/ML-DSA)
    without hash-based (FIPS 205 SLH-DSA) diversification, or when 100% of assets
    rely on a single classical family.
    """
    if not assets:
        return {
            "status": "NO_ASSETS",
            "total_assets": 0,
            "monoculture_risk": False,
            "dominant_family": None,
            "dominant_ratio": 0.0,
            "has_hash_based_backup": False,
            "family_counts": {},
            "recommendation": "No assets scanned yet. Run CBOM Discovery before assessing algorithmic diversity.",
            "recommendation_id": "Belum ada aset dipindai. Jalankan CBOM Discovery sebelum menilai diversitas algoritma."
        }

    family_counts = {}
    pqc_count = 0
    lattice_only_count = 0
    has_hash_based = False

    for a in assets:
        algo = a.get("algorithm") or a.get("algo") or ""
        fam = classify_algorithm_family(algo)
        family_counts[fam] = family_counts.get(fam, 0) + 1
        if fam == "HASH_BASED":
            has_hash_based = True
            pqc_count += 1
        elif fam in ("LATTICE", "HYBRID_LATTICE_CLASSICAL"):
            pqc_count += 1
            lattice_only_count += 1

    total = len(assets)
    dominant_family, dominant_count = max(family_counts.items(), key=lambda kv: kv[1])
    dominant_ratio = round(dominant_count / total, 4)

    # Monoculture conditions:
    # 1) >= 2 PQC/hybrid assets all on lattices with zero FIPS 205 hash-based backup
    # 2) >= 2 total assets with >= 85% concentrated in a single family
    monoculture = False
    status = "HEALTHY_DIVERSIFIED"
    rec_en = "Algorithmic diversity healthy: multiple mathematical families / fallback safeguards detected."
    rec_id = "Diversitas algoritma sehat: beberapa keluarga matematika / cadangan telah terdeteksi."

    if pqc_count >= 2 and lattice_only_count == pqc_count and not has_hash_based:
        monoculture = True
        status = "MONOCULTURE_WARNING"
        rec_en = (
            f"100% of PQC assets ({pqc_count}/{pqc_count}) rely exclusively on structured lattices (ML-KEM/ML-DSA). "
            "Diversify critical Root CA / code-signing workflows with FIPS 205 SLH-DSA (hash-based) as a mathematical hedge."
        )
        rec_id = (
            f"100% aset PQC ({pqc_count}/{pqc_count}) bergantung tunggal pada keluarga lattice (ML-KEM/ML-DSA). "
            "Diversifikasikan Root CA / code-signing kritis ke FIPS 205 SLH-DSA (berbasis hash) sebagai lindung nilai."
        )
    elif total >= 2 and dominant_ratio >= 0.85:
        monoculture = True
        status = "MONOCULTURE_WARNING"
        rec_en = (
            f"High algorithmic concentration ({round(dominant_ratio * 100)}% in {dominant_family}). "
            "Introduce hybrid or hash-based (FIPS 205 SLH-DSA) diversity to mitigate single-family breaks."
        )
        rec_id = (
            f"Konsentrasi algoritma tinggi ({round(dominant_ratio * 100)}% pada {dominant_family}). "
            "Tambahkan diversitas hibrida atau berbasis hash (FIPS 205 SLH-DSA) untuk mengurangi risiko kegagalan tunggal."
        )

    return {
        "status": status,
        "total_assets": total,
        "monoculture_risk": monoculture,
        "dominant_family": dominant_family,
        "dominant_ratio": dominant_ratio,
        "has_hash_based_backup": has_hash_based,
        "family_counts": family_counts,
        "recommendation": rec_en,
        "recommendation_id": rec_id,
    }


def simulate_cross_family_mtu(mtu: int = 1500, base_rtt_ms: float = 12.0) -> list:
    """
    Simulate TLS handshake size, TCP packet segmentation, fragmentation risk,
    and latency overhead across cryptographic families for a given network MTU.
    """
    mss = max(256, int(mtu) - 40)  # Subtract standard IPv4/TCP 40-byte header
    results = []
    for prof in CROSS_FAMILY_PROFILES:
        wire_bytes = prof["tls_handshake_bytes"]
        segments = math.ceil(wire_bytes / mss)
        if segments <= 2:
            frag_risk = "LOW"
        elif segments <= 5:
            frag_risk = "MODERATE"
        else:
            frag_risk = "HIGH"

        # Additional round-trip inflation if initial congestion window / multi-segment stall occurs
        extra_rtts = max(0, math.ceil(segments / 10) - 1)
        est_handshake_ms = round(base_rtt_ms * (1 + extra_rtts) + prof["base_cpu_ms"], 2)

        results.append({
            "scheme": prof["scheme"],
            "family": prof["family"],
            "standard": prof["standard"],
            "tls_handshake_bytes": wire_bytes,
            "mtu": int(mtu),
            "mss_effective": mss,
            "tcp_segments": segments,
            "fragmentation_risk": frag_risk,
            "estimated_handshake_ms": est_handshake_ms,
            "quantum_safe": prof["quantum_safe"],
        })
    return results


def infer_vendor_dependency(asset: dict) -> dict:
    """
    Infer external Cloud / PKI / KMS / Appliance vendor dependency from asset fields
    to assist procurement and contract-renewal risk evaluation.
    """
    explicit = (asset.get("vendor_tag") or "").strip()
    if explicit:
        return {
            "vendor_name": explicit,
            "dependency_type": "EXPLICIT_TAG",
            "lock_in_risk": "REVIEW_CONTRACT"
        }

    haystack = " ".join([
        str(asset.get("issuer") or ""),
        str(asset.get("target") or asset.get("target_identifier") or ""),
        str(asset.get("agent_hostname") or ""),
    ]).lower()

    rules = [
        ("cloudflare", "Cloudflare Edge / SSL", "CDN_PROXY_PROVIDER", "LOW"),
        ("amazon", "AWS Certificate Manager / KMS", "CLOUD_KMS_CA", "MODERATE"),
        ("aws", "AWS Certificate Manager / KMS", "CLOUD_KMS_CA", "MODERATE"),
        ("google", "Google Trust Services / Cloud KMS", "CLOUD_KMS_CA", "LOW"),
        ("let's encrypt", "Let's Encrypt (ISRG ACME)", "PUBLIC_ACME_CA", "LOW"),
        ("letsencrypt", "Let's Encrypt (ISRG ACME)", "PUBLIC_ACME_CA", "LOW"),
        ("digicert", "DigiCert Enterprise PKI", "COMMERCIAL_CA", "MODERATE"),
        ("sectigo", "Sectigo PKI", "COMMERCIAL_CA", "MODERATE"),
        ("globalsign", "GlobalSign PKI", "COMMERCIAL_CA", "MODERATE"),
        ("vault", "HashiCorp Vault PKI", "INTERNAL_KMS", "LOW"),
        ("azure", "Microsoft Azure Key Vault", "CLOUD_KMS_CA", "MODERATE"),
        ("zenty", "ZentyQuetry Sovereign Root CA", "SOVEREIGN_PKI", "NONE"),
    ]
    for pattern, vendor, dep_type, risk in rules:
        if pattern in haystack:
            return {"vendor_name": vendor, "dependency_type": dep_type, "lock_in_risk": risk}

    return {
        "vendor_name": "Self-Managed / Internal Infrastructure",
        "dependency_type": "INTERNAL_INFRA",
        "lock_in_risk": "LOW"
    }


def _scrub_string(value: str) -> str:
    text = str(value)
    for pattern, replacement in SECRET_PATTERNS:
        text = pattern.sub(replacement, text)
    return text


def sanitize_telemetry_payload(payload: dict, strip_tenant: bool = True) -> dict:
    """
    Deep-sanitize telemetry / CBOM event payloads before outbound transmission to
    GPlay AI DataBank or external SIEM endpoints. Strips secrets, PII, emails,
    PEM keys, JWTs, and hashes target identifiers.
    """
    cleaned = deepcopy(payload) if isinstance(payload, dict) else {}
    sensitive_keys = {
        "password", "passwd", "secret", "api_key", "apikey", "private_key",
        "token", "jwt", "authorization", "cookie", "raw_pem", "ssh_private_key"
    }
    if strip_tenant:
        sensitive_keys.update({"tenant_id", "user_id", "email", "user_email", "discovered_by"})

    def _walk(node):
        if isinstance(node, dict):
            out = {}
            for k, v in node.items():
                k_low = str(k).lower()
                if k_low in sensitive_keys:
                    continue
                if k_low in ("target_identifier", "target", "hostname", "ip_address"):
                    raw_val = str(v or "")
                    if raw_val:
                        out["target_hash"] = hashlib.sha256(raw_val.encode("utf-8")).hexdigest()[:16]
                    continue
                out[k] = _walk(v)
            return out
        elif isinstance(node, list):
            return [_walk(item) for item in node]
        elif isinstance(node, str):
            return _scrub_string(node)
        return node

    sanitized = _walk(cleaned)
    sanitized["sanitized_at"] = datetime.now(timezone.utc).isoformat()
    sanitized["sanitization_policy"] = "ZERO_CREDENTIAL_LEAK_V1"
    return sanitized


def reevaluate_cbom_against_feed(assets: list, feed_version: str = ACTIVE_THREAT_FEED_VERSION) -> dict:
    """
    Threat Feed & Re-Evaluation Hook:
    Re-evaluates existing CBOM records against latest NIST/ETSI/BSSN threat baseline,
    annotates algorithm family, vendor dependency, shadow crypto, and returns updated summary.
    """
    now = datetime.now(timezone.utc)
    updated_assets = []
    reclassified = 0

    for item in assets:
        rec = deepcopy(item)
        algo = str(rec.get("algorithm") or rec.get("algo") or "")
        algo_up = algo.upper()
        old_status = (rec.get("quantum_status") or rec.get("status") or "").lower()

        fam = classify_algorithm_family(algo)
        rec["algo_family"] = fam

        vendor_info = infer_vendor_dependency(rec)
        if not rec.get("vendor_tag"):
            rec["vendor_tag"] = vendor_info["vendor_name"]
        rec["vendor_dependency_type"] = vendor_info["dependency_type"]

        # Re-evaluate quantum vulnerability state
        if fam in ("HASH_BASED",):
            new_status = "ready"
            new_score = "6.5"
        elif fam == "HYBRID_LATTICE_CLASSICAL":
            new_status = "hybrid"
            new_score = "24.0"
        elif fam == "LATTICE":
            new_status = "ready"
            new_score = "8.5"
        else:
            new_status = "vulnerable"
            new_score = "96.5" if ("1024" in algo_up or "RSA-2048" in algo_up or "DES" in algo_up or "RC4" in algo_up) else "91.0"

        # Flag shadow crypto if insecure legacy markers appear
        is_shadow = bool(rec.get("is_shadow_crypto")) or any(
            bad in algo_up for bad in ("RC4", "3DES", "DES", "MD5", "SHA1", "RSA-1024", "SSL", "TLS 1.0", "TLS 1.1")
        )
        rec["is_shadow_crypto"] = is_shadow

        if old_status and old_status != new_status:
            reclassified += 1
            rec["diff_status"] = "UPDATED"

        # Check cert expiration (takes precedence over UPDATED if expired)
        expiry_raw = rec.get("certificate_expiry") or rec.get("valid_to")
        if expiry_raw:
            try:
                exp_dt = datetime.fromisoformat(str(expiry_raw).replace("Z", "+00:00"))
                if exp_dt.tzinfo is None:
                    exp_dt = exp_dt.replace(tzinfo=timezone.utc)
                if exp_dt < now:
                    rec["diff_status"] = "EXPIRED"
            except Exception:
                pass

        if "status" in rec:
            rec["status"] = new_status
        if "quantum_status" in rec:
            rec["quantum_status"] = new_status.upper()
        if "score" in rec:
            rec["score"] = new_score
        if "sndl_risk_score" in rec:
            rec["sndl_risk_score"] = float(new_score)

        rec["threat_feed_version"] = feed_version
        rec["last_reevaluated_at"] = now.isoformat()
        updated_assets.append(rec)

    mono = detect_algorithmic_monoculture(updated_assets)
    return {
        "feed_version": feed_version,
        "reevaluated_at": now.isoformat(),
        "total_assets": len(updated_assets),
        "reclassified_count": reclassified,
        "monoculture": mono,
        "assets": updated_assets,
    }
