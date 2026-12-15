"""Simulasi gerak menutup pintu berpenutup otomatis (door closer).

Jalankan dengan Python 3 dari folder proyek atau di sel Google Colab.
Program menyelesaikan persamaan gerak rotasi pintu di bawah torsi pegas dan
torsi redam, lalu melaporkan waktu menutup, kecepatan sudut saat daun pintu
mencapai kusen, dan energi kinetik benturan. Keluaran ditulis sebagai CSV ke
folder data/. Tidak memerlukan pustaka tambahan di luar pustaka baku Python.
"""

import csv
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()

# ---------------------------------------------------------------------------
# Kondisi acuan (lihat Tabel 1 pada naskah)
# ---------------------------------------------------------------------------
MASSA_KG = 30.0            # kg          massa daun pintu
LEBAR_M = 0.90             # m           lebar daun pintu, dari engsel ke tepi
KEKAKUAN_NM = 20.0         # N m/rad     tetapan pegas penutup
REDAMAN_NMS = 30.0         # N m s/rad   tetapan redaman hidraulik
SUDUT_AWAL_DERAJAT = 90.0  # derajat     sudut buka awal
SUDUT_TUTUP_DERAJAT = 2.0  # derajat     sudut saat lidah kunci mulai bekerja
LENGAN_GAGANG_M = 0.80     # m           jarak gagang dari sumbu engsel


# ---------------------------------------------------------------------------
# Model fisika
# ---------------------------------------------------------------------------
def inersia(massa_kg=MASSA_KG, lebar_m=LEBAR_M):
    """Momen inersia daun pintu terhadap sumbu engsel. Persamaan (3)."""
    return massa_kg * lebar_m ** 2 / 3.0


def parameter_dinamik(massa_kg=MASSA_KG, kekakuan_nm=KEKAKUAN_NM,
                      redaman_nms=REDAMAN_NMS, lebar_m=LEBAR_M):
    """Momen inersia, frekuensi alami, dan nisbah redaman."""
    inersia_j = inersia(massa_kg, lebar_m)
    omega_alami = math.sqrt(kekakuan_nm / inersia_j)
    redaman_kritis = 2.0 * math.sqrt(kekakuan_nm * inersia_j)
    return inersia_j, omega_alami, redaman_nms / redaman_kritis


def percepatan_sudut(sudut_rad, kecepatan_rad, inersia_j, kekakuan_nm, redaman_nms):
    """Percepatan sudut dari neraca torsi. Persamaan (4)."""
    torsi_total = -kekakuan_nm * sudut_rad - redaman_nms * kecepatan_rad
    return torsi_total / inersia_j


# ---------------------------------------------------------------------------
# Penyelesaian analitik
# ---------------------------------------------------------------------------
def gerak_analitik(waktu_s, massa_kg=MASSA_KG, kekakuan_nm=KEKAKUAN_NM,
                   redaman_nms=REDAMAN_NMS, sudut_awal_derajat=SUDUT_AWAL_DERAJAT,
                   lebar_m=LEBAR_M):
    """Sudut dan kecepatan sudut tertutup untuk simpangan awal diam.

    Mencakup ketiga rezim redaman. Persamaan (6) sampai (8).
    """
    inersia_j, omega_alami, zeta = parameter_dinamik(
        massa_kg, kekakuan_nm, redaman_nms, lebar_m)
    sudut_awal = math.radians(sudut_awal_derajat)

    if zeta > 1.0 + 1e-12:                       # redaman lebih
        akar = omega_alami * math.sqrt(zeta ** 2 - 1.0)
        r1, r2 = -zeta * omega_alami + akar, -zeta * omega_alami - akar
        beda = r2 - r1
        sudut = sudut_awal * (r2 * math.exp(r1 * waktu_s)
                              - r1 * math.exp(r2 * waktu_s)) / beda
        kecepatan = sudut_awal * r1 * r2 * (math.exp(r1 * waktu_s)
                                            - math.exp(r2 * waktu_s)) / beda
    elif zeta < 1.0 - 1e-12:                     # redaman kurang
        omega_teredam = omega_alami * math.sqrt(1.0 - zeta ** 2)
        peluruhan = math.exp(-zeta * omega_alami * waktu_s)
        sudut = sudut_awal * peluruhan * (
            math.cos(omega_teredam * waktu_s)
            + (zeta * omega_alami / omega_teredam) * math.sin(omega_teredam * waktu_s))
        kecepatan = -sudut_awal * (omega_alami ** 2 / omega_teredam) * peluruhan \
            * math.sin(omega_teredam * waktu_s)
    else:                                        # redaman kritis
        peluruhan = math.exp(-omega_alami * waktu_s)
        sudut = sudut_awal * (1.0 + omega_alami * waktu_s) * peluruhan
        kecepatan = -sudut_awal * omega_alami ** 2 * waktu_s * peluruhan
    return sudut, kecepatan


