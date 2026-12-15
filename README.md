# EmosiUlasan

Aplikasi Streamlit untuk mengklasifikasikan emosi ulasan produk berbahasa Indonesia
(Marah, Takut, Senang, Cinta, Sedih), lengkap dengan sentimen dan kata pemicu (LIME).

Model: IndoBERT (`indobenchmark/indobert-base-p1`) dengan adaptor LoRA dan dua kepala
(emosi dan sentimen). Dilatih di CPU pada dataset PRDECT-ID.

Hasil di 531 ulasan uji: akurasi 0,699, F1 makro 0,663 (satu seed).

## Halaman
1. Analisis ulasan: satu ulasan masuk, keluar emosi, sentimen, dan kata pemicu.
2. Unggah CSV: banyak ulasan sekaligus.
3. Dasbor produk: sebaran emosi dan ulasan negatif yang perlu dibalas.
4. Evaluasi model: tabel pembanding, confusion matrix, ablasi.

## Menjalankan di komputer
```bash
pip install -r requirements.txt
streamlit run app.py
```
Pertama kali jalan, aplikasi mengunduh IndoBERT dasar (sekitar 500 MB) dari Hugging Face.
Bobot LoRA dan kepala (10,8 MB) sudah ada di `model/`.

## Deploy ke Streamlit Community Cloud
1. Buka share.streamlit.io dan masuk dengan GitHub.
2. Create app, pilih repo ini, branch `main`, Main file path `app.py`.
3. Deploy. Build pertama beberapa menit karena memasang PyTorch dan mengunduh IndoBERT.

## Data dan lisensi
- Dataset: PRDECT-ID, Sutoyo dkk. (2022), CC BY 4.0, doi:10.17632/574v66hf2v.1.
  `data/test_seed0.csv` berisi 531 ulasan uji dari dataset tersebut.
- `data/demo_ulasan.csv` ditulis sendiri untuk demo, bukan ulasan nyata dari toko.

## Keterbatasan
Satu seed untuk IndoBERT. Sarkasme, ulasan campuran, dan ulasan sangat pendek sering salah.
Di PRDECT-ID sentimen ditentukan oleh emosi, jadi kepala sentimen tidak menambah informasi.
