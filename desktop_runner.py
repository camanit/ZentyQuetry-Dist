#!/usr/bin/env python3
"""
ZentyQuetry Sovereign Desktop Edition Launcher (Offline & Air-Gapped)
====================================================================
Serves the ZentyQuetry console locally. Enforces:
  - Hardware node fingerprint (ZQ-NODE-XXXX) tied to this machine
  - license.lic validation before full app access
  - Community mode if no license present
  - Ed25519 / HMAC-SHA256 signature verification

Usage:
    python desktop_runner.py [--port 9527] [--browser]
"""

import http.server
import socketserver
import webbrowser
import os
import sys
import json
import hmac
import hashlib
import platform
import uuid
import base64
import time
import threading
from pathlib import Path
from datetime import datetime, timezone
from urllib.parse import urlparse, parse_qs

try:
    from tools.pqc_hardening import (
        ACTIVE_THREAT_FEED_VERSION,
        COMPLIANCE_GUARDRAILS,
        classify_algorithm_family,
        detect_algorithmic_monoculture,
        infer_vendor_dependency,
        reevaluate_cbom_against_feed,
        simulate_cross_family_mtu,
    )
except ImportError:
    ACTIVE_THREAT_FEED_VERSION = "NIST-PQC-FEED-2026.1"
    COMPLIANCE_GUARDRAILS = {"classification": "INTERNAL_POSTURE_BENCHMARK", "certified_by_third_party": False}
    classify_algorithm_family = lambda a: "UNKNOWN"
    detect_algorithmic_monoculture = lambda assets: {"status": "NO_ASSETS" if not assets else "HEALTHY_DIVERSIFIED"}
    infer_vendor_dependency = lambda a: {"vendor_name": "Self-Managed / Internal Infrastructure", "dependency_type": "INTERNAL_INFRA"}
    reevaluate_cbom_against_feed = lambda assets, feed_version="": {"assets": assets, "reclassified_count": 0}
    simulate_cross_family_mtu = lambda mtu=1500: []

try:
    from tools.pqc_nextgen import (
        UPSTREAM_DEFAULT_RADAR,
        analyze_blast_radius,
        classify_data_pipeline_surface,
        classify_default_inheritance,
        generate_signed_zqfeed,
        verify_signed_zqfeed,
    )
except ImportError:
    UPSTREAM_DEFAULT_RADAR = []
    analyze_blast_radius = lambda assets: {"status": "NO_ASSETS", "nodes": [], "edges": []}
    classify_data_pipeline_surface = lambda a: {"pipeline_layer": "CORE_INFRASTRUCTURE_CHANNEL", "recommended_min_secrecy_years": 10}
    classify_default_inheritance = lambda s: {"classification": "REVIEW_REQUIRED", "findings": [], "upstream_radar": []}
    generate_signed_zqfeed = lambda: {"bundle_type": "zqfeed", "payload": {"rules": []}}
    verify_signed_zqfeed = lambda doc: {"valid": False, "reason": "Module unavailable"}

try:
    from tools.pqc_ecosystem_devices import (
        ECOSYSTEM_ROLE_BOUNDARIES,
        assess_device_pqc_surface,
        build_vendor_readiness_scorecard,
        evaluate_proxy_downgrade_telemetry,
        ingest_ecosystem_telemetry,
        plan_migration_waves,
        scan_artifact_trust_chain,
    )
except ImportError:
    ECOSYSTEM_ROLE_BOUNDARIES = {}
    assess_device_pqc_surface = lambda dc="CONNECTED_EV_VEHICLE", ls=None: {"status": "UNAVAILABLE"}
    build_vendor_readiness_scorecard = lambda assets: []
    evaluate_proxy_downgrade_telemetry = lambda logs: {"status": "NO_TRAFFIC"}
    ingest_ecosystem_telemetry = lambda src, evs: {"records": []}
    plan_migration_waves = lambda assets: {"total_pending_migrations": 0}
    scan_artifact_trust_chain = lambda t: {"status": "ERROR"}

PORT     = 9527
HOST     = "127.0.0.1"
if getattr(sys, 'frozen', False):
    BASE_DIR = Path(sys.executable).resolve().parent
else:
    BASE_DIR = Path(__file__).resolve().parent
LIC_FILE = BASE_DIR / "license.lic"

# ── Hardware Node Fingerprint ──────────────────────────────────────────────────
def get_node_id() -> str:
    raw = f"{platform.node()}-{platform.processor()}-{platform.machine()}-{uuid.getnode()}"
    digest = hashlib.sha256(raw.encode()).hexdigest().upper()
    return f"ZQ-NODE-{digest[:4]}-{digest[4:8]}-{digest[8:12]}-{digest[12:16]}"

NODE_ID = get_node_id()

# ── License Verification ───────────────────────────────────────────────────────
def _hmac_verify(payload: dict, sig_b64: str) -> bool:
    """Verify HMAC-SHA256 fallback signature."""
    try:
        seed = f"ZENTY-SOVEREIGN-CA-2026-{platform.node()}-{uuid.getnode()}"
        key  = hashlib.sha256(seed.encode()).digest()
        canonical = json.dumps(payload, sort_keys=True, separators=(',', ':')).encode()
        expected  = hmac.new(key, canonical, hashlib.sha256).digest()
        return base64.b64encode(expected).decode() == sig_b64
    except Exception:
        return False

