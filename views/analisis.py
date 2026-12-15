import streamlit as st
from core import db, ui, runtime
from core.labels import EM, ID, NEGATIF

runtime.boot()
ui.setup("Analisis ulasan")
st.markdown('<p class="lead">Tempel satu ulasan berbahasa Indonesia. Model memberi emosi, sentimen, dan kata yang memicunya.</p>', unsafe_allow_html=True)

S = st.session_state
S.setdefault("an_text", "")
S.setdefault("an_res", None)

prods = db.products()
opts = ["(tidak dipilih)"] + prods["name"].tolist()

left, right = st.columns([1, 1.25], gap="large")
with left, st.container(border=True):
    st.subheader("Ulasan yang dianalisis")
    prod = st.selectbox("Produk (opsional)", opts, help="Pilih produk bila hasilnya ingin masuk ke dasbor produk itu.")
    new_prod = st.text_input("Atau tulis nama produk baru", placeholder="Contoh: Earbud nirkabel", label_visibility="visible")
    S.an_text = st.text_area("Teks ulasan", value=S.an_text, height=190, max_chars=1000,
                             placeholder="Contoh: Barang sampai dalam keadaan rusak, penjual tidak mau tanggung jawab. Kecewa banget!")
    st.markdown(f'<span class="muted">{len(S.an_text)} karakter. Ulasan yang terlalu pendek memberi hasil yang kurang pasti.</span>', unsafe_allow_html=True)
    b1, b2 = st.columns(2)
    go = b1.button("→ Analisis ulasan", type="primary", use_container_width=True)
    if b2.button("Kosongkan hasil", use_container_width=True):
        S.an_res = None; S.an_text = ""; st.rerun()

if go:
    text = S.an_text.strip()
    if not text:
        S.an_res = {"error": "Kolom teks masih kosong. Tempel satu ulasan dulu."}
    else:
        P = runtime.load_predictor()
        pe, ps = P.predict([text])
        k = int(pe[0].argmax())
        with st.spinner("Mencari kata pemicu (LIME)…"):
            ex = P.explain(text, k)
        S.an_res = dict(text=text, pe=pe[0], ps=ps[0], k=k, ex=ex, prod=new_prod.strip() or (None if prod == opts[0] else prod), saved=False)

with right, st.container(border=True):
    st.subheader("Hasil analisis")
    r = S.an_res
    if not r:
        ui.note("info", "Belum ada hasil. Isi teks ulasan di kiri, lalu tekan <b>Analisis ulasan</b>.")
    elif "error" in r:
        ui.note("warn", r["error"])
    else:
        e = EM[r["k"]]; conf = float(r["pe"][r["k"]])
        st.markdown(
            f'<div style="display:flex;justify-content:space-between;align-items:center;gap:16px">'
            f'<div><div class="muted">Emosi terdeteksi</div><div style="font-size:2rem;font-weight:700;color:{ui.INK[e]}">'
            f'{ui.icon(e,30)} {ID[e]} <span style="font-size:1rem;font-weight:400;font-family:Fira Code,monospace">{e}</span></div></div>'
            f'<div style="text-align:right"><div style="font-size:2rem;font-weight:600">{ui.pct(conf)}</div><div class="muted">keyakinan model</div></div></div>',
            unsafe_allow_html=True)
        if conf < .5:
            ui.note("warn", "Keyakinan di bawah 50%. Pertimbangkan membaca ulasan ini sendiri.")
        st.markdown("**Peluang tiap emosi**")
        st.markdown(ui.bars([float(x) for x in r["pe"]]), unsafe_allow_html=True)
        st.markdown("<br>**Sentimen**", unsafe_allow_html=True)
        pos = float(r["ps"][1]); st.markdown(ui.sentiment_bar(1 - pos, pos), unsafe_allow_html=True)
        st.markdown("<br>**Kata pemicu**", unsafe_allow_html=True)
        st.markdown(f'<div style="font-size:1.15rem;line-height:1.9">{ui.highlight(r["text"], r["ex"], e)}</div>', unsafe_allow_html=True)
        if r["ex"]:
            st.markdown("".join(f'<span class="pill">{w} <code>{ui.num(v)}</code></span>' for w, v in r["ex"]), unsafe_allow_html=True)
        st.markdown('<span class="muted">Semakin pekat sorotannya, semakin besar pengaruh kata itu pada keputusan model.</span>', unsafe_allow_html=True)
        st.divider()
        if r["saved"]:
            ui.note("ok", "Hasil tersimpan. Ulasan ini ikut dihitung di dasbor produknya.")
        elif st.button("Simpan hasil"):
            pid_ = db.get_or_create_product(r["prod"])
            db.save_review(r["text"], pid_, "manual", r["pe"], r["ps"], r["ex"])
            r["saved"] = True; st.rerun()
