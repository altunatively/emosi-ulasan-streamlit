"""Label emosi: urutan indeks sama persis dengan yang dipakai saat pelatihan."""
EM = ["Anger", "Fear", "Happy", "Love", "Sadness"]
ID = {"Anger": "Marah", "Fear": "Takut", "Happy": "Senang", "Love": "Cinta", "Sadness": "Sedih"}
NEGATIF = {"Anger", "Fear", "Sadness"}
# warna batang / warna teks (kontras >= 4,5:1 di atas putih)
BAR = {"Anger": "#DC2626", "Sadness": "#2563EB", "Fear": "#0D9488", "Happy": "#D97706", "Love": "#DB2777"}
INK = {"Anger": "#991B1B", "Sadness": "#1E40AF", "Fear": "#115E59", "Happy": "#92400E", "Love": "#9D174D"}
TINT = {"Anger": "#FEE2E2", "Sadness": "#DBEAFE", "Fear": "#CCFBF1", "Happy": "#FEF3C7", "Love": "#FCE7F3"}
ICON = {
    "Anger": '<path d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.38-.5-2-1-3-1.072-2.143-.224-4.054 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.153.433-2.294 1-3a2.5 2.5 0 0 0 2.5 2.5z"/>',
    "Fear": '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/><path d="M12 9v4"/><path d="M12 17h.01"/>',
    "Happy": '<circle cx="12" cy="12" r="10"/><path d="M8 14s1.5 2 4 2 4-2 4-2"/><path d="M9 9h.01"/><path d="M15 9h.01"/>',
    "Love": '<path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/>',
    "Sadness": '<circle cx="12" cy="12" r="10"/><path d="M16 16s-1.5-2-4-2-4 2-4 2"/><path d="M9 9h.01"/><path d="M15 9h.01"/>',
}
def icon(e, size=20):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
            f'stroke="{INK[e]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" '
            f'style="vertical-align:-4px;flex:none">{ICON[e]}</svg>')
