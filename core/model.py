"""Pemuat model: IndoBERT + LoRA + dua kepala (emosi 5 kelas, sentimen 2 kelas)."""
from pathlib import Path
import re, numpy as np, torch, torch.nn as nn
from .labels import EM

ROOT = Path(__file__).resolve().parents[1]
BASE = "indobenchmark/indobert-base-p1"
WEIGHTS = ROOT / "model" / "indobert_lora_two_head.pt"


class TwoHead(nn.Module):
    def __init__(self, enc):
        super().__init__()
        self.enc = enc
        self.dp = nn.Dropout(0.1)
        self.he = nn.Linear(768, 5)
        self.hs = nn.Linear(768, 2)

    def forward(self, **b):
        h = self.dp(self.enc(**b).last_hidden_state[:, 0])
        return self.he(h), self.hs(h)


class Predictor:
    def __init__(self, weights=WEIGHTS):
        from transformers import AutoTokenizer, AutoModel
        from peft import LoraConfig, get_peft_model
        torch.set_num_threads(max(1, min(4, torch.get_num_threads())))
        self.tok = AutoTokenizer.from_pretrained(BASE)
        enc = AutoModel.from_pretrained(BASE)
        cfg = LoraConfig(r=16, lora_alpha=32, lora_dropout=0.1,
                         target_modules=["query", "key", "value", "dense"], bias="none")
        self.model = TwoHead(get_peft_model(enc, cfg))
        sd = torch.load(weights, map_location="cpu")
        missing, unexpected = self.model.load_state_dict(sd, strict=False)
        bad = [k for k in missing if "lora_" in k or k.startswith(("he.", "hs."))]
        if bad or unexpected:
            raise RuntimeError(f"Bobot tidak cocok: hilang={bad[:3]} tak dikenal={list(unexpected)[:3]}")
        self.model.eval()

    @torch.no_grad()
    def predict(self, texts, bs=32):
        """Mengembalikan (peluang emosi [n,5], peluang sentimen [n,2])."""
        texts = [str(t) for t in texts]
        n = len(texts)
        pe, ps = np.zeros((n, 5), np.float32), np.zeros((n, 2), np.float32)
        order = np.argsort([len(t) for t in texts])
        for i in range(0, n, bs):
            idx = order[i:i + bs]
            t = self.tok([texts[j] for j in idx], padding=True, truncation=True, max_length=96, return_tensors="pt")
            le, ls = self.model(**t)
            pe[idx] = torch.softmax(le, -1).numpy()
            ps[idx] = torch.softmax(ls, -1).numpy()
        return pe, ps

    STOP = {"yang", "dan", "di", "ke", "dari", "ini", "itu", "dalam", "untuk", "dengan", "pada", "saya", "aku", "nya", "mau", "ada", "juga", "sudah", "udah", "karena", "jadi", "kok", "sih", "ya", "lah", "tapi", "atau", "sampai", "keadaan"}

    def explain(self, text, label_idx, num_samples=150, top=5):
        """Kata pemicu lewat LIME: kata yang menaikkan peluang emosi terprediksi."""
        from lime.lime_text import LimeTextExplainer
        ex = LimeTextExplainer(class_names=EM, split_expression=r"\W+", random_state=0)
        e = ex.explain_instance(text, lambda xs: self.predict(list(xs))[0], labels=(label_idx,),
                                num_features=10, num_samples=num_samples)
        out = [(str(w), float(v)) for w, v in e.as_list(label=label_idx) if v > 0 and len(w) > 1 and str(w).lower() not in self.STOP]
        return out[:top]