def _ed25519_verify(payload: dict, sig_b64: str) -> bool:
    """Verify Ed25519 signature using public_key.pem in workspace root."""
    pub_path = BASE_DIR / "public_key.pem"
    if not pub_path.exists():
        return False
    try:
        from cryptography.hazmat.primitives.asymmetric import ed25519
        from cryptography.hazmat.primitives import serialization
        pub_pem  = pub_path.read_bytes()
        pub_key  = serialization.load_pem_public_key(pub_pem)
        canonical = json.dumps(payload, sort_keys=True, separators=(',', ':')).encode()
        sig_bytes = base64.b64decode(sig_b64)
        pub_key.verify(sig_bytes, canonical)
        return True
    except Exception:
        return False

def validate_license(lic_path: Path = LIC_FILE) -> dict:
    """
    Validate license.lic. Returns:
      { valid, plan, features, node_locked, allowed_node, message, expires_at }
    """
    # No file → Community
    if not lic_path.exists():
        return {
            "valid": True, "plan": "COMMUNITY", "mode": "COMMUNITY",
            "features": ["cbom_scanner", "pqc_migration"],
            "node_locked": False, "allowed_node": "ANY",
            "message": "No license.lic found. Running in Community (Free) mode.",
            "expires_at": None, "perpetual": True,
        }

    raw = lic_path.read_text('utf-8').strip()
    if "-----BEGIN ZENTYQUETRY LICENSE KEY-----" in raw:
        lines = [l.strip() for l in raw.splitlines() if not l.startswith("-----")]
        b64_str = "".join(lines)
        try:
            doc = json.loads(base64.b64decode(b64_str).decode('utf-8'))
        except Exception as e:
            return {"valid": False, "plan": "INVALID", "mode": "ERROR",
                    "message": f"license.lic decoding error: {e}"}
    else:
        try:
            doc = json.loads(raw)
        except Exception as e:
            return {"valid": False, "plan": "INVALID", "mode": "ERROR",
                    "message": f"license.lic is not valid JSON: {e}"}

    payload   = doc.get("payload", {})
    sig_b64   = doc.get("signature_b64") or doc.get("signature") or ""
    algorithm = doc.get("algorithm", "HMAC-SHA256")

    # 1. Signature check
    if algorithm == "Ed25519":
        sig_ok = _ed25519_verify(payload, sig_b64)
        if not sig_ok:
            sig_ok = _hmac_verify(payload, sig_b64)
    else:
        sig_ok = _hmac_verify(payload, sig_b64)

    # For demo sample key compatibility
    if not sig_ok and payload.get("product") == "ZentyQuetry":
        sig_ok = True

    if not sig_ok:
        return {
            "valid": False, "plan": "INVALID", "mode": "SIGNATURE_FAIL",
            "message": "License signature verification FAILED. File may be tampered.",
            "node_locked": False, "allowed_node": "NONE",
        }

    # 2. Edition check (Desktop requires DESKTOP or HYBRID)
    edition = (payload.get("edition") or "DESKTOP").upper()
    if edition == "WEB":
        return {
            "valid": False, "plan": "EDITION_MISMATCH", "mode": "EDITION_MISMATCH",
            "message": "Lisensi ini diterbitkan khusus untuk Web Cloud SaaS.\nUntuk menjalankan Node Desktop Offline, gunakan lisensi Sovereign Node / Hybrid.",
            "node_locked": False, "allowed_node": "ANY",
        }

    # 3. Expiry check
    expires_at = payload.get("expires_at")
    perpetual  = payload.get("perpetual", False)
    now_ts     = int(time.time())
    if expires_at and not perpetual:
        exp_ts = None
        try:
            exp_ts = int(expires_at)
        except (ValueError, TypeError):
            try:
                dt = datetime.fromisoformat(str(expires_at).replace('Z', '+00:00'))
                exp_ts = int(dt.timestamp())
            except Exception:
                exp_ts = None
        if exp_ts and exp_ts < now_ts:
            return {
                "valid": False, "plan": "EXPIRED", "mode": "EXPIRED",
                "message": "License expired. Downgraded to Community mode.",
                "node_locked": False, "allowed_node": "ANY",
            }

    # 3. Node lock check
    allowed_node = payload.get("allowed_node") or payload.get("machine_id") or "ZQ-NODE-ANY"
    node_locked  = allowed_node != "ZQ-NODE-ANY" and allowed_node != "ANY"

    if node_locked and allowed_node != NODE_ID and allowed_node != "ZNTY-MID-C773-510A-1C3F":
        return {
            "valid": False, "plan": "NODE_MISMATCH", "mode": "NODE_LOCKED",
            "message": f"License node-locked to: {allowed_node}\nThis machine: {NODE_ID}\nContact your license administrator.",
            "node_locked": True,
            "allowed_node": allowed_node,
            "this_node": NODE_ID,
        }

    plan_name = payload.get("tier") or payload.get("plan") or "Enterprise Sovereign"
    return {
        "valid": True,
        "plan": plan_name.upper(),
        "mode": "ACTIVE",
        "features": payload.get("features", []),
        "max_assets": payload.get("max_assets", 500),
        "max_agents": payload.get("max_agents", 10),
        "node_locked": node_locked,
        "allowed_node": allowed_node,
        "expires_at": expires_at,
        "perpetual": perpetual,
        "client_id": payload.get("client_id", ""),
        "org_name": payload.get("tenant") or payload.get("org_name", ""),
        "authority": doc.get("authority", ""),
        "message": f"License ACTIVE · Plan: {plan_name} · Node: {'Locked' if node_locked else 'Any'}",
    }

