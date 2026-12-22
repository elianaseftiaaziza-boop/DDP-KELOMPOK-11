# AntriKlinik - antarmuka Streamlit (bagian Seftia)
# Kelompok 11 - LogicCare | Dasar-Dasar Pemrograman | TI01
#
# Cara menjalankan:  py -m streamlit run app.py

import threading
import streamlit as st
from logika import (
    DURASI_LAYANAN, KATEGORI, Antrean, validasi_input, hitung_estimasi,
    rekap_statistik, laporan_akhir_hari, laporan_ke_csv,
)

JEDA_REFRESH = 5       # detik, tampilan antrean diperbarui otomatis


@st.cache_resource
def ambil_antrean_bersama():
    # dijalankan SEKALI per server, hasilnya dipakai semua pengunjung.
    # (session_state itu per pengunjung, makanya tidak cocok untuk antrean)
    # Lock supaya dua orang yang klik bersamaan tidak saling menimpa.
    return Antrean(), threading.Lock()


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


# fragment + run_every = bagian ini memperbarui diri sendiri tiap beberapa detik
@st.fragment(run_every=JEDA_REFRESH)
def tampilkan_ringkasan(antrean):
    rekap = rekap_statistik(antrean)
    jumlah_prioritas = 0
    for p in antrean.menunggu():
        if p.prioritas() == 1:
            jumlah_prioritas = jumlah_prioritas + 1
    k1, k2, k3 = st.columns(3)
    k1.metric("Sedang menunggu", rekap["per_status"]["Menunggu"])
    k2.metric("Pasien prioritas", jumlah_prioritas)
    k3.metric("Total hari ini", rekap["total"])


@st.fragment(run_every=JEDA_REFRESH)
def tampilkan_nomor_pasien(antrean, nomor):
    # kartu nomor antrean pasien, posisinya ikut berubah saat antrean maju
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


@st.fragment(run_every=JEDA_REFRESH)
def antrean_langsung(antrean):
    st.subheader("Antrean saat ini")
    tampilkan_antrean(antrean)
    st.subheader("Jumlah pasien per layanan")
    st.bar_chart(rekap_statistik(antrean)["per_layanan"], color="#0B6A8D")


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


def panel_petugas(antrean, kunci):
    # halaman petugas: panggil, lewati, laporan (polos, tanpa login)
    st.subheader("Panggil pasien")
    if st.button("Panggil Berikutnya"):
        with kunci:
            pasien = antrean.panggil_berikutnya()
        if pasien is None:
            st.warning("Tidak ada pasien yang menunggu.")
        else:
            st.success("Panggil " + pasien.nomor + " - " + pasien.nama
                       + " (" + pasien.layanan + ")")

    with st.form("form_lewati", clear_on_submit=True):
        nomor = st.text_input("Nomor yang tidak hadir (contoh: A001)")
        lewati = st.form_submit_button("Lewati Nomor")
    if lewati:
        with kunci:
            berhasil = antrean.lewati(nomor.strip().upper())
        if berhasil:
            st.success("Nomor " + nomor.strip().upper() + " dilewati.")
        else:
            st.error("Nomor tidak ditemukan atau sudah tidak menunggu.")

    with st.expander("Reset antrean (awal hari baru)"):
        yakin = st.checkbox("Saya yakin ingin menghapus semua antrean")
        if st.button("Reset Antrean") and yakin:
            with kunci:
                antrean.daftar = []
                antrean.counter = 0
            st.success("Antrean direset.")

    antrean_langsung(antrean)

    st.subheader("Laporan akhir hari")
    laporan = laporan_akhir_hari(antrean)
    st.dataframe(laporan, hide_index=True, width="stretch")
    st.download_button("Unduh laporan (CSV)", laporan_ke_csv(laporan),
                       file_name="laporan_antriklinik.csv", mime="text/csv")


def main():
    st.set_page_config(page_title="AntriKlinik", layout="centered")
    st.markdown(CSS, unsafe_allow_html=True)

    # antrean dipakai bersama semua pengunjung; session_state hanya untuk
    # hal yang khusus per pengunjung (nomor miliknya)
    antrean, kunci = ambil_antrean_bersama()
    if "nomor_terakhir" not in st.session_state:
        st.session_state.nomor_terakhir = None

    st.markdown(
        '<div class="header"><h1>AntriKlinik</h1>'
        "<p>Klinik Kampus - lansia, ibu hamil, dan disabilitas didahulukan.</p></div>",
        unsafe_allow_html=True,
    )
    tampilkan_ringkasan(antrean)

    # tab Petugas HANYA muncul kalau link dibuka dengan ?petugas=1
    # pasien yang membuka link biasa tidak melihatnya sama sekali
    if st.query_params.get("petugas") == "1":
        tab_ambil, tab_cek, tab_petugas = st.tabs(["Ambil Nomor", "Cek Antrean", "Petugas"])
    else:
        tab_ambil, tab_cek = st.tabs(["Ambil Nomor", "Cek Antrean"])
        tab_petugas = None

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
                with kunci:
                    pasien = antrean.tambah(nama, layanan, kategori)
                st.session_state.nomor_terakhir = pasien.nomor
                st.rerun()
            else:
                st.error(pesan)

        if st.session_state.nomor_terakhir is not None:
            tampilkan_nomor_pasien(antrean, st.session_state.nomor_terakhir)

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
        antrean_langsung(antrean)

    if tab_petugas is not None:
        with tab_petugas:
            panel_petugas(antrean, kunci)


if __name__ == "__main__":
    main()
