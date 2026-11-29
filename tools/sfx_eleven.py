#!/usr/bin/env python3
"""Biblioteca de EFECTOS DE SONIDO reales (ElevenLabs Sound Effects), pedida por el usuario el 29-nov-2026.

Los MP3 viven en `.claude/skills/documental-animado/motor/sfx/<nombre>.mp3`. El motor (`nucleo/audio.py → efecto`) usa el archivo si existe
y, si no, el sonido sintético de siempre. Los nombres coinciden con los que ya usan las escenas (pop, whoosh, destello…), así que todos los
vídeos nuevos suenan con la biblioteca sin tocar ninguna escena. Cada archivo se recorta (silencio inicial y cola) y se le pone fundido.

  python3 tools/sfx_eleven.py generar            → genera los que falten de LIBRERIA (no repite los que ya existen)
  python3 tools/sfx_eleven.py nuevo <nombre> "<prompt en inglés>" <segundos>   → añade uno nuevo a la biblioteca (para un vídeo concreto)
  python3 tools/sfx_eleven.py lista              → qué hay en la biblioteca
Coste: muy bajo (≈ 5 créditos por efecto en la prueba del 29-nov). La clave necesita el permiso «Sound Effects».
"""
import json, subprocess, sys, urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DIR = RAIZ / ".claude/skills/documental-animado/motor/sfx"
sys.path.insert(0, str(RAIZ / ".claude/skills/documental-animado/motor"))
ESTILO = ", crisp and punchy, high quality sound effect for viral short-form videos (TikTok/Reels), clean, no music, no voice"