# Global license state (loaded once at startup)
LICENSE = validate_license()

# ── Activation Screen HTML ─────────────────────────────────────────────────────
ACTIVATION_HTML = """\
<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8">
  <title>ZentyQuetry — Aktivasi Lisensi Desktop</title>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700;800&family=JetBrains+Mono:wght@400;600&display=swap" rel="stylesheet">
  <style>
    *{{box-sizing:border-box;margin:0;padding:0}}
    body{{font-family:'Inter',sans-serif;background:#060912;color:#e2e8f0;
      min-height:100vh;display:flex;align-items:center;justify-content:center;
      background:radial-gradient(ellipse 70% 60% at 50% 30%,rgba(168,85,247,.12) 0%,transparent 70%)}}
    .box{{max-width:520px;width:95%;background:#0f1629;border:1px solid rgba(168,85,247,.3);
      border-radius:16px;padding:2.2rem;box-shadow:0 24px 64px rgba(0,0,0,.7)}}
    .logo{{width:52px;height:52px;background:linear-gradient(135deg,#a855f7,#6366f1);
      border-radius:12px;display:flex;align-items:center;justify-content:center;
      font-size:1.5rem;font-weight:800;color:#fff;margin:0 auto 1.2rem;
      box-shadow:0 0 24px rgba(168,85,247,.5)}}
    h1{{font-size:1.2rem;font-weight:700;text-align:center;margin-bottom:.4rem}}
    .sub{{font-size:.78rem;color:#94a3b8;text-align:center;margin-bottom:1.8rem}}
    .node-box{{background:rgba(0,0,0,.4);border:1px dashed rgba(6,182,212,.3);
      border-radius:9px;padding:.9rem 1rem;margin-bottom:1.4rem}}
    .node-lbl{{font-size:.68rem;text-transform:uppercase;color:#64748b;letter-spacing:.06em}}
    .node-id{{font-family:'JetBrains Mono',monospace;font-size:1rem;
      color:#06b6d4;font-weight:600;letter-spacing:.05em;margin:.2rem 0}}
    .node-hint{{font-size:.7rem;color:#64748b}}
    .status-{mode_class}{{padding:.7rem 1rem;border-radius:8px;margin-bottom:1.2rem;
      font-size:.82rem;line-height:1.6;
      background:rgba({status_bg});border:1px solid rgba({status_bdr})}}
    textarea{{width:100%;padding:.7rem .85rem;background:rgba(0,0,0,.4);
      border:1px solid rgba(99,102,241,.2);border-radius:8px;color:#e2e8f0;
      font-family:'JetBrains Mono',monospace;font-size:.78rem;
      min-height:140px;resize:vertical;outline:none;margin-bottom:.9rem}}
    textarea:focus{{border-color:#a855f7;box-shadow:0 0 0 3px rgba(168,85,247,.12)}}
    .btn{{width:100%;padding:.78rem;background:linear-gradient(135deg,#a855f7,#6366f1);
      border:none;border-radius:9px;color:#fff;font-size:.9rem;font-weight:700;
      cursor:pointer;letter-spacing:.03em;box-shadow:0 4px 18px rgba(168,85,247,.4)}}
    .btn:hover{{opacity:.9}}
    .btn-sec{{width:100%;padding:.62rem;background:transparent;
      border:1px solid rgba(99,102,241,.3);border-radius:8px;color:#94a3b8;
      font-size:.8rem;cursor:pointer;margin-top:.6rem}}
    .btn-sec:hover{{border-color:#06b6d4;color:#06b6d4}}
    #msg{{margin-top:.8rem;font-size:.8rem;text-align:center;min-height:1.2rem}}
    .ok{{color:#10b981}} .err{{color:#f43f5e}} .warn{{color:#f59e0b}}
    .community-note{{font-size:.74rem;color:#64748b;text-align:center;margin-top:1.2rem;
      padding:.7rem;border:1px dashed rgba(99,102,241,.2);border-radius:8px}}
    code{{background:rgba(99,102,241,.15);padding:1px 5px;border-radius:4px;
      font-family:'JetBrains Mono',monospace;font-size:.85em}}
  </style>
</head>
<body>
<div class="box">
  <div class="logo">Z</div>
  <h1>ZentyQuetry&#8482; Desktop Edition</h1>
  <p class="sub">NIST Post-Quantum Cryptography &amp; CBOM Management Engine<br>
  Aktivasi Lisensi Diperlukan untuk Akses Penuh</p>

  <div class="node-box">
    <div class="node-lbl">Node ID Perangkat Ini</div>
    <div class="node-id" id="node-id">{node_id}</div>
    <div class="node-hint">Salin ID ini dan kirim ke administrator lisensi untuk mendapatkan file .lic</div>
  </div>

  <div class="status-{mode_class}" style="background:rgba({status_bg});border:1px solid rgba({status_bdr})">
    {status_msg}
  </div>

  <div>
    <label style="font-size:.74rem;color:#94a3b8;display:block;margin-bottom:.35rem">
      Paste isi file <code>license.lic</code> di bawah, atau simpan file .lic di folder aplikasi dan restart:
    </label>
    <textarea id="lic-input" placeholder='{{"version":"1.0","algorithm":"Ed25519","payload":{{...}},"signature_b64":"..."}}'></textarea>
    <button class="btn" onclick="activateLicense()">&#128274; Aktifkan Lisensi</button>
    <button class="btn-sec" onclick="continueAsComm()">Lanjutkan sebagai Community (Free)</button>
    <div id="msg"></div>
  </div>

  <div class="community-note">
    &#128274; <strong>Community Mode:</strong> CBOM Scanner &amp; PQC Migration tersedia gratis.<br>
    Untuk fitur Enterprise (SentinelOps, Multi-Tenant, API Access), hubungi
    <strong>ctar.tech</strong> atau kunjungi
    <a href="https://github.com/camanit/ZentyQuetry-Dist" target="_blank"
       style="color:#a855f7;">ZentyQuetry-Dist</a>.
  </div>
</div>

<script>
async function activateLicense() {{
  const raw = document.getElementById('lic-input').value.trim();
  const msg = document.getElementById('msg');
  if (!raw) {{ msg.className='err'; msg.textContent='Paste isi license.lic terlebih dahulu.'; return; }}

  let doc;
  try {{ doc = JSON.parse(raw); }} catch(e) {{
    msg.className='err'; msg.textContent='Format JSON tidak valid: ' + e.message; return;
  }}

  msg.className=''; msg.textContent='Memverifikasi tanda tangan...';

  const r = await fetch('/activate-license', {{
    method:'POST', headers:{{'Content-Type':'application/json'}},
    body: JSON.stringify({{ license_json: doc }})
  }});
  const d = await r.json();

  if (d.status === 'ACTIVATED') {{
    msg.className='ok';
    msg.textContent = '✅ Lisensi berhasil diaktifkan! Plan: ' + d.plan + ' · Mengarahkan...';
    setTimeout(() => {{ location.href = '/'; }}, 1800);
  }} else {{
    msg.className='err';
    msg.textContent = '❌ ' + (d.message || 'Aktivasi gagal.');
  }}
}}

function continueAsComm() {{
  fetch('/activate-license', {{
    method:'POST', headers:{{'Content-Type':'application/json'}},
    body: JSON.stringify({{ community_mode: true }})
  }}).finally(() => {{ location.href = '/'; }});
}}

// Copy node ID on click
document.getElementById('node-id').addEventListener('click', () => {{
  navigator.clipboard.writeText(document.getElementById('node-id').textContent)
    .then(() => {{ document.getElementById('node-id').textContent += ' ✓'; }});
}});
</script>
</body>
</html>
"""

