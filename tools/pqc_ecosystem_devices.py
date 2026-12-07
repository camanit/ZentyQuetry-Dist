#!/usr/bin/env python3
"""
ZentyQuetry Phase 10: Ecosystem Synergy, Device/Edge/EV PQC & Migration Governance
===================================================================================
Implements:
1. Cross-Layer Ecosystem Synergy Contract: ZentyQuetry x ancaman.id x ZentyRecon (10.1)
2. Multi-Layer Device PQC Assessment: Mobile, Edge/IoT & Connected EV (HNDL + TNEL) (10.2)
3. Signed Firmware, Binary & OTA Artifact CBOM Scanner (Trust-Now-Exploit-Later Guard) (10.3)
4. Anti-Downgrade / Bidding-Down Proxy Telemetry Evaluator (10.3)
5. Cryptographic Migration Wave Planner: Wave 1-3 (10.3)
6. Vendor & Supply-Chain Cryptographic Readiness Scorecard (10.3)
"""

import hashlib
from pathlib import Path
from datetime import datetime, timezone

ECOSYSTEM_ROLE_BOUNDARIES = {
    "ZentyQuetry": {
        "layer": "CENTRAL_CBOM_AND_MIGRATION_PLANE",
        "maturity": "PRODUCTION_READY",
        "responsibilities": [
            "Cryptographic Bill of Materials (CBOM) inventory & SHA-256 deduplication",
            "Mosca (Y + X > Z) Store-Now-Decrypt-Later risk simulation",
            "Hybrid PQC (ML-KEM, ML-DSA, SLH-DSA) validation, benchmark & air-gap operations",
        ],
    },
    "ancaman.id": {
        "layer": "ENDPOINT_OS_AND_KERNEL_MINIFILTER",
        "maturity": "BETA_INTEGRATION",
        "responsibilities": [
            "OS runtime protection & AI-assisted kernel mini-filter enforcement",
            "Endpoint host cryptographic library & local connection readiness telemetry",
        ],
    },
    "ZentyRecon": {
        "layer": "BROWSER_CLIENT_AND_WEB_SURFACE_RECON",
        "maturity": "BETA_INTEGRATION",
        "responsibilities": [
            "Browser-perspective TLS ClientHello & hybrid key-exchange recon",
            "Web application surface cryptographic header & certificate visibility",
        ],
    },
}

DEVICE_CLASS_PROFILES = {
    "MOBILE_WEARABLE": {
        "label": "Mobile (Android/iOS) & Wearables",
        "lifecycle_years": 5,
        "ram_mb_budget": 128,
        "ota_delta_ceiling_kb": 512,
        "recommended_kex": "Hybrid X25519 + ML-KEM-768",
        "recommended_ota_sig": "ECDSA P-256 + ML-DSA-44/65",
        "fragmentation_risk": "HIGH (OS version & SDK pinning spread across devices)",
    },
    "EDGE_IOT_SENSOR": {
        "label": "Constrained Edge & Industrial IoT",
        "lifecycle_years": 12,
        "ram_mb_budget": 16,
        "ota_delta_ceiling_kb": 128,
        "recommended_kex": "ML-KEM-512 / Hybrid X25519+ML-KEM-512",
        "recommended_ota_sig": "SLH-DSA-SHA2-128s / LMS-XMSS (Stateless/Stateful Hash)",
        "fragmentation_risk": "CRITICAL (MCU RAM/Flash limits & sparse OTA windows)",
    },
    "CONNECTED_EV_VEHICLE": {
        "label": "Software-Defined & Electric Vehicles (EV)",
        "lifecycle_years": 15,
        "ram_mb_budget": 256,
        "ota_delta_ceiling_kb": 1024,
        "recommended_kex": "Hybrid X25519 + ML-KEM-768 (Telematics & V2X)",
        "recommended_ota_sig": "Dual-Root ECDSA + FIPS 205 SLH-DSA (Secure Boot & OTA)",
        "fragmentation_risk": "HIGH (Multi-ECU bus, Digital Key BLE/UWB & 15-year lifespan)",
    },
}