# nombre: (prompt, segundos). Los nombres existentes sustituyen al sintético; los nuevos quedan disponibles para las escenas.
LIBRERIA = {
    # --- los que más usan las escenas (sustituyen a los sintéticos)
    "pop": ("Very satisfying crisp bubble pop when something appears on screen", 0.5),
    "whoosh": ("Fast punchy swoosh transition with a short deep bass tail", 0.7),
    "destello": ("Bright magical sparkle shimmer, short positive reveal", 0.8),
    "subida": ("Quick rising whoosh swell going up in pitch, building energy", 0.8),
    "bajada": ("Quick descending swoosh going down in pitch, deflating", 0.8),
    "desliz": ("Smooth short slide swipe, card sliding into place", 0.5),
    "golpe": ("Solid punchy thud impact, satisfying hit", 0.5),
    "sello": ("Rubber stamp slam on paper, heavy and satisfying", 0.5),
    "ding": ("Bright crisp notification ding chime", 0.7),
    "campana": ("Single bright bell ding, clear and pleasant", 1.0),
    "burbuja": ("Underwater bubbles rising, short and playful", 0.8),
    "zzz": ("Cartoon snoring sleeping sound, soft and funny", 1.2),
    "bip": ("Short clean electronic beep, digital UI", 0.5),
    "clac": ("Crisp mechanical click clack, satisfying switch", 0.5),
    "barrido": ("Airy sweeping swoosh across the screen, smooth", 0.8),
    "rotulador": ("Marker pen drawing a quick line on paper", 0.7),
    "paso": ("Single soft footstep on a wooden floor", 0.5),
    "zum": ("Fast zoom-in whoosh with a punchy end", 0.6),
    "toc": ("Short wooden knock tap", 0.5),
    "parpadeo": ("Quick cartoon eye blink sound, tiny and cute", 0.5),
    "latido": ("Two deep heartbeats, close and muffled, tense", 1.2),
    "vibra": ("Phone vibrating briefly on a table", 0.8),
    "susurro": ("Short breathy whisper swoosh, eerie and soft", 0.8),
    "puf": ("Cartoon puff of smoke disappearing, poof", 0.6),
    "grillos": ("Crickets chirping at night, short awkward silence moment", 1.5),
    "cuchilla": ("Quick razor blade swipe, clean slice", 0.5),
    "caida": ("Cartoon falling whistle ending in a soft thud", 1.0),
    "boing": ("Cartoon spring boing, bouncy and funny", 0.6),
    "salto": ("Quick cartoon jump swoosh upwards", 0.5),
    "palomita": ("Satisfying checkmark tick confirmation chime", 0.6),
    "nota": ("Single pleasant musical pluck note, positive", 0.6),
    "pajaros": ("Morning birds chirping briefly, bright", 1.5),
    "motor": ("Car engine revving briefly", 1.2),
    "hoja": ("Paper sheet flip, crisp page turn", 0.5),
    "pagina": ("Book page turning, crisp paper", 0.6),
    "giro": ("Fast spinning whoosh rotation", 0.7),
    "noti": ("Modern smartphone notification sound, bright and short", 0.6),
    "mensaje": ("Message sent swoosh, short and satisfying", 0.6),
    "alarma": ("Alarm clock beeping quickly, urgent", 1.2),
    "cristal": ("Glass clink, bright and clean", 0.6),
    "vapor": ("Short steam hiss puff", 0.8),
    "gota": ("Single water drop plop, crisp", 0.5),
    "electrico": ("Short electric zap crackle", 0.6),
    "glitch": ("Short digital glitch stutter, modern edit transition", 0.6),
    "flash": ("Camera shutter click with a flash pop", 0.5),
    "zumbido": ("Mosquito buzzing flying past close to the ear", 1.2),
    "chispa": ("Small electric spark crackle", 0.5),
    "ola": ("Short ocean wave whoosh crashing softly", 1.2),
    "viento": ("Short gust of wind whoosh", 1.0),
    "plaf": ("Cartoon splat, comedic slap landing", 0.5),
    "salida": ("Quick exit swoosh, object flying away", 0.6),
    # --- nuevos de estilo viral (las escenas pueden usarlos por nombre)
    "impacto": ("Deep cinematic boom hit with sub bass, dramatic reveal impact", 1.5),
    "riser": ("Short tension riser building quickly into a cut, cinematic suspense", 1.5),
    "disco_rayado": ("Record scratch freeze moment, comedic stop", 0.7),
    "caja_registradora": ("Cash register ka-ching, bright", 0.9),
    "correcto": ("Game show correct answer chime, bright and rewarding", 1.0),
    "error": ("Game show wrong answer buzzer, short and funny", 0.8),
    "tension": ("Low tense horror drone swell with a faint creak, suspense stinger", 2.0),
    "puerta": ("Old wooden door creaking open slowly", 1.5),
    "redoble": ("Short drum roll building up, ending with a cymbal hit", 2.0),
    "aplauso": ("Short burst of crowd applause and cheering", 1.5),
    "tecleo": ("Fast keyboard typing clicks", 1.0),
    "reloj": ("Clock ticking, tick tock", 1.5),
    "revelacion": ("Magical reveal whoosh into a bright shimmer", 1.2),
    "ups": ("Comedic cartoon oops slide whistle down", 0.8),
    "moneda": ("Video game coin collect sound, bright", 0.5),
    "nivel": ("Video game level up jingle, short", 1.2),
    "trueno": ("Distant thunder rumble, short", 2.0),
    "camara_lenta": ("Slow motion whoosh, time slowing down effect", 1.5),
    # --- VARIANTES (usuario, 29-nov): el motor alterna entre <nombre>.mp3 y <nombre>__N.mp3 para que no suene siempre igual
    "whoosh__2": ("Airy light whoosh pass-by, quick and smooth", 0.6),
    "whoosh__3": ("Heavy cinematic whoosh with a deep low-end rumble", 0.9),
    "whoosh__4": ("Snappy whip swoosh, very fast and sharp", 0.5),
    "whoosh__5": ("Reverse whoosh swelling into a soft hit", 0.9),
    "zum__2": ("Zoom-in whoosh that ends in a tight punchy click", 0.6),
    "zum__3": ("Fast camera zoom swoosh with a bass drop end", 0.7),
    "barrido__2": ("Soft airy sweep from left to right, gentle", 0.7),
    "barrido__3": ("Shimmering wind sweep transition, bright", 0.8),
    "desliz__2": ("Paper card sliding on a table, short", 0.5),
    "desliz__3": ("Smooth glossy UI panel slide in", 0.5),
    "pop__2": ("Small cute pop, light and bouncy", 0.5),
    "pop__3": ("Deeper juicy pop, satisfying and round", 0.5),
    "pop__4": ("Tiny bubble wrap pop, crisp", 0.5),
    "destello__2": ("Short glittery twinkle, magical", 0.7),
    "destello__3": ("Bright shine ping with a soft shimmer tail", 0.8),
    "golpe__2": ("Punchy cartoon bonk hit", 0.5),
    "golpe__3": ("Deep heavy body thump impact", 0.6),
    "impacto__2": ("Short trailer boom hit with metallic ring", 1.2),
    "impacto__3": ("Punchy bass drop impact, modern edit", 1.0),
    "subida__2": ("Short bright riser swell going up quickly", 0.8),
    "subida__3": ("Playful cartoon slide whistle going up", 0.7),
    "bajada__2": ("Cartoon slide whistle going down, comedic", 0.7),
    "ding__2": ("Soft glassy ding, pleasant notification", 0.7),
    "ding__3": ("Double ding chime, bright and positive", 0.8),
    "sello__2": ("Heavy stamp thud with a paper rustle", 0.5),
    "revelacion__2": ("Shimmering reveal swell ending in a bright sparkle", 1.2),
    "riser__2": ("Quick suspense riser with a whoosh into silence", 1.2),
    "clac__2": ("Satisfying mechanical switch click", 0.5),
    "noti__2": ("Different smartphone notification ping, short and modern", 0.6),
    "correcto__2": ("Short bright success chime, rewarding", 0.8),
    "tension__2": ("Eerie low drone with a faint breathy whisper, horror", 1.8),
    "latido__2": ("Fast nervous heartbeat, three quick beats", 1.0),
}


