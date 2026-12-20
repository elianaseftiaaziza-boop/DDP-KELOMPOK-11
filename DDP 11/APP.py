"""Antarmuka Streamlit AntriKlinik."""
import streamlit as st
from logika import Antrean, validasi_input, hitung_estimasi, rekap_statistik


def tampilkan_antrean(antrean):
    """Menampilkan daftar pasien yang menunggu beserta estimasinya."""
    daftar = antrean.urutan()
    if len(daftar) == 0:
        st.write("Belum ada antrean.")
        return

    baris = []
    for posisi, pasien in enumerate(daftar, start=1):
        baris.append({
            "Posisi": posisi,
            "Nomor": pasien.nomor,
            "Nama": pasien.nama,
            "Layanan": pasien.layanan,
            "Kategori": pasien.kategori,
            "Estimasi (menit)": hitung_estimasi(posisi - 1),
        })
    st.table(baris)


st.title("AntriKlinik")

# Simpan antrean supaya tidak hilang saat skrip dijalankan ulang
if "antrean" not in st.session_state:
    st.session_state.antrean = Antrean()
antrean = st.session_state.antrean

st.header("Ambil Nomor")
with st.form("form_daftar", clear_on_submit=True):
    nama = st.text_input("Nama")
    layanan = st.selectbox("Layanan", ["Umum", "Gigi", "Konsultasi"])
    kategori = st.selectbox(
        "Kategori", ["Reguler", "Lansia", "Ibu Hamil", "Disabilitas"])
    kirim = st.form_submit_button("Ambil Nomor")

if kirim:
    if validasi_input(nama):
        pasien = antrean.ambil(nama.strip(), layanan, kategori)
        posisi = antrean.urutan().index(pasien) + 1
        st.success(f"Nomor kamu {pasien.nomor}, posisi ke-{posisi}.")
    else:
        st.error("Nama wajib diisi dan hanya boleh huruf.")

st.header("Petugas")
if st.button("Panggil Berikutnya"):
    pasien = antrean.panggil()
    if pasien is None:
        st.warning("Antrean kosong.")
    else:
        st.success(f"Memanggil nomor {pasien.nomor}: {pasien.nama}")

nomor = st.number_input("Nomor yang tidak hadir", min_value=1, step=1)
if st.button("Lewati Nomor"):
    if antrean.lewati(nomor):
        st.success(f"Nomor {nomor} dilewati.")
    else:
        st.error("Nomor tidak ada di antrean.")

st.header("Daftar Antrean")
tampilkan_antrean(antrean)

st.header("Rekap Pendaftar per Layanan")
st.write(rekap_statistik(antrean.riwayat))