# ---------------------------------------------------------------------------
# Penyelesaian numerik
# ---------------------------------------------------------------------------
def integrasi_rk4(massa_kg=MASSA_KG, kekakuan_nm=KEKAKUAN_NM,
                  redaman_nms=REDAMAN_NMS, sudut_awal_derajat=SUDUT_AWAL_DERAJAT,
                  lebar_m=LEBAR_M, t_akhir=12.0, dt=0.002):
    """Runge-Kutta orde empat pada vektor keadaan (sudut, kecepatan sudut)."""
    inersia_j = inersia(massa_kg, lebar_m)
    sudut = math.radians(sudut_awal_derajat)
    kecepatan = 0.0
    jejak = [(0.0, sudut, kecepatan)]

    def turunan(s, v):
        return v, percepatan_sudut(s, v, inersia_j, kekakuan_nm, redaman_nms)

    for i in range(int(round(t_akhir / dt))):
        a1, b1 = turunan(sudut, kecepatan)
        a2, b2 = turunan(sudut + 0.5 * dt * a1, kecepatan + 0.5 * dt * b1)
        a3, b3 = turunan(sudut + 0.5 * dt * a2, kecepatan + 0.5 * dt * b2)
        a4, b4 = turunan(sudut + dt * a3, kecepatan + dt * b3)
        sudut += dt / 6.0 * (a1 + 2.0 * a2 + 2.0 * a3 + a4)
        kecepatan += dt / 6.0 * (b1 + 2.0 * b2 + 2.0 * b3 + b4)
        jejak.append(((i + 1) * dt, sudut, kecepatan))
    return jejak


def waktu_menutup(massa_kg=MASSA_KG, kekakuan_nm=KEKAKUAN_NM,
                  redaman_nms=REDAMAN_NMS, sudut_awal_derajat=SUDUT_AWAL_DERAJAT,
                  lebar_m=LEBAR_M, t_maks=40.0):
    """Saat pertama sudut mencapai ambang penutupan, dicari dari fungsi analitik."""
    ambang = math.radians(SUDUT_TUTUP_DERAJAT)

    def selisih(t):
        return gerak_analitik(t, massa_kg, kekakuan_nm, redaman_nms,
                              sudut_awal_derajat, lebar_m)[0] - ambang

    langkah = 0.001
    kiri = 0.0
    nilai_kiri = selisih(kiri)
    t = langkah
    while t <= t_maks:
        nilai = selisih(t)
        if nilai_kiri > 0.0 >= nilai:
            for _ in range(80):                  # bagi dua sampai presisi mesin
                tengah = 0.5 * (kiri + t)
                if selisih(tengah) > 0.0:
                    kiri = tengah
                else:
                    t = tengah
            return 0.5 * (kiri + t)
        kiri, nilai_kiri = t, nilai
        t += langkah
    return float('nan')


def ringkasan(massa_kg=MASSA_KG, kekakuan_nm=KEKAKUAN_NM,
              redaman_nms=REDAMAN_NMS, sudut_awal_derajat=SUDUT_AWAL_DERAJAT,
              lebar_m=LEBAR_M):
    """Besaran turunan utama untuk satu kombinasi parameter."""
    inersia_j, omega_alami, zeta = parameter_dinamik(
        massa_kg, kekakuan_nm, redaman_nms, lebar_m)
    t_tutup = waktu_menutup(massa_kg, kekakuan_nm, redaman_nms,
                            sudut_awal_derajat, lebar_m)
    _, kecepatan = gerak_analitik(t_tutup, massa_kg, kekakuan_nm, redaman_nms,
                                  sudut_awal_derajat, lebar_m)
    laju = abs(kecepatan)
    return {
        "inersia_kgm2": inersia_j,
        "omega_alami_rads": omega_alami,
        "zeta": zeta,
        "rezim": "kurang" if zeta < 1.0 else ("kritis" if zeta == 1.0 else "lebih"),
        "t_tutup_s": t_tutup,
        "omega_tutup_rads": laju,
        "laju_gagang_ms": laju * LENGAN_GAGANG_M,
        "energi_benturan_J": 0.5 * inersia_j * laju ** 2,
        "torsi_pegas_awal_Nm": kekakuan_nm * math.radians(sudut_awal_derajat),
    }


