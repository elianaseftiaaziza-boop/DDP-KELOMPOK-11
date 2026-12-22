from logika import Antrean, validasi_input, hitung_estimasi, rekap_statistik

UMUM = "Pemeriksaan Umum"
GIGI = "Konsultasi Dokter Gigi"


def contoh_antrean():
    a = Antrean()
    a.ambil("Budi Santoso", UMUM, "Reguler")
    a.ambil("Sari Wulandari", UMUM, "Reguler")
    a.ambil("Nenek Ani", UMUM, "Lansia")
    a.ambil("Dewi Lestari", GIGI, "Ibu Hamil")
    return a


def test_prioritas_didahulukan():
    assert [p.nomor for p in contoh_antrean().urutan()] == [3, 4, 1, 2]


def test_panggil_yang_terdepan():
    a = contoh_antrean()
    assert a.panggil().nomor == 3
    assert [p.nomor for p in a.urutan()] == [4, 1, 2]


def test_lewati_nomor():
    a = contoh_antrean()
    assert a.lewati(3) is True
    assert a.panggil().nomor == 4
    assert a.lewati(99) is False


def test_posisi_dan_estimasi():
    nomor = [p.nomor for p in contoh_antrean().urutan()]
    di_depan = nomor.index(2)
    assert di_depan == 3
    assert hitung_estimasi(di_depan) == 30


def test_validasi_nama():
    assert validasi_input("Budi Santoso")
    for salah in ["", "   ", "Budi123", "@ni"]:
        assert not validasi_input(salah)


def test_rekap_per_layanan():
    assert rekap_statistik(contoh_antrean().riwayat) == {UMUM: 3, GIGI: 1}


def test_antrean_kosong():
    a = Antrean()
    assert a.panggil() is None
    assert a.urutan() == []
    assert rekap_statistik([]) == {}


def test_riwayat_dan_nomor():
    a = contoh_antrean()
    a.panggil()
    assert len(a.riwayat) == 4
    assert a.ambil("Rina", UMUM, "Reguler").nomor == 5


if __name__ == "__main__":
    tests = [f for n, f in list(globals().items()) if n.startswith("test_")]
    for f in tests:
        f()
        print("LULUS:", f.__name__)
    print(f"{len(tests)} kasus uji lulus")