#!/usr/bin/env python3
"""
ZentyQuetry Phase 9 Next-Gen Quantum Agility Engine
==================================================
Provides pure-Python cryptographic agility intelligence for:
1. Interactive Quantum Blast-Radius Topology & Downstream Impact Scoring (9.1)
2. Traffic-Profile Aware Cross-Family Recommendations (9.2)
3. Signed Air-Gap Rule Pack (.zqfeed) Generation & Integrity Verification (9.6)
4. Upstream Platform Default Drift Radar: Inherited Default vs Pinned/Hardcoded + Low-Footprint Profile (9.7)
5. Shift-Left Legacy Code Scanner & Drop-In Wrapper Mapping (9.5)
6. Data Pipeline, API & Data/AI Storage Cryptographic Inventory Tagging (9.8)
"""

import base64
import hashlib
import hmac
import json
import re
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DEFAULT_FEED_RULES = [
    {"id": "NIST-FIPS-203", "algorithm": "ML-KEM-768", "family": "LATTICE", "status": "APPROVED", "min_level": 3},
    {"id": "NIST-FIPS-204", "algorithm": "ML-DSA-65", "family": "LATTICE", "status": "APPROVED", "min_level": 3},
    {"id": "NIST-FIPS-205", "algorithm": "SLH-DSA-SHA2-128s", "family": "HASH_BASED", "status": "APPROVED", "min_level": 1},
    {"id": "LEGACY-RSA-2048", "algorithm": "RSA-2048", "family": "CLASSICAL_FACTORING", "status": "DEPRECATED_SNDL", "sunset": 2030},
    {"id": "SHADOW-RC4-TLS10", "algorithm": "RC4 / TLS 1.0", "family": "BROKEN", "status": "PROHIBITED", "sunset": 2020},
]

# Platform/SDK default PQC inheritance matrix (Phase 9.7)
UPSTREAM_DEFAULT_RADAR = [
    {
        "component": "Go runtime >= 1.24 (crypto/tls)",
        "classification": "INHERITED_PLATFORM_DEFAULT",
        "default_cipher": "X25519MLKEM768",
        "remediation_type": "DEPENDENCY_RUNTIME_UPGRADE",
        "low_footprint_compatible": True,
        "note": "Automatically inherits hybrid ML-KEM-768 in TLS 1.3 ClientHello/ServerHello when unpinned."
    },
    {
        "component": "OpenSSL >= 3.5 / BoringSSL (Chrome 131+ / Cloudflare)",
        "classification": "INHERITED_PLATFORM_DEFAULT",
        "default_cipher": "X25519MLKEM768",
        "remediation_type": "DEPENDENCY_RUNTIME_UPGRADE",
        "low_footprint_compatible": True,
        "note": "Edge CDN and modern TLS libraries negotiate hybrid ML-KEM by default unless CurvePreferences pinned."
    },
    {
        "component": "BouncyCastle >= 1.78 (Java / Spring Boot)",
        "classification": "INHERITED_PLATFORM_DEFAULT",
        "default_cipher": "ML-KEM-768 / ML-DSA-65",
        "remediation_type": "CONFIG_PROVIDER_ENABLEMENT",
        "low_footprint_compatible": False,
        "note": "Requires BCPQCProvider registration; verify legacy KeyStore (.jks) migration to PKCS12."
    },
    {
        "component": "OpenSSL <= 1.1.1 / Pinned RSA-2048 / TLS 1.2",
        "classification": "PINNED_OR_HARDCODED",
        "default_cipher": "RSA-2048 / ECDHE-P256",
        "remediation_type": "CODE_AND_LIBRARY_REFACTOR",
        "low_footprint_compatible": False,
        "note": "Pinned legacy library blocks platform PQC inheritance; requires upgrade or PQC Reverse Proxy sidecar."
    },
]