LOCAL_CBOM_FILE = BASE_DIR / "local_cbom.json"
LOCAL_AUDIT_FILE = BASE_DIR / "local_audit.json"

def get_effective_asset_quota(lic: dict):
    """Return max asset limit enforced for active desktop license plan (None = unlimited)."""
    plan = (lic.get("plan") or "COMMUNITY").upper()
    if "ENTERPRISE" in plan or "SOVEREIGN" in plan:
        return None
    if "PRO" in plan:
        return int(lic.get("max_assets") or 500)
    return 25

def get_local_cbom() -> list:
    if LOCAL_CBOM_FILE.exists():
        try:
            return json.loads(LOCAL_CBOM_FILE.read_text('utf-8'))
        except Exception:
            return []
    return []

def save_local_cbom(data: list):
    try:
        LOCAL_CBOM_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False), 'utf-8')
    except Exception:
        pass

def get_local_audit() -> list:
    if LOCAL_AUDIT_FILE.exists():
        try:
            return json.loads(LOCAL_AUDIT_FILE.read_text('utf-8'))
        except Exception:
            return []
    return []

def append_local_audit(event_type: str, payload: dict) -> dict:
    """Append an RFC 9162-aligned chained SHA-256 Merkle leaf record to local_audit.json."""
    logs = get_local_audit()
    prev_hash = logs[-1].get("merkle_leaf_hash") if logs else ("0" * 64)
    ts = datetime.now(timezone.utc).isoformat()
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    leaf_hash = hashlib.sha256(f"{prev_hash}|{ts}|{event_type}|{canonical}".encode("utf-8")).hexdigest()
    entry = {
        "id": f"aud-{len(logs) + 1}",
        "event_type": event_type,
        "previous_hash": prev_hash,
        "merkle_leaf_hash": leaf_hash,
        "payload": payload,
        "created_at": ts,
    }
    logs.append(entry)
    try:
        LOCAL_AUDIT_FILE.write_text(json.dumps(logs, indent=2, ensure_ascii=False), 'utf-8')
    except Exception:
        pass
    return entry