def ingest_ecosystem_telemetry(source_tool: str, events: list) -> dict:
    """
    Phase 10.1: Normalize telemetry from ZentyQuetry, ancaman.id (Kernel Mini-Filter),
    or ZentyRecon (Browser Recon) into a unified CBOM feed with clear role boundaries.
    """
    src_norm = (source_tool or "ZentyQuetry").strip()
    if src_norm.lower() == "ancaman.id":
        canonical_src = "ancaman.id"
        scan_mode = "ENDPOINT_KERNEL_FILTER"
    elif src_norm.lower() == "zentyrecon":
        canonical_src = "ZentyRecon"
        scan_mode = "BROWSER_CLIENT_RECON"
    else:
        canonical_src = "ZentyQuetry"
        scan_mode = "CENTRAL_CBOM_ENGINE"

    role_meta = ECOSYSTEM_ROLE_BOUNDARIES[canonical_src]
    normalized = []
    for idx, ev in enumerate(events or []):
        target = ev.get("target") or ev.get("target_identifier") or ev.get("host") or f"telemetry-{idx}"
        algo = ev.get("algorithm") or ev.get("algo") or ev.get("negotiated_cipher") or "Unknown"
        status = (ev.get("quantum_status") or ev.get("status") or "").lower()
        if not status:
            up = algo.upper()
            if "SLH-DSA" in up or "ML-DSA" in up or "ML-KEM" in up:
                status = "hybrid" if ("HYBRID" in up or "X25519+" in up or "X25519_" in up) else "ready"
            else:
                status = "vulnerable"

        fp = hashlib.sha256(f"{canonical_src}|{target}|{algo}".encode("utf-8")).hexdigest()
        normalized.append({
            "id": ev.get("id") or f"eco-{fp[:10]}",
            "target": target,
            "type": ev.get("asset_type") or ev.get("type") or scan_mode,
            "algo": algo,
            "status": status,
            "score": str(ev.get("score") or ("24.0" if status == "hybrid" else ("8.5" if status == "ready" else "91.0"))),
            "scan_mode": scan_mode,
            "source_tool": canonical_src,
            "ecosystem_layer": role_meta["layer"],
            "maturity_stage": role_meta["maturity"],
            "asset_fingerprint": fp,
            "ingested_at": datetime.now(timezone.utc).isoformat(),
        })

    return {
        "source_tool": canonical_src,
        "role_boundary": role_meta,
        "ingested_count": len(normalized),
        "records": normalized,
    }


def assess_device_pqc_surface(device_class: str = "CONNECTED_EV_VEHICLE", layers_state: dict = None) -> dict:
    """
    Phase 10.2: Audit dual PQC threats (Harvest-Now-Decrypt-Later & Trust-Now-Exploit-Later)
    and multi-layer separation (Network vs Auth vs OTA/Boot vs Proximity) for non-server devices.
    """
    key = (device_class or "CONNECTED_EV_VEHICLE").upper()
    prof = DEVICE_CLASS_PROFILES.get(key, DEVICE_CLASS_PROFILES["CONNECTED_EV_VEHICLE"])
    state = layers_state or {}

    layers = [
        {
            "layer": "Network & Telematics Transport",
            "threat_vector": "HARVEST_NOW_DECRYPT_LATER",
            "function_type": "CONFIDENTIALITY_ENCRYPTION",
            "algorithm": state.get("network_algo", "TLS 1.2 ECDHE-RSA (Classical)"),
        },
        {
            "layer": "Device Identity & Backend Auth",
            "threat_vector": "TRUST_NOW_EXPLOIT_LATER",
            "function_type": "AUTHENTICATION_VERIFICATION",
            "algorithm": state.get("identity_algo", "ECDSA P-256"),
        },
        {
            "layer": "Secure Boot & Firmware / OTA Signing",
            "threat_vector": "TRUST_NOW_EXPLOIT_LATER",
            "function_type": "INTEGRITY_VERIFICATION",
            "algorithm": state.get("ota_algo", "RSA-2048 Code Signing"),
        },
        {
            "layer": "Proximity Access (Digital Key / BLE / UWB / V2X)",
            "threat_vector": "DUAL_ENCRYPTION_AND_AUTH",
            "function_type": "PROXIMITY_SESSION",
            "algorithm": state.get("proximity_algo", "AES-128 + ECDH P-256"),
        },
    ]

    protected_layers = 0
    for lyr in layers:
        alg_up = lyr["algorithm"].upper()
        is_pqc = any(k in alg_up for k in ("ML-KEM", "ML-DSA", "SLH-DSA", "LMS", "XMSS", "HYBRID"))
        lyr["pqc_protected"] = is_pqc
        if is_pqc:
            protected_layers += 1

    readiness_pct = round((protected_layers / len(layers)) * 100)
    return {
        "device_class": key,
        "profile": prof,
        "layers_audited": len(layers),
        "protected_layers": protected_layers,
        "readiness_pct": readiness_pct,
        "trust_now_exploit_later_exposed": not layers[2]["pqc_protected"],
        "harvest_now_decrypt_later_exposed": not layers[0]["pqc_protected"],
        "layers": layers,
        "crypto_agility_guidance": (
            f"Separate confidentiality ({prof['recommended_kex']}) from long-lived verification ({prof['recommended_ota_sig']}) "
            f"over {prof['lifecycle_years']}-year lifecycle; avoid ROM-hardcoded classical roots."
        ),
    }