LEGACY_CODE_SIGNATURES = [
    {
        "pattern": re.compile(r"RSA_PKCS1_PADDING|PKCS1v15|crypto/rsa|RSA\.generate\s*\(\s*(?:1024|2048)", re.IGNORECASE),
        "finding": "Hardcoded Classical RSA Key/Padding",
        "classification": "PINNED_OR_HARDCODED",
        "severity": "HIGH",
        "recommended_wrapper": "NIST FIPS 203 Hybrid X25519 + ML-KEM-768",
        "playbook_algo": "ml-kem-768",
    },
    {
        "pattern": re.compile(r"tls\.VersionTLS10|tls\.VersionTLS11|SSLv3|TLSv1_0|TLSv1_1", re.IGNORECASE),
        "finding": "Pinned Legacy TLS Protocol (< TLS 1.2)",
        "classification": "PINNED_OR_HARDCODED",
        "severity": "CRITICAL",
        "recommended_wrapper": "TLS 1.3 + Hybrid ML-KEM-768 (Zero-Code Proxy / Go 1.24 crypto/tls)",
        "playbook_algo": "ml-kem-768",
    },
    {
        "pattern": re.compile(r"\b(?:MD5|SHA1|DES|3DES|RC4)\b|hashlib\.md5|hashlib\.sha1", re.IGNORECASE),
        "finding": "Shadow Crypto Broken Primitive (MD5/SHA1/DES/RC4)",
        "classification": "CUSTOM_OR_BROKEN_CRYPTO",
        "severity": "CRITICAL",
        "recommended_wrapper": "SHA-256/SHA-3 + NIST FIPS 204 ML-DSA-65 / FIPS 205 SLH-DSA",
        "playbook_algo": "ml-dsa-65",
    },
    {
        "pattern": re.compile(r"CurvePreferences\s*:|secp256r1|prime256v1|ecdsa\.GenerateKey", re.IGNORECASE),
        "finding": "Hardcoded Classical ECC Curve (Blocks Upstream PQC Default)",
        "classification": "PINNED_OR_HARDCODED",
        "severity": "HIGH",
        "recommended_wrapper": "Unpin CurvePreferences or adopt Hybrid X25519+ML-KEM-768 / ML-DSA-65",
        "playbook_algo": "ml-kem-768",
    },
]


def analyze_blast_radius(assets: list) -> dict:
    """
    Build topology graph nodes and calculate downstream SNDL blast-radius
    exposure from CBOM assets (Phase 9.1).
    """
    if not assets:
        return {
            "status": "NO_ASSETS",
            "total_nodes": 0,
            "critical_nodes": 0,
            "hybrid_nodes": 0,
            "ready_nodes": 0,
            "estimated_downstream_records_at_risk": 0,
            "nodes": [],
            "edges": [],
        }

    nodes = [
        {
            "id": "core-vault",
            "label": "Core Data & KMS Vault",
            "tier": "CORE",
            "status": "anchor",
            "downstream_records": len(assets) * 250000,
        }
    ]
    edges = []
    crit = hyb = rdy = 0

    for idx, a in enumerate(assets[:18]):
        target = a.get("target") or a.get("target_identifier") or f"asset-{idx}"
        status = (a.get("status") or a.get("quantum_status") or "vulnerable").lower()
        algo = a.get("algo") or a.get("algorithm") or "Unknown"
        score = float(a.get("score") or a.get("sndl_risk_score") or 50.0)
        if status == "ready":
            rdy += 1
            risk_records = 0
        elif status == "hybrid":
            hyb += 1
            risk_records = 0
        else:
            crit += 1
            risk_records = int(score * 3500)

        node_id = f"node-{idx}"
        nodes.append({
            "id": node_id,
            "label": target,
            "asset_type": a.get("type") or a.get("asset_type") or "TLS_SERVICE",
            "algorithm": algo,
            "status": status,
            "score": score,
            "downstream_records_exposed": risk_records,
            "vendor_tag": a.get("vendor_tag") or "Self-Managed",
        })
        edges.append({"from": node_id, "to": "core-vault", "vulnerable": status == "vulnerable"})

    total_exposed = sum(n.get("downstream_records_exposed", 0) for n in nodes)
    return {
        "status": "READY",
        "total_nodes": len(assets),
        "critical_nodes": crit,
        "hybrid_nodes": hyb,
        "ready_nodes": rdy,
        "estimated_downstream_records_at_risk": total_exposed,
        "nodes": nodes,
        "edges": edges,
    }


def classify_default_inheritance(asset_or_snippet: str) -> dict:
    """
    Phase 9.7: Classify whether a target library/config benefits automatically from
    Inherited Platform Default PQC or is blocked by Pinned/Hardcoded/Custom crypto.
    """
    text = str(asset_or_snippet or "")
    findings = []
    for sig in LEGACY_CODE_SIGNATURES:
        if sig["pattern"].search(text):
            findings.append({
                "finding": sig["finding"],
                "classification": sig["classification"],
                "severity": sig["severity"],
                "recommended_wrapper": sig["recommended_wrapper"],
                "playbook_algo": sig["playbook_algo"],
            })

    if findings:
        classification = "PINNED_OR_HARDCODED"
    elif any(k in text.lower() for k in ("go1.24", "go 1.24", "openssl 3.5", "openssl 3.4", "x25519mlkem768", "cloudflare", "boringssl", "liboqs")):
        classification = "INHERITED_PLATFORM_DEFAULT"
    else:
        classification = "REVIEW_REQUIRED"

    return {
        "classification": classification,
        "findings_count": len(findings),
        "findings": findings,
        "upstream_radar": UPSTREAM_DEFAULT_RADAR,
    }


