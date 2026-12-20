# AntriKlinik - Aplikasi Pengatur Antrean Pasien Berprioritas di Klinik Kampus
# Kelompok 11 - LogicCare | Dasar-Dasar Pemrograman | TI01
#
# Cara menjalankan:  py -m streamlit run app.py

import streamlit as st
from datetime import datetime

# ---------------------------------------------------------------
# DATA DASAR
# ---------------------------------------------------------------
# lama layanan tiap jenis (menit), dipakai buat hitung estimasi
DURASI_LAYANAN = {
    "Pemeriksaan Umum": 10,
    "Konsultasi Dokter Gigi": 20,
    "Cek Tekanan Darah": 5,
    "Surat Keterangan Sehat": 8,
}
KATEGORI = ["Reguler", "Lansia", "Ibu Hamil", "Disabilitas"]
KATEGORI_PRIORITAS = ["Lansia", "Ibu Hamil", "Disabilitas"]


# ---------------------------------------------------------------
# BAGIAN AKMAL: validasi_input() dan hitung_estimasi()
# ---------------------------------------------------------------
def validasi_input(nama, layanan, kategori):
    # cek data yang diisi pasien, hasilnya (True/False, pesan)
    if nama is None or nama.strip() == "":
        return False, "Nama tidak boleh kosong."
    if len(nama.strip()) < 3:
        return False, "Nama minimal 3 huruf."
    if layanan not in DURASI_LAYANAN:
        return False, "Layanan tidak dikenal."
    if kategori not in KATEGORI:
        return False, "Kategori tidak dikenal."
    return True, ""


def hitung_estimasi(jumlah_di_depan, durasi_rata2):
    # estimasi tunggu = jumlah pasien di depan x lama layanan
    return jumlah_di_depan * durasi_rata2


# ---------------------------------------------------------------
# BAGIAN REZA: class Pasien, PasienPrioritas, Antrean
# ---------------------------------------------------------------
class Pasien:
    def __init__(self, nomor, nama, layanan, kategori):
        self.nomor = nomor
        self.nama = nama
        self.layanan = layanan
        self.kategori = kategori
        self.waktu_daftar = datetime.now()
        self.status = "Menunggu"  # Menunggu / Dilayani / Dilewati

    def prioritas(self):
        return 0  # pasien biasa

    def ke_dict(self):
        # dipakai buat nampilin data di tabel
        return {
            "Nomor": self.nomor,
            "Nama": self.nama,
            "Layanan": self.layanan,
            "Kategori": self.kategori,
            "Status": self.status,
            "Daftar": self.waktu_daftar.strftime("%H:%M"),
        }


class PasienPrioritas(Pasien):
    # turunan Pasien (inheritance), bedanya cuma nilai prioritas
    def prioritas(self):
        return 1


class Antrean:
    def __init__(self):
        self.daftar = []   # semua pasien hari ini
        self.counter = 0   # buat nomor urut

    def tambah(self, nama, layanan, kategori):
        self.counter = self.counter + 1
        nomor = "A" + str(self.counter).zfill(3)   # contoh: A001
        if kategori in KATEGORI_PRIORITAS:
            pasien = PasienPrioritas(nomor, nama.strip(), layanan, kategori)
        else:
            pasien = Pasien(nomor, nama.strip(), layanan, kategori)
        self.daftar.append(pasien)
        return pasien

    def menunggu(self):
        # pasien yang masih menunggu: prioritas di depan, lalu yang biasa
        # (di tiap kelompok urutannya sesuai siapa yang daftar duluan)
        prioritas = []
        biasa = []
        for p in self.daftar:
            if p.status == "Menunggu":
                if p.prioritas() == 1:
                    prioritas.append(p)
                else:
                    biasa.append(p)
        return prioritas + biasa

    def posisi(self, nomor):
        # posisi 1 = paling depan, 0 = tidak sedang menunggu
        urutan = 1
        for p in self.menunggu():
            if p.nomor == nomor:
                return urutan
            urutan = urutan + 1
        return 0

    def panggil_berikutnya(self):
        antrean_sekarang = self.menunggu()
        if len(antrean_sekarang) == 0:
            return None
        pasien = antrean_sekarang[0]
        pasien.status = "Dilayani"
        return pasien

    def lewati(self, nomor):
        for p in self.daftar:
            if p.nomor == nomor and p.status == "Menunggu":
                p.status = "Dilewati"
                return True
        return False