def scan_artifact_trust_chain(target_path_or_meta) -> dict:
    """
    Phase 10.3: Signed Firmware, Binary & OTA Artifact CBOM Scanner (Trust-Now-Exploit-Later Guard).
    Accepts either a Path/string to a binary/firmware/package OR a metadata dict.
    """
    if isinstance(target_path_or_meta, dict):
        name = target_path_or_meta.get("artifact_name") or "ota-firmware.bin"
        sig_algo = target_path_or_meta.get("signature_algo") or "RSA-2048-PKCS1v15"
        lifecycle_years = int(target_path_or_meta.get("lifecycle_years", 10))
        digest = target_path_or_meta.get("sha256") or hashlib.sha256(name.encode("utf-8")).hexdigest()
        format_type = target_path_or_meta.get("format") or "OTA_METADATA"
    else:
        p = Path(str(target_path_or_meta))
        if not p.exists() or not p.is_file():
            return {"status": "ERROR", "message": f"Artifact not found: {p}"}
        raw = p.read_bytes()
        name = p.name
        digest = hashlib.sha256(raw).hexdigest()
        lifecycle_years = 10
        ext = p.suffix.lower()
        if raw.startswith(b"MZ"):
            format_type = "WINDOWS_PE_BINARY"
        elif raw.startswith(b"PK\x03\x04") or ext in (".apk", ".ipa", ".jar"):
            format_type = "MOBILE_OR_ARCHIVE_PACKAGE"
        else:
            format_type = "FIRMWARE_OR_BLOB"

        text_probe = raw[:65536].decode("latin1", errors="ignore").upper()
        if "SLH-DSA" in text_probe or "SPHINCS" in text_probe:
            sig_algo = "SLH-DSA (FIPS 205)"
        elif "ML-DSA" in text_probe or "DILITHIUM" in text_probe:
            sig_algo = "ML-DSA (FIPS 204)"
        elif "ECDSA" in text_probe or "SECP256" in text_probe:
            sig_algo = "ECDSA P-256 (Classical)"
        else:
            sig_algo = "RSA-2048 Authenticode / PKCS#7 (Classical)"

    sig_up = sig_algo.upper()
    is_pqc_sig = any(k in sig_up for k in ("SLH-DSA", "ML-DSA", "LMS", "XMSS", "HYBRID"))
    tnel_risk = "LOW_PQC_ALIGNED" if is_pqc_sig else ("CRITICAL_TNEL_EXPOSURE" if lifecycle_years >= 7 else "HIGH_TNEL_EXPOSURE")

    return {
        "status": "SUCCESS",
        "artifact_name": name,
        "artifact_format": format_type,
        "sha256": digest,
        "asset_fingerprint": hashlib.sha256(f"{name}|{format_type}|{digest}".encode("utf-8")).hexdigest(),
        "signature_algorithm": sig_algo,
        "lifecycle_years": lifecycle_years,
        "trust_now_exploit_later_risk": tnel_risk,
        "quantum_status": "READY" if is_pqc_sig else "VULNERABLE",
        "recommendation": (
            "Artifact trust chain includes PQC verification."
            if is_pqc_sig
            else "Adopt dual-signing (Classical + NIST FIPS 205 SLH-DSA / FIPS 204 ML-DSA) before deploying long-lived OTA/firmware updates."
        ),
    }