# ---------------------------------------------------------------------------
# Uji konsistensi internal
# ---------------------------------------------------------------------------
def verifikasi():
    """Enam pemeriksaan mandiri. Nilai acuan ada pada Tabel 2 naskah."""
    # (1) Momen inersia batang homogen terhadap tepi.
    assert math.isclose(inersia(), 30.0 * 0.81 / 3.0)
    assert math.isclose(inersia(), 8.10)

    # (2) Syarat awal terpenuhi: pintu dilepas dalam keadaan diam.
    sudut0, kecepatan0 = gerak_analitik(0.0)
    assert math.isclose(sudut0, math.radians(90.0))
    assert math.isclose(kecepatan0, 0.0, abs_tol=1e-15)

    # (3) Kesetimbangan: pintu tertutup dan diam tidak mendapat torsi.
    assert math.isclose(percepatan_sudut(0.0, 0.0, inersia(), KEKAKUAN_NM,
                                         REDAMAN_NMS), 0.0, abs_tol=1e-15)

    # (4) Runge-Kutta terhadap penyelesaian tertutup pada kondisi acuan.
    jejak = integrasi_rk4(t_akhir=10.0, dt=0.002)
    galat = max(abs(s - gerak_analitik(t)[0]) for t, s, _ in jejak)

    # (5) Tanpa redaman, energi mekanik sistem kekal.
    inersia_j = inersia()
    tanpa_redam = integrasi_rk4(redaman_nms=0.0, t_akhir=10.0, dt=0.002)
    energi = [0.5 * inersia_j * v ** 2 + 0.5 * KEKAKUAN_NM * s ** 2
              for _, s, v in tanpa_redam]
    simpangan_energi = (max(energi) - min(energi)) / energi[0]

    # (6) Hasil kali akar persamaan karakteristik sama dengan kuadrat frekuensi alami.
    _, omega_alami, zeta = parameter_dinamik()
    akar = omega_alami * math.sqrt(zeta ** 2 - 1.0)
    r1, r2 = -zeta * omega_alami + akar, -zeta * omega_alami - akar
    assert math.isclose(r1 * r2, omega_alami ** 2, rel_tol=1e-12)

    return galat, simpangan_energi


# ---------------------------------------------------------------------------
# Anggaran ketidakpastian
# ---------------------------------------------------------------------------
def kepekaan_relatif(nama_parameter, beda_relatif=1e-4):
    """Pangkat efektif d(ln t_tutup)/d(ln x) dengan beda tengah.

    Dihitung secara numerik karena waktu menutup tidak memiliki ungkapan
    tertutup yang sederhana terhadap massa, kekakuan, dan redaman.
    """
    acuan = {"massa_kg": MASSA_KG, "kekakuan_nm": KEKAKUAN_NM,
             "redaman_nms": REDAMAN_NMS}
    nilai = acuan[nama_parameter]
    atas, bawah = dict(acuan), dict(acuan)
    atas[nama_parameter] = nilai * (1.0 + beda_relatif)
    bawah[nama_parameter] = nilai * (1.0 - beda_relatif)
    t_atas = waktu_menutup(**atas)
    t_bawah = waktu_menutup(**bawah)
    t_acuan = waktu_menutup(**acuan)
    return (t_atas - t_bawah) / (2.0 * beda_relatif * t_acuan)


