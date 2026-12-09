"""Bank soal asesmen kemampuan awal Informatika kelas VIII dan butir angket preferensi belajar VAK."""

LEVEL_NAMA = {1: "Mudah", 2: "Sedang", 3: "Sulit"}

SOAL = [
    # ---------- Level 1 : Mudah ----------
    {"id": "S01", "level": 1, "elemen": "Algoritma dan Pemrograman",
     "teks": "Urutan langkah-langkah logis untuk menyelesaikan suatu masalah disebut ...",
     "kode": None,
     "opsi": ["Algoritma", "Program", "Data", "Perangkat keras"], "kunci": 0},
    {"id": "S02", "level": 1, "elemen": "Sistem Komputer",
     "teks": "Komponen yang berfungsi sebagai pusat pemrosesan data (otak) pada komputer adalah ...",
     "kode": None,
     "opsi": ["Monitor", "CPU", "Keyboard", "Printer"], "kunci": 1},
    {"id": "S03", "level": 1, "elemen": "Jaringan Komputer dan Internet",
     "teks": "Manakah penulisan alamat email yang benar?",
     "kode": None,
     "opsi": ["siswa.smp3@gmail.com", "siswa smp3@gmail", "siswa.smp3.gmail.com", "@siswa.smp3.com"], "kunci": 0},
    {"id": "S04", "level": 1, "elemen": "Berpikir Komputasional",
     "teks": "Memecah masalah besar menjadi bagian-bagian yang lebih kecil agar mudah diselesaikan disebut ...",
     "kode": None,
     "opsi": ["Abstraksi", "Pengenalan pola", "Dekomposisi", "Algoritma"], "kunci": 2},
    {"id": "S05", "level": 1, "elemen": "Teknologi Informasi dan Komunikasi",
     "teks": "Aplikasi yang paling tepat untuk mengolah data angka dan membuat tabel perhitungan adalah ...",
     "kode": None,
     "opsi": ["Pengolah kata", "Pengolah angka (spreadsheet)", "Presentasi", "Penyunting gambar"], "kunci": 1},
    {"id": "S06", "level": 1, "elemen": "Algoritma dan Pemrograman",
     "teks": "Pada diagram alir (flowchart), simbol yang digunakan untuk menandai awal dan akhir adalah ...",
     "kode": None,
     "opsi": ["Terminator (oval)", "Proses (persegi panjang)", "Keputusan (belah ketupat)", "Input/Output (jajar genjang)"], "kunci": 0},

    # ---------- Level 2 : Sedang ----------
    {"id": "S07", "level": 2, "elemen": "Algoritma dan Pemrograman",
     "teks": "Perhatikan potongan algoritma berikut. Apa yang ditampilkan jika nilai a = 5 dan b = 8?",
     "kode": "input a, b\nif a > b then\n    tampilkan \"A lebih besar\"\nelse\n    tampilkan \"B lebih besar atau sama\"",
     "opsi": ["A lebih besar", "B lebih besar", "B lebih besar atau sama", "Tidak ada keluaran"], "kunci": 2},
    {"id": "S08", "level": 2, "elemen": "Algoritma dan Pemrograman",
     "teks": "Berapakah nilai x setelah algoritma berikut dijalankan?",
     "kode": "x = 2\nx = x + 3\nx = x * 2",
     "opsi": ["7", "8", "10", "12"], "kunci": 2},
    {"id": "S09", "level": 2, "elemen": "Analisis Data",
     "teks": "Data nilai empat siswa adalah 70, 80, 90, dan 80. Berapakah rata-ratanya?",
     "kode": None,
     "opsi": ["75", "80", "85", "90"], "kunci": 1},
    {"id": "S10", "level": 2, "elemen": "Analisis Data",
     "teks": "Pada aplikasi spreadsheet, rumus =SUM(A1:A4) berfungsi untuk ...",
     "kode": None,
     "opsi": ["Menghitung rata-rata sel A1 sampai A4", "Menjumlahkan sel A1 sampai A4",
              "Mencari nilai terbesar sel A1 sampai A4", "Menghitung banyaknya sel A1 sampai A4"], "kunci": 1},
    {"id": "S11", "level": 2, "elemen": "Berpikir Komputasional",
     "teks": "Perhatikan pola bilangan 2, 4, 8, 16, ... Bilangan berikutnya adalah ...",
     "kode": None,
     "opsi": ["18", "20", "24", "32"], "kunci": 3},
    {"id": "S12", "level": 2, "elemen": "Jaringan Komputer dan Internet",
     "teks": "Perangkat yang menghubungkan jaringan lokal di rumah atau sekolah ke internet adalah ...",
     "kode": None,
     "opsi": ["Router", "Scanner", "Speaker", "Proyektor"], "kunci": 0},

    # ---------- Level 3 : Sulit ----------
    {"id": "S13", "level": 3, "elemen": "Algoritma dan Pemrograman",
     "teks": "Berapakah nilai total setelah perulangan berikut selesai?",
     "kode": "total = 0\nuntuk i dari 1 sampai 4 lakukan\n    total = total + i",
     "opsi": ["4", "6", "10", "15"], "kunci": 2},
    {"id": "S14", "level": 3, "elemen": "Algoritma dan Pemrograman",
     "teks": "Apa keluaran algoritma berikut?",
     "kode": "nilai = 75\nif nilai >= 80 then\n    tampilkan \"A\"\nelse if nilai >= 70 then\n    tampilkan \"B\"\nelse\n    tampilkan \"C\"",
     "opsi": ["A", "B", "C", "A dan B"], "kunci": 1},
    {"id": "S15", "level": 3, "elemen": "Sistem Komputer",
     "teks": "Bilangan biner 1011 jika diubah ke bilangan desimal adalah ...",
     "kode": None,
     "opsi": ["9", "10", "11", "13"], "kunci": 2},
    {"id": "S16", "level": 3, "elemen": "Algoritma dan Pemrograman",
     "teks": "Algoritma berikut mencari nilai terbesar dari daftar [7, 3, 9, 4]. Berapa kali nilai maks diubah di dalam perulangan?",
     "kode": "maks = 7\nuntuk setiap x dalam [7, 3, 9, 4] lakukan\n    if x > maks then\n        maks = x",
     "opsi": ["0 kali", "1 kali", "2 kali", "3 kali"], "kunci": 1},
    {"id": "S17", "level": 3, "elemen": "Berpikir Komputasional",
     "teks": "Saat membuat peta rute angkutan umum, informasi yang sebaiknya dihilangkan (abstraksi) adalah ...",
     "kode": None,
     "opsi": ["Nama halte", "Urutan rute", "Warna cat kendaraan", "Jalan yang dilewati"], "kunci": 2},
    {"id": "S18", "level": 3, "elemen": "Analisis Data",
     "teks": "Sel B2 berisi nilai 74. Apa hasil rumus berikut?",
     "kode": "=IF(B2>=75;\"Tuntas\";\"Remedial\")",
     "opsi": ["Tuntas", "Remedial", "74", "#ERROR"], "kunci": 1},
]