# ---------------------------------------------------------------
# BAGIAN DEVINA: rekap_statistik() dan laporan akhir hari
# ---------------------------------------------------------------
def rekap_statistik(antrean):
    # hitung jumlah pasien per layanan dan per status
    per_layanan = {}
    for nama_layanan in DURASI_LAYANAN:
        per_layanan[nama_layanan] = 0
    per_status = {"Menunggu": 0, "Dilayani": 0, "Dilewati": 0}

    for p in antrean.daftar:
        per_layanan[p.layanan] = per_layanan[p.layanan] + 1
        per_status[p.status] = per_status[p.status] + 1

    return {
        "total": len(antrean.daftar),
        "per_layanan": per_layanan,
        "per_status": per_status,
    }


def laporan_akhir_hari(antrean):
    # tabel jumlah pasien: tiap layanan x tiap status, plus baris TOTAL
    hasil = []
    total_menunggu = 0
    total_dilayani = 0
    total_dilewati = 0

    for nama_layanan in DURASI_LAYANAN:
        menunggu = 0
        dilayani = 0
        dilewati = 0
        for p in antrean.daftar:
            if p.layanan == nama_layanan:
                if p.status == "Menunggu":
                    menunggu = menunggu + 1
                elif p.status == "Dilayani":
                    dilayani = dilayani + 1
                else:
                    dilewati = dilewati + 1
        baris = {
            "Layanan": nama_layanan,
            "Menunggu": menunggu,
            "Dilayani": dilayani,
            "Dilewati": dilewati,
            "Total": menunggu + dilayani + dilewati,
        }
        hasil.append(baris)
        total_menunggu = total_menunggu + menunggu
        total_dilayani = total_dilayani + dilayani
        total_dilewati = total_dilewati + dilewati

    baris_total = {
        "Layanan": "TOTAL",
        "Menunggu": total_menunggu,
        "Dilayani": total_dilayani,
        "Dilewati": total_dilewati,
        "Total": total_menunggu + total_dilayani + total_dilewati,
    }
    hasil.append(baris_total)
    return hasil


def laporan_ke_csv(baris):
    # ubah laporan jadi teks CSV supaya bisa diunduh dan dibuka di Excel
    kolom = ["Layanan", "Menunggu", "Dilayani", "Dilewati", "Total"]
    teks = ",".join(kolom) + "\n"
    for b in baris:
        nilai = []
        for k in kolom:
            nilai.append(str(b[k]))
        teks = teks + ",".join(nilai) + "\n"
    return teks


# ---------------------------------------------------------------
# BAGIAN SEFTIA: tampilan Streamlit
# ---------------------------------------------------------------
# CSS singkat buat header berwarna, sisanya pakai komponen bawaan Streamlit
CSS = """
<style>
.header {
    background: linear-gradient(135deg, #0B6A8D, #2E9E6F);
    color: white; padding: 22px; border-radius: 14px; margin-bottom: 16px;
}
.header h1 { color: white; margin: 0; padding: 0; }
.header p { margin: 4px 0 0 0; }
#MainMenu, footer, header { visibility: hidden; }
</style>
"""


def tampilkan_antrean(antrean):
    # tabel pasien yang menunggu, lengkap dengan posisi dan estimasi
    urut = antrean.menunggu()
    if len(urut) == 0:
        st.info("Belum ada pasien yang menunggu.")
        return

    data = []
    posisi = 1
    for p in urut:
        estimasi = hitung_estimasi(posisi - 1, DURASI_LAYANAN[p.layanan])
        if p.prioritas() == 1:
            keterangan = "Prioritas"
        else:
            keterangan = ""
        data.append({
            "Posisi": posisi,
            "Nomor": p.nomor,
            "Nama": p.nama,
            "Layanan": p.layanan,
            "Kategori": p.kategori,
            "Keterangan": keterangan,
            "Estimasi (menit)": estimasi,
        })
        posisi = posisi + 1
    st.dataframe(data, hide_index=True, width="stretch")