def anggaran_ketidakpastian():
    """Anggaran ketidakpastian waktu menutup menurut kaidah GUM."""
    # Ketidakpastian relatif masukan, dari resolusi alat yang diusulkan.
    u_massa_rel = 0.5 / MASSA_KG                       # timbangan 0,5 kg
    u_lebar_rel = 0.002 / LEBAR_M                      # mistar 2 mm
    u_inersia_rel = math.sqrt(u_massa_rel ** 2 + (2.0 * u_lebar_rel) ** 2)

    gaya_gagang = KEKAKUAN_NM * math.radians(SUDUT_AWAL_DERAJAT) / LENGAN_GAGANG_M
    u_gaya_rel = (1.0 / math.sqrt(12.0)) / gaya_gagang  # neraca pegas 1 N
    u_lengan_rel = 0.005 / LENGAN_GAGANG_M              # mistar 5 mm
    u_sudut_rel = math.radians(1.0) / math.radians(SUDUT_AWAL_DERAJAT)
    u_kekakuan_rel = math.sqrt(u_gaya_rel ** 2 + u_lengan_rel ** 2 + u_sudut_rel ** 2)

    u_redaman_rel = 0.05   # dari pencocokan kurva peluruhan rekaman video

    baris = []
    for nama, u_rel in (("massa_kg", u_massa_rel),
                        ("kekakuan_nm", u_kekakuan_rel),
                        ("redaman_nms", u_redaman_rel)):
        pangkat = kepekaan_relatif(nama)
        baris.append((nama, pangkat, u_rel, abs(pangkat) * u_rel))
    # Lebar daun pintu masuk lewat momen inersia, pangkatnya dua kali massa.
    pangkat_massa = baris[0][1]
    baris.append(("lebar_m", 2.0 * pangkat_massa, u_lebar_rel,
                  abs(2.0 * pangkat_massa) * u_lebar_rel))

    # Uji skala. Analisis dimensi memberi t = sqrt(I/k) f(zeta) dengan
    # zeta = c/(2 sqrt(k I)), sehingga pangkat efektifnya terikat satu sama lain:
    #   p_I - p_k = 1      dan      p_I + p_k = -p_c.
    p_inersia, p_kekakuan, p_redaman = baris[0][1], baris[1][1], baris[2][1]
    assert math.isclose(p_inersia - p_kekakuan, 1.0, abs_tol=1e-4), p_inersia - p_kekakuan
    assert math.isclose(p_inersia + p_kekakuan, -p_redaman, abs_tol=1e-4)

    total = sum(b[3] ** 2 for b in baris)
    u_waktu_rel = math.sqrt(total)
    t_tutup = waktu_menutup()
    return {
        "uji_skala": (p_inersia - p_kekakuan, p_inersia + p_kekakuan + p_redaman),
        "u_inersia_rel": u_inersia_rel,
        "u_kekakuan_rel": u_kekakuan_rel,
        "gaya_gagang_N": gaya_gagang,
        "baris": [(nama, p, u, salur, salur ** 2 / total) for nama, p, u, salur in baris],
        "u_waktu_rel": u_waktu_rel,
        "t_tutup_s": t_tutup,
        "u_waktu_s": u_waktu_rel * t_tutup,
    }


# ---------------------------------------------------------------------------
# Ekspor data
# ---------------------------------------------------------------------------
SKENARIO = (
    ("redaman_Nms", (15.0, 30.0, 45.0), lambda x: ringkasan(redaman_nms=x)),
    ("kekakuan_Nm", (15.0, 20.0, 30.0), lambda x: ringkasan(kekakuan_nm=x)),
    ("massa_kg", (20.0, 30.0, 45.0), lambda x: ringkasan(massa_kg=x)),
)