def clave():
    from nucleo.rutas import clave_eleven
    return clave_eleven()


def recortar(mp3):
    """Quita silencio inicial y la cola por debajo de −45 dB, y pone fundido de 15 ms (los efectos son eventos cortos, sin colas largas)."""
    tmp = mp3.with_suffix(".tmp.mp3")
    filtro = ("silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.005,areverse,"
              "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.02,areverse,afade=t=out:st=0:d=0.015:curve=tri")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp3), "-af", filtro.replace(",afade=t=out:st=0:d=0.015:curve=tri", ""), "-b:a", "160k", str(tmp)], check=True)
    tmp.replace(mp3)


def generar_uno(nombre, prompt, seg):
    DIR.mkdir(parents=True, exist_ok=True); sal = DIR / f"{nombre}.mp3"
    body = dict(text=prompt + ESTILO, duration_seconds=max(.5, float(seg)), prompt_influence=.5)
    req = urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128", data=json.dumps(body).encode(),
                                 headers={"xi-api-key": clave(), "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r: sal.write_bytes(r.read())
    recortar(sal)
    idx = DIR / "indice.json"; d = json.loads(idx.read_text(encoding="utf-8")) if idx.exists() else {}
    d[nombre] = dict(prompt=prompt, segundos=seg); idx.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    print("ok", nombre)


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(1)
    if a[0] == "generar":
        for n, (p, s) in LIBRERIA.items():
            if not (DIR / f"{n}.mp3").exists():
                try: generar_uno(n, p, s)
                except Exception as e: print("FALLO", n, e)
    elif a[0] == "nuevo": generar_uno(a[1], a[2], float(a[3]))
    elif a[0] == "lista": print(sorted(p.stem for p in DIR.glob("*.mp3")))
    else: print(__doc__); sys.exit(1)
