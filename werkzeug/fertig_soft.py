# Fertigstellen: Rohvideo -> 1080x1920, Titel oben (erste 2,5 s), Schluss-Text, Ton.
# Aufruf: python3 fertig_soft.py roh.mp4 aus.mp4 "TITEL" "SCHLUSS" zeit1 zeit2 ...
import sys, subprocess, os
roh, aus, titel, schluss = sys.argv[1:5]; zeiten = sys.argv[5:]
d = os.path.dirname(os.path.abspath(__file__))
font = os.path.join(d, 'Anton-Regular.ttf')
dauer = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', roh],
                             capture_output=True, text=True).stdout)
wav = aus + '.wav'
subprocess.run(['python3', os.path.join(d, 'ton.py'), wav, f'{dauer:.2f}', *zeiten], check=True)
def txt(t, name):   # Emojis raus (Schrift kann sie nicht), die gehören in die Beschreibung
    t = ''.join(c for c in t if ord(c) < 0x2000).strip()
    if len(t) > 16:                      # in zwei Zeilen umbrechen
        w = t.split(); best = min(range(1, len(w)), key=lambda i: abs(len(' '.join(w[:i])) - len(' '.join(w[i:]))))
        t = ' '.join(w[:best]) + '\n' + ' '.join(w[best:])
    p = aus + name; open(p, 'w').write(t); return p
vf = (f"scale=1080:1920:flags=lanczos,"
      f"drawtext=fontfile={font}:textfile={txt(titel, '.t1')}:fontsize=96:fontcolor=white:borderw=7:bordercolor=black@0.85"
      f":text_align=C:line_spacing=12:x=(w-text_w)/2:y=230:enable='lt(t,2.8)',"
      f"drawtext=fontfile={font}:textfile={txt(schluss, '.t2')}:fontsize=80:fontcolor=white:borderw=7:bordercolor=black@0.85"
      f":text_align=C:line_spacing=12:x=(w-text_w)/2:y=230:enable='gt(t,{dauer - 2.5:.2f})',format=yuv420p")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', roh, '-i', wav, '-vf', vf, '-map', '0:v', '-map', '1:a',
                '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-c:a', 'aac', '-b:a', '160k',
                '-shortest', '-movflags', '+faststart', aus + '.tmp.mp4'], check=True)
os.replace(aus + '.tmp.mp4', aus)
for e in ('.wav', '.t1', '.t2'): os.remove(aus + e)
print('fertig', aus)
