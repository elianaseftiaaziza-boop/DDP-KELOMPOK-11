"""VERSI SEMENTARA agar app.py bisa dicoba. Diganti kode Reza, Akmal, Devina."""


class Pasien:
    def __init__(self, nomor, nama, layanan, kategori):
        self.nomor = nomor
        self.nama = nama
        self.layanan = layanan
        self.kategori = kategori
        self.prioritas = False


class PasienPrioritas(Pasien):
    def __init__(self, nomor, nama, layanan, kategori):
        super().__init__(nomor, nama, layanan, kategori)
        self.prioritas = True


class Antrean:
    def __init__(self):
        self.menunggu = []
        self.riwayat = []

    def ambil(self, nama, layanan, kategori):
        jenis = Pasien if kategori == "Reguler" else PasienPrioritas
        pasien = jenis(len(self.riwayat) + 1, nama, layanan, kategori)
        self.menunggu.append(pasien)
        self.riwayat.append(pasien)
        return pasien

    def urutan(self):
        # prioritas dulu, sisanya sesuai urutan datang
        return sorted(self.menunggu, key=lambda p: not p.prioritas)

    def panggil(self):
        if not self.menunggu:
            return None
        pasien = self.urutan()[0]
        self.menunggu.remove(pasien)
        return pasien

    def lewati(self, nomor):
        for pasien in self.menunggu:
            if pasien.nomor == nomor:
                self.menunggu.remove(pasien)
                return True
        return False


def validasi_input(nama):
    return nama.replace(" ", "").isalpha()


def hitung_estimasi(jumlah_di_depan, durasi=10):
    return jumlah_di_depan * durasi


def rekap_statistik(daftar):
    rekap = {}
    for pasien in daftar:
        rekap[pasien.layanan] = rekap.get(pasien.layanan, 0) + 1
    return rekap