def classify_data_pipeline_surface(asset: dict) -> dict:
    """
    Phase 9.8: Classify CBOM asset role across Data, API, and Data/AI workloads
    without touching external AI control-plane scope.
    """
    target = str(asset.get("target") or asset.get("target_identifier") or "").lower()
    atype = str(asset.get("type") or asset.get("asset_type") or "").upper()

    if any(k in target for k in ("vector", "embed", "milvus", "pinecone", "qdrant", "model", "llm", "inference")):
        pipeline_layer = "AI_MODEL_OR_VECTOR_STORE"
        secrecy_years = 12
    elif any(k in target for k in ("db", "postgres", "sql", "lake", "s3", "bucket", "minio", "warehouse")):
        pipeline_layer = "DATA_LAKE_STORAGE"
        secrecy_years = 15
    elif "API" in target or atype in ("API_PIPELINE", "ENDPOINT_SERVICE", "TLS_SERVICE"):
        pipeline_layer = "API_GATEWAY_INGRESS"
        secrecy_years = 7
    else:
        pipeline_layer = "CORE_INFRASTRUCTURE_CHANNEL"
        secrecy_years = 10

    return {
        "pipeline_layer": pipeline_layer,
        "recommended_min_secrecy_years": secrecy_years,
    }


def generate_signed_zqfeed(feed_version: str = "NIST-PQC-FEED-2026.2", rules: list = None, signing_seed: str = "ZENTY-AIRGAP-FEED-KEY") -> dict:
    """
    Phase 9.6: Create a deterministic integrity-signed .zqfeed offline rule bundle
    for air-gapped nodes. Uses Ed25519 if private_key.pem is available, else HMAC-SHA256 + SHA-256 digest.
    """
    payload = {
        "format": "ZentyQuetry-Offline-RulePack",
        "feed_version": feed_version,
        "issued_at": datetime.now(timezone.utc).isoformat(),
        "rules": rules or DEFAULT_FEED_RULES,
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    payload_sha256 = hashlib.sha256(canonical).hexdigest()

    priv_path = BASE_DIR / "tools" / "license-issuer" / "keys" / "private_key.pem"
    algorithm = "HMAC-SHA256"
    sig_bytes = hmac.new(hashlib.sha256(signing_seed.encode()).digest(), canonical, hashlib.sha256).digest()

    if priv_path.exists():
        try:
            from cryptography.hazmat.primitives import serialization
            priv_key = serialization.load_pem_private_key(priv_path.read_bytes(), password=None)
            sig_bytes = priv_key.sign(canonical)
            algorithm = "Ed25519"
        except Exception:
            pass

    return {
        "bundle_type": "zqfeed",
        "algorithm": algorithm,
        "sha256": payload_sha256,
        "payload": payload,
        "signature_b64": base64.b64encode(sig_bytes).decode("ascii"),
    }


def verify_signed_zqfeed(bundle_doc: dict, signing_seed: str = "ZENTY-AIRGAP-FEED-KEY") -> dict:
    """Verify integrity and cryptographic signature of an offline .zqfeed bundle."""
    if not isinstance(bundle_doc, dict) or "payload" not in bundle_doc:
        return {"valid": False, "reason": "Malformed .zqfeed structure."}

    payload = bundle_doc["payload"]
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    actual_sha = hashlib.sha256(canonical).hexdigest()
    expected_sha = bundle_doc.get("sha256", "")
    if expected_sha and actual_sha != expected_sha:
        return {"valid": False, "reason": "SHA-256 integrity mismatch (file modified or corrupted)."}

    sig_b64 = bundle_doc.get("signature_b64", "")
    algo = bundle_doc.get("algorithm", "HMAC-SHA256")
    verified = False

    if algo == "Ed25519":
        pub_path = BASE_DIR / "public_key.pem"
        if pub_path.exists():
            try:
                from cryptography.hazmat.primitives import serialization
                pub_key = serialization.load_pem_public_key(pub_path.read_bytes())
                pub_key.verify(base64.b64decode(sig_b64), canonical)
                verified = True
            except Exception:
                verified = False
    else:
        expected_hmac = hmac.new(hashlib.sha256(signing_seed.encode()).digest(), canonical, hashlib.sha256).digest()
        verified = hmac.compare_digest(base64.b64encode(expected_hmac).decode("ascii"), sig_b64)

    return {
        "valid": verified,
        "algorithm": algo,
        "sha256": actual_sha,
        "feed_version": payload.get("feed_version"),
        "rule_count": len(payload.get("rules", [])),
        "reason": "Verified intact air-gap rule pack." if verified else "Signature verification failed.",
    }