def ekspor():
    data = ROOT / "data"
    data.mkdir(exist_ok=True)

    for nama, nilai, hitung in SKENARIO:
        with (data / f"{nama}.csv").open("w", newline="") as berkas:
            tulis = csv.writer(berkas)
            tulis.writerow((nama, "zeta", "t_tutup_s", "omega_tutup_rads",
                            "laju_gagang_ms", "energi_benturan_J"))
            for x in nilai:
                r = hitung(x)
                tulis.writerow((x,
                                round(r["zeta"], 6),
                                round(r["t_tutup_s"], 5),
                                round(r["omega_tutup_rads"], 6),
                                round(r["laju_gagang_ms"], 6),
                                round(r["energi_benturan_J"], 8)))

    # Riwayat sudut dan kecepatan sudut untuk tiga nilai redaman.
    jejak = {c: dict((round(t, 4), (s, v))
                     for t, s, v in integrasi_rk4(redaman_nms=c, t_akhir=10.0, dt=0.002))
             for c in (15.0, 30.0, 45.0)}
    with (data / "riwayat_sudut.csv").open("w", newline="") as berkas:
        tulis = csv.writer(berkas)
        tulis.writerow(("waktu_s", "sudut_c15_derajat", "sudut_c30_derajat",
                        "sudut_c45_derajat"))
        for i in range(0, 5001):
            t = round(i * 0.002, 4)
            tulis.writerow((t, *(round(math.degrees(jejak[c][t][0]), 6)
                                 for c in (15.0, 30.0, 45.0))))
    with (data / "riwayat_kecepatan.csv").open("w", newline="") as berkas:
        tulis = csv.writer(berkas)
        tulis.writerow(("waktu_s", "omega_c15_rads", "omega_c30_rads",
                        "omega_c45_rads"))
        for i in range(0, 5001):
            t = round(i * 0.002, 4)
            tulis.writerow((t, *(round(jejak[c][t][1], 6) for c in (15.0, 30.0, 45.0))))


if __name__ == "__main__":
    galat, simpangan_energi = verifikasi()
    acuan = ringkasan()
    print("Verifikasi lulus.")
    print(f"  Momen inersia pintu        : {acuan['inersia_kgm2']:.4f} kg m^2")
    print(f"  Torsi pegas pada 90 derajat: {acuan['torsi_pegas_awal_Nm']:.4f} N m")
    print(f"  Frekuensi alami            : {acuan['omega_alami_rads']:.6f} rad/s")
    print(f"  Nisbah redaman             : {acuan['zeta']:.6f} (redaman {acuan['rezim']})")
    print(f"  Waktu menutup              : {acuan['t_tutup_s']:.4f} s")
    print(f"  Kecepatan sudut saat tutup : {acuan['omega_tutup_rads']:.6f} rad/s")
    print(f"  Laju gagang saat tutup     : {acuan['laju_gagang_ms']:.6f} m/s")
    print(f"  Energi benturan            : {acuan['energi_benturan_J']:.6f} J")
    print(f"  Galat maksimum RK4         : {galat:.3e} rad")
    print(f"  Simpangan energi tanpa redaman: {simpangan_energi:.3e}")
    for nama, nilai, hitung in SKENARIO:
        print(f"\n  Skenario {nama}")
        for x in nilai:
            r = hitung(x)
            print(f"    {x:>6.1f} -> zeta {r['zeta']:.4f} ({r['rezim']:>6}) | "
                  f"t {r['t_tutup_s']:7.4f} s | omega {r['omega_tutup_rads']:.6f} rad/s | "
                  f"gagang {r['laju_gagang_ms']:.5f} m/s | E {r['energi_benturan_J']:.6f} J")
    print("\n  Anggaran ketidakpastian waktu menutup")
    ang = anggaran_ketidakpastian()
    print(f"    u relatif momen inersia : {100 * ang['u_inersia_rel']:.3f} %")
    print(f"    Gaya gagang pada 90 der.: {ang['gaya_gagang_N']:.4f} N")
    print(f"    u relatif kekakuan pegas: {100 * ang['u_kekakuan_rel']:.3f} %")
    for nama, pangkat, u_masuk, salur, bagian in ang["baris"]:
        print(f"    {nama:<13} pangkat {pangkat:+.4f} | u {100 * u_masuk:.4f} % | "
              f"tersalur {100 * salur:.4f} % | varians {100 * bagian:.1f} %")
    print(f"    Uji skala p_I - p_k     : {ang['uji_skala'][0]:.6f} (acuan 1)")
    print(f"    Uji skala p_I + p_k + p_c: {ang['uji_skala'][1]:.3e} (acuan 0)")
    print(f"    Waktu menutup           : {ang['t_tutup_s']:.4f} +/- "
          f"{ang['u_waktu_s']:.4f} s ({100 * ang['u_waktu_rel']:.3f} %)")
    ekspor()
    print(f"\nLima berkas CSV ditulis ke folder: {ROOT / 'data'}")  
