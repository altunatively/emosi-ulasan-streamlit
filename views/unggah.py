import io
import pandas as pd, streamlit as st
from core import db, ui, runtime
from core.labels import EM, ID

runtime.boot()
ui.setup("Unggah CSV")
st.markdown('<p class="lead">Proses banyak ulasan sekaligus. Kolom dan baris diperiksa dulu sebelum model dijalankan.</p>', unsafe_allow_html=True)

S = st.session_state
S.setdefault("up_done", None)
MAXROW = 2000
TEMPLATE = 'review_text,product_id\n"Barang sampai cepat dan sesuai foto, penjual ramah.",A\n"Warnanya beda dari foto, agak kecewa sih.",A\n'


def steps(cur):
    names = ["Pilih berkas", "Periksa kolom", "Proses dan simpan"]
    out = ""
    for i, n in enumerate(names, 1):
        cls = "done" if i < cur else ("on" if i == cur else "")
        mark = "✓" if i < cur else str(i)
        out += f'<div class="step {cls}"><div class="c">{mark}</div>{n}</div>'
    st.markdown(f'<div class="steps">{out}</div>', unsafe_allow_html=True)


def read_csv(f):
    raw = f.getvalue()
    for enc in ("utf-8-sig", "latin-1"):
        try:
            txt = raw.decode(enc); break
        except UnicodeDecodeError:
            continue
    sep = ";" if txt.split("\n", 1)[0].count(";") > txt.split("\n", 1)[0].count(",") else ","
    return pd.read_csv(io.StringIO(txt), sep=sep), enc


up = st.file_uploader("Berkas CSV", type=["csv"], help="Maksimum 10 MB. Penyandian UTF-8 disarankan.")
if S.up_done and up is None:
    S.up_done = None

if up is None:
    steps(1)
    left, right = st.columns([1.6, 1], gap="large")
    with left, st.container(border=True):
        ui.note("info", "Belum ada berkas. Unggah CSV yang berisi satu kolom teks ulasan.")
    with right, st.container(border=True):
        st.subheader("Format berkas")
        st.markdown("- Berkas `.csv`, penyandian UTF-8.\n- Kolom teks ulasan wajib ada. Kolom produk boleh dikosongkan.\n"
                    "- Baris tanpa teks dilewati, tidak membuat proses berhenti.\n- Hasil prediksi tersimpan dan bisa dibuka lagi kapan saja.")
        st.code(TEMPLATE, language="csv")
        st.download_button("Unduh templat CSV", TEMPLATE, "templat_ulasan.csv", "text/csv")
        demo = (db.ROOT / "data" / "demo_ulasan.csv")
        if demo.exists():
            st.download_button("Unduh contoh 40 ulasan", demo.read_bytes(), "demo_ulasan.csv", "text/csv")
    st.stop()

try:
    df, enc = read_csv(up)
except Exception as ex:
    ui.note("warn", f"Berkas tidak bisa dibaca: {ex}"); st.stop()

steps(3 if S.up_done else 2)
cols = list(df.columns)
guess = next((c for c in cols if c.lower() in ("review_text", "customer review", "text", "ulasan", "review")), cols[0])
left, right = st.columns([1.6, 1], gap="large")
with left, st.container(border=True):
    st.subheader("Berkas dan kolom")
    st.markdown(f'**{up.name}** · {len(df)} baris, {len(cols)} kolom, {"UTF-8" if enc=="utf-8-sig" else "Latin-1"}')
    c1, c2 = st.columns(2)
    tcol = c1.selectbox("Kolom teks ulasan (wajib)", cols, index=cols.index(guess))
    pcol = c2.selectbox("Kolom produk (opsional)", ["(tidak ada)"] + cols, index=(cols.index("product_id") + 1) if "product_id" in cols else 0)
    txt = df[tcol].fillna("").astype(str).str.strip()
    ok = txt.str.len() > 0
    n_ok, n_skip = int(ok.sum()), int((~ok).sum())
    over = n_ok > MAXROW
    if n_ok == 0:
        ui.note("warn", "Tidak ada baris yang berisi teks. Periksa kolom yang dipilih."); st.stop()
    ui.note("warn", f"<b>{n_ok} ulasan siap diproses.</b> {n_skip} baris tanpa teks akan dilewati dan dicatat di laporan."
            + (f" Hanya {MAXROW} baris pertama yang diproses." if over else ""))
    st.markdown("**Pratinjau 6 baris pertama**")
    pv = pd.DataFrame({"No": range(1, 7)[:min(6, len(df))], "Teks ulasan": txt.head(6).replace("", "(kosong)").values,
                       "Produk": (df[pcol].astype(str).head(6).values if pcol != "(tidak ada)" else ["-"] * min(6, len(df))),
                       "Status": ["Siap" if o else "Kosong, dilewati" for o in ok.head(6)]})
    st.dataframe(pv, hide_index=True, use_container_width=True)
    b1, b2 = st.columns([1, 1])
    run = b1.button(f"→ Proses {min(n_ok, MAXROW)} ulasan", type="primary", disabled=bool(S.up_done), use_container_width=True)
    if b2.button("Batal", use_container_width=True):
        S.up_done = None; st.rerun()
    if run:
        P = runtime.load_predictor()
        items = df.loc[ok].copy(); items["_t"] = txt[ok]; items = items.head(MAXROW)
        pe, ps = P.predict(items["_t"].tolist(), bs=32)
        bar = st.progress(0.0, text="Menyimpan hasil…")
        for i, (_, row) in enumerate(items.iterrows()):
            pid_ = db.get_or_create_product(str(row[pcol])) if pcol != "(tidak ada)" and pd.notna(row[pcol]) else None
            db.save_review(row["_t"], pid_, "csv", pe[i], ps[i])
            if i % 20 == 0: bar.progress((i + 1) / len(items))
        bar.empty()
        S.up_done = dict(n=len(items), skip=n_skip, emo=pd.Series([EM[k] for k in pe.argmax(1)]).value_counts().to_dict())
        st.rerun()
    if S.up_done:
        d = S.up_done
        ui.note("ok", f"<b>{d['n']} ulasan tersimpan</b>, {d['skip']} baris dilewati. Buka halaman <b>Dasbor</b> untuk ringkasannya.")
        st.markdown(" ".join(ui.badge(e, f" {n}") for e, n in sorted(d["emo"].items(), key=lambda x: -x[1])), unsafe_allow_html=True)
with right, st.container(border=True):
    st.subheader("Format berkas")
    st.markdown("- Kolom teks ulasan wajib ada. Kolom produk boleh dikosongkan.\n- Baris tanpa teks dilewati.\n- Hasil prediksi tersimpan dan bisa dibuka lagi.")
    st.download_button("Unduh templat CSV", TEMPLATE, "templat_ulasan.csv", "text/csv", key="tpl2")