def tampilkan_nomor_pasien(antrean, nomor):
    # kartu nomor antrean setelah pasien daftar
    for p in antrean.daftar:
        if p.nomor == nomor:
            posisi = antrean.posisi(nomor)
            with st.container(border=True):
                st.caption("Nomor antrean kamu")
                st.title(p.nomor)
                st.write(p.nama + " - " + p.layanan)
                if posisi == 0:
                    st.info("Status: " + p.status)
                else:
                    estimasi = hitung_estimasi(posisi - 1, DURASI_LAYANAN[p.layanan])
                    kiri, kanan = st.columns(2)
                    kiri.metric("Posisi antrean", posisi)
                    kanan.metric("Estimasi tunggu", str(estimasi) + " menit")


def tampilkan_status_nomor(antrean, nomor):
    # cek posisi dan estimasi dari nomor antrean yang dimasukkan pasien
    nomor = nomor.strip().upper()
    for p in antrean.daftar:
        if p.nomor == nomor:
            posisi = antrean.posisi(nomor)
            if posisi == 0:
                st.info("Nomor " + nomor + " berstatus: " + p.status)
            else:
                estimasi = hitung_estimasi(posisi - 1, DURASI_LAYANAN[p.layanan])
                st.success(
                    "Nomor " + nomor + " (" + p.nama + ") ada di posisi ke-" + str(posisi)
                    + ", estimasi tunggu sekitar " + str(estimasi) + " menit."
                )
            return
    st.error("Nomor " + nomor + " tidak ditemukan.")


def main():
    st.set_page_config(page_title="AntriKlinik", layout="centered")
    st.markdown(CSS, unsafe_allow_html=True)

    # data disimpan di session_state supaya nggak hilang tiap klik tombol
    if "antrean" not in st.session_state:
        st.session_state.antrean = Antrean()
    if "nomor_terakhir" not in st.session_state:
        st.session_state.nomor_terakhir = None
    antrean = st.session_state.antrean

    # header + ringkasan
    st.markdown(
        '<div class="header"><h1>AntriKlinik</h1>'
        "<p>Klinik Kampus - lansia, ibu hamil, dan disabilitas didahulukan.</p></div>",
        unsafe_allow_html=True,
    )
    rekap = rekap_statistik(antrean)
    jumlah_prioritas = 0
    for p in antrean.menunggu():
        if p.prioritas() == 1:
            jumlah_prioritas = jumlah_prioritas + 1
    k1, k2, k3 = st.columns(3)
    k1.metric("Sedang menunggu", rekap["per_status"]["Menunggu"])
    k2.metric("Pasien prioritas", jumlah_prioritas)
    k3.metric("Total hari ini", rekap["total"])

    tab_ambil, tab_cek = st.tabs(["Ambil Nomor", "Cek Antrean"])

    # ----- tab ambil nomor -----
    with tab_ambil:
        st.subheader("Ambil nomor antrean")
        with st.form("form_daftar", clear_on_submit=True):
            nama = st.text_input("Nama lengkap")
            layanan = st.selectbox("Layanan", list(DURASI_LAYANAN))
            kategori = st.selectbox("Kategori pasien", KATEGORI)
            kirim = st.form_submit_button("Ambil Nomor")

        if kirim:
            ok, pesan = validasi_input(nama, layanan, kategori)
            if ok:
                pasien = antrean.tambah(nama, layanan, kategori)
                st.session_state.nomor_terakhir = pasien.nomor
                st.rerun()   # muat ulang supaya angka di atas ikut berubah
            else:
                st.error(pesan)

        if st.session_state.nomor_terakhir is not None:
            tampilkan_nomor_pasien(antrean, st.session_state.nomor_terakhir)

    # ----- tab cek antrean -----
    with tab_cek:
        st.subheader("Cek nomor antrean kamu")
        with st.form("form_cek"):
            nomor_cek = st.text_input("Masukkan nomor (contoh: A001)")
            cek = st.form_submit_button("Cek")
        if cek:
            if nomor_cek.strip() == "":
                st.error("Nomor tidak boleh kosong.")
            else:
                tampilkan_status_nomor(antrean, nomor_cek)

        st.subheader("Antrean saat ini")
        tampilkan_antrean(antrean)

        st.subheader("Jumlah pasien per layanan")
        st.bar_chart(rekap["per_layanan"], color="#0B6A8D")


if __name__ == "__main__":
    main()