def evaluate_proxy_downgrade_telemetry(handshake_logs: list, expected_hybrid_marker: str = "mlkem") -> dict:
    """
    Phase 10.3: Anti-Downgrade / Bidding-Down Attack Telemetry for deploy/pqc-proxy.
    Detects TLS handshakes that fell back from hybrid ML-KEM to classical curves (X25519 / P-256).
    """
    total = len(handshake_logs or [])
    if total == 0:
        return {
            "status": "NO_TRAFFIC",
            "total_handshakes": 0,
            "hybrid_count": 0,
            "downgrade_count": 0,
            "downgrade_rate_pct": 0.0,
            "alerts": [],
        }

    hybrid_count = 0
    downgrade_alerts = []
    marker = expected_hybrid_marker.lower()

    for idx, entry in enumerate(handshake_logs):
        curve = str(entry.get("ssl_curve") or entry.get("pqc_handshake") or "").lower()
        proto = str(entry.get("ssl_protocol") or "TLSv1.3")
        client = str(entry.get("remote_addr") or f"client-{idx}")
        if marker in curve or "kyber" in curve:
            hybrid_count += 1
        else:
            downgrade_alerts.append({
                "remote_addr": client,
                "ssl_protocol": proto,
                "negotiated_curve": curve or "RSA_OR_NONE",
                "alert_type": "BIDDING_DOWN_TO_CLASSICAL",
                "severity": "HIGH",
            })

    downgrade_count = len(downgrade_alerts)
    rate_pct = round((downgrade_count / total) * 100, 2)
    status = "DOWNGRADE_ALERT" if downgrade_count > 0 else "HYBRID_ENFORCED"

    return {
        "status": status,
        "total_handshakes": total,
        "hybrid_count": hybrid_count,
        "downgrade_count": downgrade_count,
        "downgrade_rate_pct": rate_pct,
        "alerts": downgrade_alerts[:25],
    }


def plan_migration_waves(assets: list) -> dict:
    """
    Phase 10.3: Cryptographic Migration Wave & Dependency Planner (Wave 1-3).
    """
    waves = {"wave_1_quick_wins": [], "wave_2_code_refactoring": [], "wave_3_hardware_firmware": []}

    for a in assets or []:
        target = a.get("target") or a.get("target_identifier") or "unknown"
        atype = str(a.get("type") or a.get("asset_type") or "").upper()
        status = (a.get("status") or a.get("quantum_status") or "vulnerable").lower()
        inherit = str(a.get("default_classification") or "").upper()

        if status in ("ready", "hybrid"):
            continue

        entry = {
            "target": target,
            "algorithm": a.get("algo") or a.get("algorithm") or "Unknown",
            "vendor_tag": a.get("vendor_tag") or "Self-Managed",
            "score": float(a.get("score") or a.get("sndl_risk_score") or 85.0),
        }

        if any(k in atype for k in ("FIRMWARE", "OTA", "HSM", "IOT", "EV", "HARDWARE")):
            waves["wave_3_hardware_firmware"].append(entry)
        elif inherit == "PINNED_OR_HARDCODED" or bool(a.get("is_shadow_crypto")):
            waves["wave_2_code_refactoring"].append(entry)
        else:
            waves["wave_1_quick_wins"].append(entry)

    return {
        "total_pending_migrations": sum(len(v) for v in waves.values()),
        **waves,
    }


def build_vendor_readiness_scorecard(assets: list) -> list:
    """
    Phase 10.3: Vendor & Supply-Chain Cryptographic Readiness Scorecard.
    """
    buckets = {}
    for a in assets or []:
        vendor = a.get("vendor_tag") or "Self-Managed / Internal Infrastructure"
        status = (a.get("status") or a.get("quantum_status") or "vulnerable").lower()
        b = buckets.setdefault(vendor, {"vendor": vendor, "total": 0, "ready_or_hybrid": 0, "vulnerable": 0})
        b["total"] += 1
        if status in ("ready", "hybrid"):
            b["ready_or_hybrid"] += 1
        else:
            b["vulnerable"] += 1

    scorecard = []
    for v in buckets.values():
        pct = round((v["ready_or_hybrid"] / v["total"]) * 100) if v["total"] > 0 else 0
        tier = "APPROVED_PQC_READY" if pct >= 80 else ("ENGAGE_VENDOR_ROADMAP" if pct >= 40 else "HIGH_SNDL_EXPOSURE")
        scorecard.append({**v, "readiness_pct": pct, "governance_rating": tier})

    scorecard.sort(key=lambda x: (x["vulnerable"], -x["total"]), reverse=True)
    return scorecard