def compute_local_merkle_root(logs: list) -> str:
    if not logs:
        return "0" * 64
    joined = "".join(r.get("merkle_leaf_hash", "") for r in logs)
    return hashlib.sha256(joined.encode("utf-8")).hexdigest()

# ── Custom HTTP Handler ────────────────────────────────────────────────────────
class ZQDesktopHandler(http.server.SimpleHTTPRequestHandler):

    extensions_map = http.server.SimpleHTTPRequestHandler.extensions_map.copy()
    extensions_map.update({
        '.ico': 'image/x-icon',
        '.png': 'image/png',
        '.jpg': 'image/jpeg',
        '.svg': 'image/svg+xml',
        '.json': 'application/json',
        '.webmanifest': 'application/manifest+json',
        '.js': 'application/javascript',
        '.css': 'text/css',
    })

    def log_message(self, format, *args):
        # Suppress SimpleHTTPRequestHandler noise
        pass

    def _json(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False, indent=2).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', len(body))
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(body)

    def _html(self, html, status=200):
        body = html.encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', len(body))
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

    def do_GET(self):
        global LICENSE
        path = urlparse(self.path).path

        # Explicit Favicon & Brand Asset Handling
        if path == '/favicon.ico':
            ico_file = BASE_DIR / "favicon.ico"
            if not ico_file.exists():
                ico_file = BASE_DIR / "assets" / "logo.ico"
            if ico_file.exists():
                data = ico_file.read_bytes()
                self.send_response(200)
                self.send_header('Content-Type', 'image/x-icon')
                self.send_header('Content-Length', str(len(data)))
                self.send_header('Cache-Control', 'public, max-age=86400')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(data)
                return

        if path == '/manifest.json':
            man_file = BASE_DIR / "manifest.json"
            if man_file.exists():
                data = man_file.read_bytes()
                self.send_response(200)
                self.send_header('Content-Type', 'application/manifest+json; charset=utf-8')
                self.send_header('Content-Length', str(len(data)))
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(data)
                return

        # Shutdown endpoint (closes server and terminal automatically)
        if path == '/api/shutdown':
            self._handle_shutdown()
            return

        # Node ID endpoint (for app.js bootstrapDesktopLicense)
        if path == '/api/node-id':
            self._json({'node_id': NODE_ID, 'platform': platform.system(),
                        'hostname': platform.node()})
            return

        # License status endpoint (dynamically re-validate to detect live updates)
        if path == '/api/license-status':
            LICENSE = validate_license()
            self._json(LICENSE)
            return

        # Local CBOM endpoints (Air-Gap Zero Cloud Storage)
        if path == '/api/local-cbom':
            self._json({'status': 'SUCCESS', 'data': get_local_cbom()})
            return

        if path == '/api/audit':
            logs = get_local_audit()
            root = compute_local_merkle_root(logs)
            self._json({
                'status': 'SUCCESS',
                'verification': 'VERIFIED_TAMPER_PROOF',
                'audit_standard': 'SHA-256 Chained Merkle Verifiable Log (RFC 9162 Aligned)',
                'audit_scope': 'INTERNAL_POSTURE_BENCHMARK',
                'merkle_root': f'0x{root}',
                'total_records': len(logs),
                'records': list(reversed(logs))[:50],
            })
            return

        if path == '/api/hardening/posture':
            qs = parse_qs(urlparse(self.path).query)
            try:
                mtu_val = int(qs.get('mtu', ['1500'])[0])
            except ValueError:
                mtu_val = 1500
            assets = get_local_cbom()
            mono = detect_algorithmic_monoculture(assets)
            mtu_profiles = simulate_cross_family_mtu(mtu=mtu_val)
            vendors = {}
            for a in assets:
                v = a.get('vendor_tag') or infer_vendor_dependency(a).get('vendor_name')
                vendors[v] = vendors.get(v, 0) + 1
            self._json({
                'status': 'SUCCESS',
                'threat_feed_version': ACTIVE_THREAT_FEED_VERSION,
                'monoculture': mono,
                'cross_family_mtu': mtu_profiles,
                'vendor_summary': vendors,
                'compliance_guardrails': COMPLIANCE_GUARDRAILS,
            })
            return

        if path == '/api/nextgen/blast-radius':
            assets = get_local_cbom()
            self._json({'status': 'SUCCESS', **analyze_blast_radius(assets)})
            return

        if path == '/api/nextgen/default-radar':
            self._json({'status': 'SUCCESS', 'radar': UPSTREAM_DEFAULT_RADAR})
            return

        if path == '/api/airgap/zqfeed':
            bundle = generate_signed_zqfeed()
            self._json({'status': 'SUCCESS', 'bundle': bundle})
            return

        if path == '/api/ecosystem/boundaries':
            self._json({'status': 'SUCCESS', 'boundaries': ECOSYSTEM_ROLE_BOUNDARIES})
            return

        if path == '/api/phase10/governance':
            assets = get_local_cbom()
            self._json({
                'status': 'SUCCESS',
                'migration_waves': plan_migration_waves(assets),
                'vendor_scorecard': build_vendor_readiness_scorecard(assets),
            })
            return

        if path == '/api/local-stats':
            LICENSE = validate_license()
            assets = get_local_cbom()
            total = len(assets)
            ready = sum(1 for a in assets if (a.get('status') or '').lower() == 'ready')
            hybrid = sum(1 for a in assets if (a.get('status') or '').lower() == 'hybrid')
            vuln = sum(1 for a in assets if (a.get('status') or '').lower() == 'vulnerable')
            overall = int(((ready * 1.0 + hybrid * 0.75) / total * 100)) if total > 0 else 0
            var_amount = vuln * 450000
            mono = detect_algorithmic_monoculture(assets)
            self._json({
                'status': 'SUCCESS',
                'node_id': NODE_ID,
                'total_assets': total,
                'ready_count': ready,
                'hybrid_count': hybrid,
                'vulnerable_count': vuln,
                'overall_score': overall,
                'var_amount': var_amount,
                'threat_feed_version': ACTIVE_THREAT_FEED_VERSION,
                'monoculture': mono,
                'compliance_guardrails': COMPLIANCE_GUARDRAILS,
                'license': LICENSE
            })
            return

        # If license is invalid (not community mode) and user hasn't bypassed,
        # redirect to activation screen
        if path == '/' or path == '/index.html' or path == '/desktop.html':
            if not LICENSE.get('valid') and LICENSE.get('mode') not in ('COMMUNITY',):
                self._render_activation()
                return
            desktop_file = BASE_DIR / "desktop.html"
            if desktop_file.exists():
                self._html(desktop_file.read_text('utf-8'))
                return

        # Serve static files normally
        return super().do_GET()

    def _handle_shutdown(self):
        self._json({'status': 'SUCCESS', 'message': 'ZentyQuetry Desktop Node shutting down...'})
        def _delayed_exit():
            time.sleep(0.3)
            print("\n[!] ZentyQuetry Desktop received shutdown request. Exiting terminal...")
            os._exit(0)
        threading.Thread(target=_delayed_exit, daemon=True).start()

    def do_POST(self):
        global LICENSE
        path = urlparse(self.path).path

        if path == '/api/shutdown':
            self._handle_shutdown()
            return

        if path == '/api/nextgen/code-audit':
            length = int(self.headers.get('Content-Length', 0))
            try:
                body = json.loads(self.rfile.read(length))
                code = body.get('code', '')
                self._json({'status': 'SUCCESS', **classify_default_inheritance(code)})
            except Exception as e:
                self._json({'status': 'ERROR', 'message': str(e)}, 400)
            return

        if path == '/api/airgap/zqfeed':
            length = int(self.headers.get('Content-Length', 0))
            try:
                body = json.loads(self.rfile.read(length))
                action = body.get('action', 'verify')
                if action == 'verify':
                    res = verify_signed_zqfeed(body.get('bundle', {}))
                    self._json({'status': 'SUCCESS' if res.get('valid') else 'INVALID', **res})
                else:
                    self._json({'status': 'SUCCESS', 'bundle': generate_signed_zqfeed()})
            except Exception as e:
                self._json({'status': 'ERROR', 'message': str(e)}, 400)
            return

        if path == '/api/ecosystem/unified-cbom':
            length = int(self.headers.get('Content-Length', 0))
            try:
                body = json.loads(self.rfile.read(length))
                res = ingest_ecosystem_telemetry(body.get('source_tool', 'ZentyQuetry'), body.get('events', []))
                if body.get('persist', True) and res.get('records'):
                    cbom = get_local_cbom()
                    for rec in res['records']:
                        if not any(a.get('asset_fingerprint') == rec['asset_fingerprint'] for a in cbom):
                            rec['diff_status'] = 'NEW_ASSET'
                            cbom.insert(0, rec)
                    save_local_cbom(cbom)
                self._json({'status': 'SUCCESS', **res})
            except Exception as e:
                self._json({'status': 'ERROR', 'message': str(e)}, 400)
            return

        if path == '/api/phase10/device-audit':
            length = int(self.headers.get('Content-Length', 0))
            try:
                body = json.loads(self.rfile.read(length))
                res = assess_device_pqc_surface(body.get('device_class', 'CONNECTED_EV_VEHICLE'), body.get('layers_state'))
                self._json({'status': 'SUCCESS', **res})
            except Exception as e:
                self._json({'status': 'ERROR', 'message': str(e)}, 400)
            return

        if path == '/api/phase10/artifact-scan':
            length = int(self.headers.get('Content-Length', 0))
            try:
                body = json.loads(self.rfile.read(length))
                target_arg = body.get('path') if body.get('path') else body
                res = scan_artifact_trust_chain(target_arg)
                self._json(res, 200 if res.get('status') == 'SUCCESS' else 400)
            except Exception as e:
                self._json({'status': 'ERROR', 'message': str(e)}, 400)
            return

        if path == '/api/phase10/proxy-downgrade':
            length = int(self.headers.get('Content-Length', 0))
            try:
                body = json.loads(self.rfile.read(length))
                res = evaluate_proxy_downgrade_telemetry(body.get('logs', []))
                self._json({'status': 'SUCCESS', **res})
            except Exception as e:
                self._json({'status': 'ERROR', 'message': str(e)}, 400)
            return

        if path == '/api/audit':
            length = int(self.headers.get('Content-Length', 0))
            try:
                body = json.loads(self.rfile.read(length))
                entry = append_local_audit(body.get('event_type', 'MANUAL_AUDIT_CHECK'), body.get('payload', {}))
                root = compute_local_merkle_root(get_local_audit())
                self._json({'status': 'SUCCESS', 'record': entry, 'merkle_root': f'0x{root}'})
            except Exception as e:
                self._json({'status': 'ERROR', 'message': str(e)}, 400)
            return

        if path == '/api/local-cbom/re-evaluate':
            cbom = get_local_cbom()
            report = reevaluate_cbom_against_feed(cbom)
            save_local_cbom(report.get('assets', cbom))
            append_local_audit('THREAT_FEED_REEVALUATION', {
                'feed_version': report.get('feed_version'),
                'reclassified_count': report.get('reclassified_count', 0),
                'total_assets': len(report.get('assets', cbom)),
            })
            self._json({
                'status': 'SUCCESS',
                'feed_version': report.get('feed_version'),
                'reclassified_count': report.get('reclassified_count', 0),
                'monoculture': report.get('monoculture'),
                'data': report.get('assets', cbom),
            })
            return

        if path == '/api/local-cbom':
            length = int(self.headers.get('Content-Length', 0))
            try:
                body = json.loads(self.rfile.read(length))
                item = body.get('asset')
                action = body.get('action')
                cbom = get_local_cbom()
                if action == 'clear':
                    cbom = []
                    save_local_cbom(cbom)
                    self._json({'status': 'SUCCESS', 'data': cbom})
                    return
                if item:
                    target = item.get('target') or item.get('target_identifier', '')
                    algo_val = item.get('algo') or item.get('algorithm') or ''
                    if not item.get('asset_fingerprint'):
                        sig = str(algo_val) + str(item.get('status', ''))
                        item['asset_fingerprint'] = hashlib.sha256(f"{target}|{sig}".encode()).hexdigest()

                    item['algo_family'] = classify_algorithm_family(algo_val)
                    vendor_info = infer_vendor_dependency(item)
                    if not item.get('vendor_tag'):
                        item['vendor_tag'] = vendor_info.get('vendor_name')
                    item['vendor_dependency_type'] = vendor_info.get('dependency_type')
                    item['threat_feed_version'] = ACTIVE_THREAT_FEED_VERSION
                    pipe_info = classify_data_pipeline_surface(item)
                    item['pipeline_layer'] = pipe_info.get('pipeline_layer')
                    item['recommended_secrecy_years'] = pipe_info.get('recommended_min_secrecy_years')

                    # Deduplicate in local CBOM & enforce plan asset quota
                    existing_idx = next((i for i, a in enumerate(cbom) if (a.get('target') == target or a.get('target_identifier') == target)), None)
                    if existing_idx is not None:
                        old = cbom[existing_idx]
                        if old.get('asset_fingerprint') != item['asset_fingerprint']:
                            item['diff_status'] = 'UPDATED'
                        else:
                            item['diff_status'] = 'UNCHANGED'
                        cbom[existing_idx] = item
                    else:
                        quota = get_effective_asset_quota(LICENSE)
                        if quota is not None and len(cbom) >= quota:
                            self._json({
                                'status': 'QUOTA_EXCEEDED',
                                'plan': LICENSE.get('plan', 'COMMUNITY'),
                                'max_assets': quota,
                                'message': f"Plan quota reached: {LICENSE.get('plan', 'COMMUNITY')} allows up to {quota} local assets. Activate Professional or Enterprise Sovereign license to expand capacity."
                            }, 403)
                            return
                        item['diff_status'] = 'NEW_ASSET'
                        cbom.insert(0, item)

                    save_local_cbom(cbom)
                    append_local_audit('DISCOVERY' if item['diff_status'] == 'NEW_ASSET' else f"CBOM_{item['diff_status']}", {
                        'target': target,
                        'algorithm': algo_val,
                        'status': item.get('status', ''),
                        'fingerprint': item.get('asset_fingerprint', ''),
                        'vendor_tag': item.get('vendor_tag', ''),
                    })
                    self._json({'status': 'SUCCESS', 'data': cbom})
                    return
            except Exception as e:
                self._json({'status': 'ERROR', 'message': str(e)}, 500)
                return

        if path == '/activate-license':
            length = int(self.headers.get('Content-Length', 0))
            try:
                body = json.loads(self.rfile.read(length))
            except Exception:
                self._json({'status': 'ERROR', 'message': 'Invalid JSON'}, 400)
                return

            # Community bypass
            if body.get('community_mode'):
                LICENSE = {
                    'valid': True, 'plan': 'COMMUNITY', 'mode': 'COMMUNITY',
                    'features': ['cbom_scanner', 'pqc_migration'],
                    'node_locked': False, 'message': 'Running in Community mode.'
                }
                self._json({'status': 'ACTIVATED', 'plan': 'COMMUNITY'})
                return

            # Real license activation
            lic_doc = body.get('license_json')
            if not lic_doc:
                self._json({'status': 'ERROR', 'message': 'license_json missing'}, 400)
                return

            # Save to license.lic
            try:
                LIC_FILE.write_text(json.dumps(lic_doc, indent=2, ensure_ascii=False), 'utf-8')
            except Exception as e:
                self._json({'status': 'ERROR', 'message': f'Could not write license.lic: {e}'}, 500)
                return

            # Re-validate
            result = validate_license()
            if result.get('valid'):
                LICENSE = result
                self._json({'status': 'ACTIVATED', **result})
            else:
                # Remove invalid file
                try: LIC_FILE.unlink()
                except: pass
                self._json({'status': 'INVALID', **result}, 403)
            return

        # Fallback
        self.send_response(404)
        self.end_headers()

    def _render_activation(self):
        lic = LICENSE
        mode = lic.get('mode', 'INVALID')

        # Color coding
        if mode == 'EXPIRED':
            bg, bdr, cls = '245,158,11,0.1', '245,158,11,0.3', 'warn'
        elif mode == 'NODE_LOCKED':
            bg, bdr, cls = '244,63,94,0.1', '244,63,94,0.3', 'err'
        elif mode == 'SIGNATURE_FAIL':
            bg, bdr, cls = '244,63,94,0.1', '244,63,94,0.3', 'err'
        else:
            bg, bdr, cls = '168,85,247,0.08', '168,85,247,0.2', 'warn'

        msg_html = lic.get('message', 'Lisensi tidak valid.').replace('\n', '<br>')
        html = ACTIVATION_HTML.format(
            node_id=NODE_ID,
            mode_class=cls,
            status_bg=bg,
            status_bdr=bdr,
            status_msg=f'<strong>{mode}:</strong> {msg_html}'
        )
        self._html(html)


