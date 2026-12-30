# ZentyQuetry™ Enterprise PQC Platform
**Post-Quantum Cryptography (PQC), CBOM Deep Discovery & Cryptographic Agility Migration Platform**

[![Status](https://img.shields.io/badge/Release-V.2.4%20ENTERPRISE-10b981?style=flat&logo=shield)](https://github.com/camanit/ZentyQuetry)
[![PQC Standards](https://img.shields.io/badge/NIST-FIPS%20203%20%7C%20204%20%7C%20205-purple?style=flat)](https://csrc.nist.gov/publications/detail/fips/203/final)
[![FIPS Kepatuhan](https://img.shields.io/badge/Compliance-FIPS%20140--3%20Hybrid-06b6d4?style=flat)]()
[![Hardware Lock](https://img.shields.io/badge/Air--Gap-Hardware%20Node%20Binding-f59e0b?style=flat)]()

ZentyQuetry™ adalah platform enterprise terpadu untuk memantau, memetakan, menganalisis, dan memigrasikan inventaris kriptografi organisasi guna menghadapi ancaman komputasi kuantum (*Store-Now-Decrypt-Later / SNDL* & Q-Day) maupun kriptanalisis berbantuan AI (*AI-Day*). Platform ini mendukung penerapan hybrid standar NIST (FIPS 203 ML-KEM-768, FIPS 204 ML-DSA-65, FIPS 205 SLH-DSA) dengan nol downtime melalui arsitektur multi-cloud maupun luring (*100% Sovereign Air-Gap*).

---

## 🧪 Pre-Release `v2.5.0-rfc.5` — Fase 17–21 (`RFC / EXPERIMENTAL`)
> **Production Stable tetap `v2.4.0`**. Paket pratinjau `v2.5.0-rfc.5` menyertakan pratinjau **Fase 17–21 (`RFC / EXPERIMENTAL`)** yang terpisah dari status kepatuhan produksi:
* **Kontrak `ZentyGlobal v2-rfc17`, Enclave & Maritime Subsea (Fase 17)**: Validasi `LAB_BENCHMARK` vs. `COMPLIANCE_ATTESTATION`, RKL Clearing, enclave `payment_atm_enclave` / `cellular_sim_enclave`, dan `maritime_subsea` di UI `#phase17-rfc-card`, `/api/v6/phase17/rfc`, dan CLI `rfc17`.
* **Dual-Horizon (`Y_conf` vs. `Ya`) & RFC 4998 ERS (Fase 18)**: Pemisahan risiko kerahasiaan vs. keabsahan jangka panjang arsip (`ERS_PRESERVE` vs. `RE_SIGN`) dengan `ArchiveTimeStampChain` `SLH-DSA` di UI `#phase18-19-rfc-card`, `/api/v6/phase18/evidence`, dan CLI `phase18`.
* **Deterministic AI Gate & DPO Assurance Brief (Fase 19)**: Validator deterministik (`AI_SUGGESTION_UNVERIFIED` -> `DETERMINISTICALLY_VERIFIED`), otomasi retensi UU PDP + *Redaction Tombstone*, dan ekspor brief non-teknis via `/api/v6/phase19/assurance` dan CLI `phase19`.
* **Execution Assurance Gate & Fail-Closed Circuit Breaker (Fase 20)**: Pemisahan verifikasi PQC dari izin eksekusi (`v2-rfc20`), *Action-Bound Capability* sekali pakai (`<= 120s`), persistensi SQLite anti-replay (`state_db_path`), verifikasi tantangan-respons **Ed25519 witness + monotonic counter**, **8-Vector Negative Suite** (termasuk *Silent-Green Upstream Compromise*), *Agentic Blast-Radius Circuit Breaker*, *Hardware Witness* (`ZentyRaspy`/FIDO2), mode *fail-closed*, dan rekonsiliasi *bypass* (`ancaman.id` + `ZentyTeamsCore WORM`) via `/api/v6/phase20/execution-gate`, CLI `phase20`, dan `#phase20-rfc-card`.
* **Failure-Mode-Aware PQC & 10-Sector Chaos Matrix (`RFC-PQC-REL` / Fase 21)**: Gate rotasi berbasis FMEA RPN, degradasi link & MTBF/MTTR (`v2-rfc21`), epoch monotonik *clock skew*, degradasi otonomi AI, pemisahan `FAIL_CLOSED` kripto vs. `DETERMINISTIC_FAIL_SAFE`/`LIMP_HOME` fisik, serta 4 kategori taksonomi kegagalan lintas 10 sektor + `ZentyRaspy` via `/api/v6/phase21/reliability`, CLI `phase21`, dan `#phase21-rfc-card`.

---

## ✨ Pembaruan Terbaru V2.4.0 (Fase 11–16)
* **Universal Crypto Sidecar & Multi-Language Thin Plugin SDK (Fase 16)**: Endpoint OpenAPI 3.1.0 lokal (`http://127.0.0.1:9527/api/v1/plugin/{policy,sign,verify,wrap-key,unwrap-key}`), scoped `X-ZQ-Plugin-Token`, proteksi `Host`/`Origin` anti-CSRF, format envelope seragam `zq.env.aes256gcm.v1` + auto-`rewrap_envelope` untuk **.NET / ASP.NET Core**, **PHP / Laravel / WordPress**, **Node.js / Next.js**, **Python**, & **Go**, serta CLI `sentinelops.py plugin`.
* **V6 Orchestrator & Air-Gap Sync (Fase 11–12)**: Kebijakan per zona (`dmz_edge`, `internal_core`, `airgapped_ot_iot`, `ai_data_pipeline`), `drift_sentinel` R1–R6, sinkronisasi `.zqfeed` & delta Ed25519 anti-replay, active `X25519MLKEM768` probe, passive ClientHello sniffer, IaC scanner, & Vendor PQC Readiness Index.
* **Assurance & Post-2026 Horizon (Fase 13–14)**: `Crypto Maturity Score` (Anti-Monokultur A+ Gate & Edge vs. Internal mTLS Split), What-If Sandbox (`AI-Day Shock`, `ECDSA P-256 CA Distrust Mar 2027`, `Sovereign 30-Year`), Service Mesh MTU Auditor, PQC Library CVE Guard, Multi-Jurisdiction Overlay, Control-Plane/OIDC/DNSSEC, & MTC Readiness.
* **Operational Resilience, Confidence & DR Failover Parity (Fase 15)**:
  * Klasifikasi *Confidence Level* (`HIGH` / `MEDIUM` / `LOW`), coverage transparan (`unverified_coverage`), serta penanda `DROP_IN_CONFIG_ROTATION` vs. `API_CODE_REFACTOR`.
  * Pengecekan paritas **Primary vs. DR / Air-Gapped Node** (`local_dr_parity.json` / CLI `sentinelops dr-parity`) & *Partner Gateway Cutover Preflight*.
  * Catatan bukti uji failover (`local_failover_evidence.json`) tersanitasi (`ZERO_CREDENTIAL_LEAK_V1`), konsistensi `PASSED <-> RESOLVED`, rantai audit SHA-256 lokal/Neon Merkle, dan kalkulasi penalti DR/Failover di `Crypto Maturity Score`.

---

## 🏛️ 15 Modul Operasional Enterprise

| No | Modul Platform | Kategori | Deskripsi Fungsional |
|:---|:---|:---:|:---|
| 1 | **Overview & Posture Health** | Core | Dasbor eksekutif postur kriptografi real-time, skor kesiapan PQC, dan rasio aset rentan. |
| 2 | **CBOM & Discovery Engine** | Core | Inventarisasi CBOM otomatis, pemindaian Shadow Crypto, keystore usang, dan deduplikasi deterministik SHA-256. |
| 3 | **PQC Code Playbooks** | Core | Generator refactoring kode hibrida otomatis untuk Java, Go, Python, Node.js, dan Rust. |
| 4 | **Crypto Agility Benchmark** | ⭐ PRO | Pengujian stress-test latensi dan enkapsulasi algoritma NIST FIPS 203 vs RSA/ECC. |
| 5 | **Quantum CA & PKI Bridge** | 👑 ENT | Penerbitan sertifikat digital X.509 hybrid kuantum (ML-KEM/ML-DSA) terintegrasi ACME. |
| 6 | **ZentyTunnel (PQC VPN)** | 👑 ENT | Terowongan Zero-Trust Network Access (ZTNA) berbasis WireGuard dan IPsec quantum-safe. |
| 7 | **CI/CD Shift-Left Gatekeeper** | ⭐ PRO | Pipeline blocker otomatis untuk mendeteksi hardcoded legacy cipher suites pada merge request git. |
| 8 | **Zero-Code PQC Reverse Proxy** | ⭐ PRO | Sidecar ingress proxy (Envoy & Nginx) terminasi TLS kuantum tanpa modifikasi backend. |
| 9 | **Recurring Cron & Cert Drift** | ⭐ PRO | Pemantauan kontinyu masa kedaluwarsa sertifikat (&lt;30 hari) dan alert peringatan downgrade cipher. |
| 10 | **AI Mosca Threat Modeling** | Core | Evaluasi risiko SNDL matematis Teorema Mosca ($Y + X > Z$) dan proyeksi timeline Q-Day. |
| 11 | **Global Regulatory Compliance** | ⭐ PRO | Pemetaan kepatuhan audit regulasi global: FIPS 140-3, BSI TR-02102, CNSA 2.0, UU PDP & OJK. |
| 12 | **Merkle Audit & Ecosystem** | 👑 ENT | Jejak audit kriptografi tamper-proof berbasis rantai Merkle terhubung ke ekosistem Zenty. |
| 13 | **Executive Reports & Analytics** | ⭐ PRO | Generator laporan audit formal untuk CISO, regulator, dan auditor eksternal (PDF & JSON). |
| 14 | **SentinelOps Autonomous Daemon** | 👑 ENT | Agen orkestrasi pemindaian background dan remediasi hibrida (Dry-run, Canary, Instant Rollback). |
| 15 | **Subscription & Sovereign Licensing** | Core | Manajemen kuota tenant, hardware node binding, dan verifikasi lisensi offline air-gapped. |

---

## 📊 Matriks Perbandingan Paket Lisensi

| Fitur & Kapabilitas Teknis | 🌱 Community (Free) | ⭐ Professional (Pro) | 👑 Enterprise Sovereign (Tertinggi) |
|:---|:---:|:---:|:---:|
| **Tujuan Penggunaan** | Riset & Eksplorasi Dasar | DevSecOps & Tim Engineering | Bank, BUMN, Militer & Sovereign Air-Gap |
| **Model Distribusi** | Web Cloud / Desktop Demo | Workstation & Pipeline CI/CD | **100% Offline Air-Gap Hardware Locked** |
| **Kapasitas Aset & Node** | Maks. 25 Aset (1 Node) | Hingga 500 Aset (16 Nodes) | **Unlimited Local Assets & Multi-Node Cluster** |
| **CBOM Discovery & Deduplikasi** | ✅ Standar | ✅ Penuh (Shadow Crypto & Modes) | ✅ Penuh (Deduplikasi Deterministik SHA-256) |
| **PQC Code Playbooks Refactoring** | ✅ Snippet Contoh | ✅ Full Refactoring Engine | ✅ Full Multi-Language Hybrid Engine |
| **AI Mosca Risk (SNDL Exposure)** | ✅ Mode Standar | ✅ Telemetri & Horizon Dinamis | ✅ Prediktif Threat Modeling Lanjutan |
| **Crypto Agility Benchmark** | 🔒 Terkunci | ✅ **Terbuka Penuh** | ✅ **Terbuka Penuh** |
| **CI/CD Shift-Left Gatekeeper** | 🔒 Terkunci | ✅ **Terbuka Penuh** | ✅ **Terbuka Penuh** |
| **Zero-Code PQC Reverse Proxy** | 🔒 Terkunci | ✅ **Terbuka Penuh** | ✅ **Terbuka Penuh** |
| **Recurring Cron & Drift Detection** | 🔒 Terkunci | ✅ **Terbuka Penuh (&lt;30 Hari)** | ✅ **Terbuka Penuh (&lt;30 Hari)** |
| **Global Compliance & Reports Export** | 🔒 Terkunci | ✅ **Terbuka Penuh** | ✅ **Terbuka Penuh** |
| **Quantum CA & PKI Bridge** | 🔒 Terkunci | 🔒 Terkunci *(Butuh Enterprise)* | 🛡️ **Eksklusif Enterprise (FIPS 203/204)** |
| **ZentyTunnel PQC VPN** | 🔒 Terkunci | 🔒 Terkunci *(Butuh Enterprise)* | 🛡️ **Eksklusif Enterprise (Zero-Trust)** |
| **Merkle Audit & Ecosystem Ledger** | 🔒 Terkunci | 🔒 Terkunci *(Butuh Enterprise)* | 🛡️ **Eksklusif Enterprise (Tamper-Proof)** |
| **SentinelOps Multi-Core Remediation** | 🔒 Terkunci | 🔒 Terkunci *(Butuh Enterprise)* | 🛡️ **Eksklusif Enterprise (Canary & Rollback)** |

---

## 🔄 Panduan Upgrade Versi Aplikasi (Zero-Downtime)

Saat rilis versi baru diterbitkan (misalnya ke `v2.4.0`), Anda dapat memperbarui aplikasi tanpa khawatir kehilangan konfigurasi maupun lisensi aktif:

### Metode 1: Distribusi Biner Mandiri (`ZentyQuetry.exe`)
1. Unduh arsip rilis terbaru `ZentyQuetry-v2.4.0-windows-x64.zip` dari [GitHub Releases](https://github.com/camanit/ZentyQuetry-Dist/releases/tag/v2.4.0).
2. Tutup aplikasi yang sedang berjalan (`stop-zentyquetry.bat` atau tutup jendela aplikasi).
3. Ekstrak dan timpa berkas `ZentyQuetry.exe` ke direktori instalasi Anda (UI, aset visual, dan public key verifikasi sudah tertanam aman di dalam biner tunggal `ZentyQuetry.exe`).
4. **PENTING**: Berkas `license.lic` yang sudah ada **TIDAK PERLU DIUBAH ATAU DIHAPUS**.
5. Jalankan kembali `ZentyQuetry.exe` atau `start-zentyquetry.bat`. Sistem akan langsung berjalan pada versi baru dengan paket lisensi tetap aktif secara otomatis!

---

## 🔑 Panduan Aktivasi Lisensi Luring (Air-Gap)

ZentyQuetry menggunakan kriptografi asimetris **Ed25519** untuk memverifikasi berkas lisensi digital secara luring terhadap kunci publik resmi yang tertanam di dalam `ZentyQuetry.exe`. Lisensi ini mengunci hak akses ke perangkat keras fisik (*Hardware Node-Locking*) guna mencegah duplikasi ilegal pada data center tertutup (*air-gapped*).

### Langkah 1: Periksa Hardware Node ID Mesin Target
1. Jalankan `ZentyQuetry.exe` atau `start-zentyquetry.bat`.
2. Buka tab **Subscription & License** (atau lihat di status bar atas).
3. Salin kode Node ID perangkat Anda, contoh:
   ```text
   ZQ-NODE-5161-202A-F79C-05C7
   ```

### Langkah 2: Minta & Tempatkan Berkas Lisensi Resmi (`license.lic`)
1. Kirim **Nama Organisasi**, **Email PIC**, **Tier Lisensi** (`Professional` atau `Enterprise Sovereign`), dan **Hardware Node ID** Anda kepada administrator/penerbit lisensi CTARTech resmi.
2. Setelah menerima berkas `license.lic` yang ditandatangani Ed25519, letakkan berkas tersebut di folder yang sama dengan `ZentyQuetry.exe`.

### Langkah 3: Verifikasi Instan (Offline)
1. Pastikan berkas `license.lic` berada di direktori root aplikasi ZentyQuetry.
2. Buka atau muat ulang (*refresh*) aplikasi desktop ZentyQuetry.
3. Engine verifikasi internal `ZentyQuetry.exe` secara otomatis memvalidasi tanda tangan kriptografi Ed25519 dan mengaktifkan seluruh modul berlisensi **tanpa perlu koneksi internet**.

---

## 💻 Menjalankan Aplikasi Desktop Mandiri (Windows)
Double-click `ZentyQuetry.exe` atau jalankan via terminal:
```cmd
start-zentyquetry.bat
```
Aplikasi akan membuka jendela *Chromium App Mode* mandiri pada port lokal `http://127.0.0.1:9527`. Untuk menghentikan daemon lokal, jalankan `stop-zentyquetry.bat`.

---

## 🧩 Integrasi Aplikasi Lain (Sidecar OpenAPI & Thin Plugin SDK)
Aplikasi lain di mesin yang sama (**ASP.NET Core/.NET**, **Laravel/WordPress**, **Next.js Server**, **Python**, **Go**) dapat memanggil kontrak lokal `http://127.0.0.1:9527/api/v1/plugin` (`/policy`, `/sign`, `/verify`, `/wrap-key`, `/unwrap-key`, serta spesifikasi `GET /api/v1/plugin/openapi.yaml`). Lihat SDK lengkap di [camanit/ZentyQuetry `sdk/`](https://github.com/camanit/ZentyQuetry/tree/main/sdk).

* **Aturan 1 — Token Khusus Sisi Server:** Jangan pernah meletakkan `X-ZQ-Plugin-Token` di browser/Client Component Next.js atau skrip publik WordPress—panggil hanya dari *Server Actions*, *Route Handlers*, *Service Provider*, `mu-plugin`, atau backend DI service (.NET).
* **Aturan 2 — Topologi Daemon:** Gunakan `http://127.0.0.1:9527/api/v1/plugin` bila satu mesin dengan `ZentyQuetry.exe`; untuk server terpisah wajib lewat jaringan privat / **ZentyTunnel mTLS** dan dilarang membuka port kriptografi mentah ke internet publik.

---

## 🛡️ Standar Kepatuhan & Regulasi yang Didukung
* **NIST FIPS 203**: Module-Lattice-Based Key-Encapsulation Mechanism Standard (ML-KEM-768 / ML-KEM-1024).
* **NIST FIPS 204**: Module-Lattice-Based Digital Signature Standard (ML-DSA-65).
* **NIST FIPS 205**: Stateless Hash-Based Digital Signature Standard (SLH-DSA).
* **NIST FIPS 140-3**: Cryptographic Security Requirements for Cryptographic Modules.
* **BSI TR-02102 & CNSA 2.0**: Panduan transisi agilitas kriptografi kuantum pemerintah Jerman dan Amerika Serikat.
* **Regulasi Nasional (Indonesia)**: Kepatuhan pelindungan data kriptografis sesuai amanat UU No. 27 Tahun 2022 (UU PDP) dan Surat Edaran Keamanan Siber OJK.

---

&copy; 2026 ZentyQuetry™. Bagian dari ekosistem riset keamanan siber kuantum ctar.tech.
Hak Cipta Dilindungi Undang-Undang.