JUMLAH_SOAL_SESI = 10
LEVEL_AWAL = 2

ANGKET_VAK = [
    {"id": "V1", "dim": "V", "teks": "Saya lebih mudah memahami materi jika disertai gambar, diagram, atau video."},
    {"id": "V2", "dim": "V", "teks": "Saya suka membuat catatan dengan warna, simbol, atau bagan."},
    {"id": "V3", "dim": "V", "teks": "Saya mengingat sesuatu dengan membayangkan bentuk atau tampilannya."},
    {"id": "V4", "dim": "V", "teks": "Saya lebih suka membaca petunjuk tertulis daripada mendengarkan penjelasan."},
    {"id": "V5", "dim": "V", "teks": "Saya memperhatikan tampilan slide atau papan tulis saat guru menjelaskan."},
    {"id": "A1", "dim": "A", "teks": "Saya lebih mudah paham jika guru menjelaskan secara lisan."},
    {"id": "A2", "dim": "A", "teks": "Saya suka belajar dengan berdiskusi bersama teman."},
    {"id": "A3", "dim": "A", "teks": "Saya mengingat materi dengan mengucapkannya dengan suara."},
    {"id": "A4", "dim": "A", "teks": "Saya mudah terganggu oleh suara bising saat belajar."},
    {"id": "A5", "dim": "A", "teks": "Saya suka mendengarkan rekaman atau podcast pembelajaran."},
    {"id": "K1", "dim": "K", "teks": "Saya lebih paham jika langsung mempraktikkan materi."},
    {"id": "K2", "dim": "K", "teks": "Saya sulit duduk diam dalam waktu lama saat belajar."},
    {"id": "K3", "dim": "K", "teks": "Saya suka belajar dengan mencoba langsung di komputer."},
    {"id": "K4", "dim": "K", "teks": "Saya lebih mengingat materi setelah membuat atau merakit sesuatu."},
    {"id": "K5", "dim": "K", "teks": "Saya suka menggunakan gerakan tangan saat menjelaskan sesuatu."},
]

SKALA_LIKERT = {1: "Sangat Tidak Setuju", 2: "Tidak Setuju", 3: "Ragu-ragu", 4: "Setuju", 5: "Sangat Setuju"}

DIM_NAMA = {"V": "Visual", "A": "Auditori", "K": "Kinestetik"}

ANGKET_KEPRAKTISAN = [
    "Sistem mudah dioperasikan.",
    "Tampilan sistem jelas dan mudah dipahami.",
    "Proses asesmen siswa berjalan lancar melalui tautan dan kode kelas.",
    "Profil diagnostik siswa tersaji dengan jelas.",
    "Hasil pengelompokan siswa membantu saya memahami keragaman kelas.",
    "Rekomendasi strategi pembelajaran relevan dengan kebutuhan siswa.",
    "Sistem mempercepat proses identifikasi kemampuan dan karakteristik siswa.",
    "Sistem membantu saya mengambil keputusan pembelajaran berdiferensiasi.",
    "Saya bersedia menggunakan sistem ini dalam pembelajaran.",
    "Laporan hasil asesmen mudah diunduh dan dimanfaatkan.",
]
