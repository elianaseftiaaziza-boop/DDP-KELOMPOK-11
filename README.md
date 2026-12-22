# AntriKlinik

Aplikasi pengatur antrean pasien berprioritas di klinik kampus. Pasien mengambil nomor antrean, melihat posisi dan estimasi tunggu, dan pasien lansia, ibu hamil, serta disabilitas otomatis didahulukan.

Proyek Akhir Dasar-Dasar Pemrograman, Kelas TI01, Kelompok 11 (LogicCare).

**Tautan aplikasi:** [https://ddp-kelompok-11-simmamzc7qshadnag5djmr.streamlit.app/]
## Fitur
1. Ambil nomor antrean (validasi nama, prioritas otomatis, posisi, estimasi tunggu)
2. Cek nomor antrean
3. Lihat antrean dan grafik jumlah pasien per layanan

## Struktur file
| File | Isi |
|---|---|
| `app.py` | Tampilan Streamlit |
| `logika.py` | Class dan fungsi logika (tanpa Streamlit) |
| `test_antrean.py` | 8 kasus uji otomatis |
| `requirements.txt` | Library yang dipakai |
| `.streamlit/config.toml` | Warna tema |

## Menjalankan di komputer
```
py -m pip install -r requirements.txt
py -m streamlit run app.py
py test_antrean.py
```

## Anggota
| NIM | Nama | Peran |
|---|---|---|
| 0110226051 | Akmal Haikal Rapi | Analis dan Perancang |
| 0110226155 | Ahmad Reza Siregar | Pengembang Logika |
| 0110226087 | Seftia Aziza Eliana | Antarmuka dan Deploy |
| 0110226128 | Devina Nursiti Hodijah | Penguji dan Dokumentasi |

Video demo: [tautan video]