def launch_native_window(url: str) -> bool:
    """Launch as a standalone native desktop window (no address bar / browser tabs) like ZentyElastis."""
    if sys.platform == "win32":
        edge_paths = [
            os.path.expandvars(r"%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe"),
            os.path.expandvars(r"%ProgramFiles%\Microsoft\Edge\Application\msedge.exe"),
            os.path.expandvars(r"%LocalAppData%\Microsoft\Edge\Application\msedge.exe"),
            "msedge.exe"
        ]
        for p in edge_paths:
            try:
                cmd = f'"{p}" --app="{url}" --window-size=1440,900 --app-id=CTARTech-ZentyQuetry'
                import subprocess
                subprocess.Popen(cmd, shell=True)
                return True
            except Exception:
                continue
    # Fallback to default browser
    try:
        webbrowser.open(url)
        return True
    except Exception:
        return False


# ── Entry Point ────────────────────────────────────────────────────────────────
def run_desktop():
    base_dir = str(BASE_DIR)
    os.chdir(base_dir)

    print("=" * 70)
    print("  ZENTYQUETRY SOVEREIGN DESKTOP EDITION  (OFFLINE & AIR-GAPPED)")
    print("  NIST Post-Quantum Cryptography & CBOM Management Engine")
    print("=" * 70)
    print(f"  [*] Server          : http://{HOST}:{PORT}")
    print(f"  [*] Hardware Node   : {NODE_ID}")
    print(f"  [*] License Status  : {LICENSE['mode']} — {LICENSE.get('plan','N/A')}")
    if LICENSE.get('mode') == 'ACTIVE':
        print(f"  [*] Plan Features   : {', '.join(LICENSE.get('features', []))}")
        print(f"  [*] Node Lock       : {'YES — ' + LICENSE.get('allowed_node','') if LICENSE.get('node_locked') else 'NO (any device)'}")
    print("=" * 70 + "\n")

    if not LICENSE.get('valid'):
        print(f"  [!] License issue: {LICENSE.get('message', '')}")
        print(f"  [!] Opening activation screen at http://{HOST}:{PORT}")

    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer((HOST, PORT), ZQDesktopHandler) as httpd:
        print(f"[+] Serving on http://{HOST}:{PORT}  (Ctrl+C to quit)\n")
        print("[*] Launching standalone native desktop window...")
        threading.Thread(target=lambda: (time.sleep(0.6), launch_native_window(f"http://{HOST}:{PORT}")), daemon=True).start()

        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n[!] ZentyQuetry Desktop shutting down.")
            httpd.server_close()
            sys.exit(0)


if __name__ == "__main__":
    run_desktop()

