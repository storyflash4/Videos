# Ton für die Weihnachtsvideos: „Jingle Bells“ (gemeinfrei, 1857) als Glockenspiel + Quetsch-Geräusche.
# Aufruf: python3 ton.py <ausgabe.wav> <dauer_s> [zeit1 zeit2 ...]   (Zeiten = Quetsch-Momente in Sekunden)
import sys, wave, numpy as np
aus, dauer = sys.argv[1], float(sys.argv[2]); quetsch = [float(x) for x in sys.argv[3:]]
SR = 44100; n = int(SR * dauer); spur = np.zeros(n)
rng = np.random.default_rng(3)
# Melodie (Refrain), Notennamen -> Frequenz, Länge in Vierteln
F = {'C': 523.25, 'D': 587.33, 'E': 659.25, 'F': 698.46, 'G': 783.99, 'A': 880.0, 'B': 987.77, 'c': 1046.5}
MEL = "E1 E1 E2 E1 E1 E2 E1 G1 C1.5 D.5 E4 F1 F1 F1.5 F.5 F1 E1 E1 E.5 E.5 E1 D1 D1 E1 D2 G2"
BPM = 132; q = 60 / BPM
def glocke(f, t, laut=0.22):
    i = int(t * SR); L = int(1.6 * SR); x = np.arange(L) / SR
    ton = (np.sin(2*np.pi*f*x) + 0.4*np.sin(2*np.pi*2.76*f*x) + 0.2*np.sin(2*np.pi*5.4*f*x)) * np.exp(-x*3.2)
    e = min(n, i + L); spur[i:e] += laut * ton[:e-i]
t = 0.25
while t < dauer - 0.5:
    for tok in MEL.split():
        d = float(tok[1:]) * q
        if t < dauer - 0.3: glocke(F[tok[0]], t)
        t += d
    t += q
# Bass-Puls auf jedem Viertel (treibend)
for k in range(int(dauer / q)):
    i = int(k * q * SR); L = int(0.18 * SR); x = np.arange(L) / SR
    e = min(n, i + L); spur[i:e] += 0.18 * (np.sin(2*np.pi*55*x) * np.exp(-x*22))[:e-i]
# Quetsch-Geräusch: tiefer, schmatzender Rausch-Stoß
for z in quetsch:
    i = int(z * SR); L = int(0.45 * SR); x = np.arange(L) / SR
    rausch = np.convolve(rng.standard_normal(L), np.ones(40) / 40, 'same')
    ton = (rausch * 2.5 + 0.6 * np.sin(2*np.pi*(140 - 90*x)*x)) * np.exp(-x*7)
    e = min(n, i + L); spur[i:e] += 0.55 * ton[:e-i]
# Ausblenden + normalisieren
fade = int(0.6 * SR); spur[-fade:] *= np.linspace(1, 0, fade)
spur = spur / max(1e-9, np.abs(spur).max()) * 0.85
with wave.open(aus, 'w') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((spur * 32767).astype(np.int16).tobytes())
print('ton fertig', aus)
