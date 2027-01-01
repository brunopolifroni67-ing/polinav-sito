# -*- coding: utf-8 -*-
"""Prepara i video per il sito: versione leggera (1280x720), copertina e sottotitoli in video/.

Uso:  python3 strumenti/prepara_video.py CARTELLA_MONTAGGI SITO [nome ...]

CARTELLA_MONTAGGI contiene i file finiti «III.xx - Video nn - Titolo.mp4» e i .srt con lo stesso nome.
Serve ffmpeg. Stampa durata e peso: la durata va scritta in VIDEO dentro genera_sito.py.
"""
import glob
import os
import re
import subprocess
import sys

# nome sul sito: (scheda, video, secondo della copertina)
COPERTINE = {
    # III.01, III.03, III.04, III.05, III.12 e III.13: solo nell'app, i file non vanno in questo repository (pubblico)
    "iii01-01": ("III.01", "01", 71), "iii01-02": ("III.01", "02", 66),
    "iii03-01": ("III.03", "01", 26), "iii03-02": ("III.03", "02", 82),
    "iii04-01": ("III.04", "01", 87), "iii05-01": ("III.05", "01", 109),
    "iii12-01": ("III.12", "01", 88), "iii13-01": ("III.13", "01", 44),
    # III.06 e III.07: solo nell'app, i file non vanno in questo repository (pubblico)
    "iii06-01": ("III.06", "01", 83), "iii06-02": ("III.06", "02", 43), "iii06-03": ("III.06", "03", 63),
    "iii07-01": ("III.07", "01", 67), "iii07-02": ("III.07", "02", 52), "iii07-03": ("III.07", "03", 55),
    "iii08-01": ("III.08", "01", 45), "iii08-02": ("III.08", "02", 77),
    "iii09-01": ("III.09", "01", 101), "iii09-02": ("III.09", "02", 93),
    "iii10-01": ("III.10", "01", 61), "iii10-02": ("III.10", "02", 45), "iii10-03": ("III.10", "03", 61),
    "iii11-01": ("III.11", "01", 69), "iii11-02": ("III.11", "02", 93),
    "iii11-03": ("III.11", "03", 110), "iii11-04": ("III.11", "04", 72),
    # IV.04, IV.06, IV.10 e IV.11: solo nell'app, i file non vanno in questo repository (pubblico)
    "iv04-01": ("IV.04", "01", 62), "iv06-01": ("IV.06", "01", 90),
    "iv10-01": ("IV.10", "01", 95), "iv11-01": ("IV.11", "01", 73),
    "iv04-02": ("IV.04", "02", 97), "iv04-03": ("IV.04", "03", 47), "iv06-02": ("IV.06", "02", 107),
    "iv10-02": ("IV.10", "02", 64), "iv11-02": ("IV.11", "02", 101),
    # IV.09: solo nell'app, i file non vanno in questo repository (pubblico)
    "iv09-01": ("IV.09", "01", 62), "iv09-02": ("IV.09", "02", 34), "iv09-03": ("IV.09", "03", 95),
    "iv09-04": ("IV.09", "04", 94), "iv09-05": ("IV.09", "05", 52), "iv09-06": ("IV.09", "06", 87),
    "iv09-07": ("IV.09", "07", 86), "iv09-08": ("IV.09", "08", 58), "iv09-09": ("IV.09", "09", 64),
}


def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)


def main(mont, sito, nomi):
    out = os.path.join(sito, "video")
    os.makedirs(out, exist_ok=True)
    for n in nomi or COPERTINE:
        sch, num, sec = COPERTINE[n]
        f = glob.glob(os.path.join(mont, f"{sch} - Video {num} - *.mp4"))
        if not f:
            print(n, "manca")
            continue
        f = f[0]
        base = os.path.join(out, n)
        if not os.environ.get("SOLO_COPERTINE"):
            ff("-i", f, "-map", "0:v", "-map", "0:a", "-vf", "scale=1280:720:flags=lanczos", "-c:v", "libx264",
               "-preset", "veryfast", "-crf", "24", "-profile:v", "high", "-pix_fmt", "yuv420p",
               "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", base + "_.mp4")
            os.replace(base + "_.mp4", base + ".mp4")
            t = open(f[:-4] + ".srt", encoding="utf-8-sig").read().replace("\r\n", "\n")
            t = re.sub(r"(\d\d:\d\d:\d\d),(\d\d\d)", r"\1.\2", t)
            open(base + ".vtt", "w", encoding="utf-8", newline="\n").write("WEBVTT\n\n" + t.strip() + "\n")
        ff("-ss", str(sec), "-i", f, "-frames:v", "1", "-vf", "scale=1280:720:flags=lanczos", "-q:v", "4", base + ".jpg")
        s = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                 capture_output=True, text=True).stdout)
        peso = os.path.getsize(base + ".mp4") / 1e6 if os.path.exists(base + ".mp4") else 0
        print(f"{n}  {int(round(s)) // 60}:{int(round(s)) % 60:02d}  {peso:.1f} MB")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
