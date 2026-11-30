#!/usr/bin/env python3
"""Empaqueta Spyrex (el kit que se vende): solo animación + voz, sin nada personal del canal.

  python3 tools/empaquetar_spyrex.py            → build/spyrex/spyrex/ (carpeta) y build/spyrex.zip

Toma el motor VIVO de .claude/skills/documental-animado (así cada mejora del kit entra en la siguiente versión) y le pone encima los
archivos propios del producto (producto/spyrex/: SKILL.md, LEEME.md, LICENCIA.txt, kit.json, perfil.ejemplo.json, requirements.txt).
Fuera: distribución, automatización, ideas, aprendizaje, lotes, la portada «POR ESO.TV» (pasa a perfil.json → etiqueta_portada,
vacía por defecto), la voz del canal, los motores horizontal / premium / kit2 y el outro antiguo.
"""
import json, re, shutil, sys, zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
KIT = RAIZ / ".claude/skills/documental-animado"
PROD = RAIZ / "producto/spyrex"
OUT = RAIZ / "build/spyrex"
DST = OUT / "spyrex"
EJEMPLO = RAIZ / "documentales/24-paralisis-sueno"

IGNORA = shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store", "._*")


def copia(rel, dst_rel=None, **kw):
    s, d = KIT / rel, DST / (dst_rel or rel)
    d.parent.mkdir(parents=True, exist_ok=True)
    if s.is_dir(): shutil.copytree(s, d, ignore=IGNORA, **kw)
    else: shutil.copy2(s, d)


def parchea(rel, pares, obligatorio=True):
    p = DST / rel; t = p.read_text(encoding="utf-8")
    for a, b in pares:
        if a not in t:
            if obligatorio: sys.exit(f"empaquetar: no encuentro el texto a cambiar en {rel}: {a[:70]!r}")
            continue
        t = t.replace(a, b)
    p.write_text(t, encoding="utf-8")


def main():
    if DST.exists(): shutil.rmtree(DST)
    DST.mkdir(parents=True)

    # 1 · motor
    copia("motor/nucleo"); copia("motor/herramientas"); copia("motor/sfx"); copia("motor/marca/LEEME.txt")
    copia("motor/variantes/vertical")
    (DST / "motor/variantes/vertical/outro.py").unlink()
    (DST / "motor/variantes/vertical/escenas_aura.py").unlink(missing_ok=True)      # módulo de un cliente
    copia("motor/variantes/documental/vendor/countries-50m.json")
    for f in ("instalar.sh", "instalar.ps1", "instalar.py", "voz_ia.py"): copia(f"instalar/{f}")
    copia("env.ejemplo")

    # 2 · archivos propios del producto
    for f in ("SKILL.md", "LEEME.md", "LICENCIA.txt", "perfil.ejemplo.json", "requirements.txt"):
        shutil.copy2(PROD / f, DST / f)
    shutil.copy2(PROD / "kit.json", DST / "instalar/kit.json")

    # 3 · portada: la etiqueta sale de perfil.json (vacía = sin etiqueta)
    parchea("motor/variantes/vertical/motor.py", [
        ('from nucleo.compositor import tramar, hex_rgb                     # noqa: E402\n',
         'from nucleo.compositor import tramar, hex_rgb                     # noqa: E402\n'
         'from nucleo.rutas import perfil as _perfil_kit                     # noqa: E402\n'),
        ('etiqueta morada «POR ESO.TV» + título en 1–2 líneas, blanco, muy grueso, sobre placa oscura con borde morado',
         'etiqueta amarilla (perfil.json → etiqueta_portada; vacía = sin etiqueta) + título en 1–2 líneas, blanco, muy grueso, sobre placa oscura con borde amarillo'),
        ('# Marca del canal (30-nov, rebranding a «Por Eso.TV»): morado del logo, texto blanco en la etiqueta de la portada\n'
         'ACENTO_PORTADA, TINTA_ETIQUETA = "#A855F7", "#FFFFFF"\n',
         '# Colores de la portada: acento (borde y etiqueta) y texto de la etiqueta\n'
         'ACENTO_PORTADA, TINTA_ETIQUETA = "#FFD23F", "#0A0E1A"\n'),
        ('        tag = "POR ESO.TV"; ft = self.F["portada_tag"]; tw = ancho(tag, ft) + 40; ty = yc - h / 2\n',
         '        tag = str(_perfil_kit().get("etiqueta_portada") or "").strip().upper()\n'
         '        if not tag: return\n'
         '        ft = self.F["portada_tag"]; tw = ancho(tag, ft) + 40; ty = yc - h / 2\n'),
        ('PORTADA FIJA del canal (usuario, 29-nov)', 'PORTADA FIJA'),
        ('try:                                                            # vídeos de clientes (no va en el kit Spyrex)\n'
         '    from escenas_aura import instalar as _inst_aura      # noqa: E402\n'
         '    _inst_aura(Vertical, globals())\n'
         'except ImportError:\n'
         '    pass\n', ''),
    ])
    parchea("motor/nucleo/audio.py", [(": tools/sfx_eleven.py", "")], obligatorio=False)

    # 4 · instalador: carpeta propia (no la de otros kits) y uv también para Linux
    for f in ("instalar/instalar.py", "instalar/voz_ia.py", "instalar/instalar.sh", "instalar/instalar.ps1"):
        p = DST / f; t = p.read_text(encoding="utf-8")
        t = t.replace(".club-videos", ".spyrex-kit").replace("club-videos/1.0", "spyrex/1.0")
        t = t.replace("skills de video del Club", "skills de vídeo").replace("otra skill del Club", "otra skill")
        p.write_text(t, encoding="utf-8")
    parchea("instalar/instalar.sh", [
        ('# Instalador automático de la skill · Mac (en Windows', '# Instalador automático de la skill · Mac y Linux (en Windows'),
        ('  case "$(uname -m)" in arm64|aarch64) A=aarch64 ;; *) A=x86_64 ;; esac\n',
         '  case "$(uname -m)" in arm64|aarch64) A=aarch64 ;; *) A=x86_64 ;; esac\n'
         '  case "$(uname -s)" in Darwin) OS=apple-darwin ;; *) OS=unknown-linux-gnu ;; esac\n'),
        ('uv-$A-apple-darwin.tar.gz', 'uv-$A-$OS.tar.gz'),
    ])
    parchea("instalar/voz_ia.py", [("(voz_propia.py)", "(no incluido en Spyrex)")], obligatorio=False)
    parchea("instalar/instalar.py", [
        ("--clave <SU_API_KEY>   (o --sin-ia)\")", "--clave <SU_API_KEY>\")"),
        ("        di(f\"  · grabada:  {PYq} \\\"{ruta(DESTINO / 'instalar/voz_propia.py')}\\\" <proyecto> <archivo de audio>\")\n", ""),
    ])

    # 5 · ejemplo completo (voz incluida: la prueba completa no gasta créditos)
    ej = DST / "ejemplos/paralisis-sueno"; (ej / "audio").mkdir(parents=True)
    g = json.loads((EJEMPLO / "guion.json").read_text(encoding="utf-8"))
    for k in ("experimento",): g.pop(k, None)
    g["final_enlazado"] = False            # la toma del ejemplo es anterior al final enlazado: así «armar» no llama a ElevenLabs
    (ej / "guion.json").write_text(json.dumps(g, ensure_ascii=False, indent=1), encoding="utf-8")
    for f in ("palabras.json", "audio-info.json", "voz-verificacion.json", "audio/toma.json", "audio/toma.mp3"):
        if (EJEMPLO / f).exists(): shutil.copy2(EJEMPLO / f, ej / f)

    for f in ej.rglob("*.json"):
        f.write_text(f.read_text(encoding="utf-8").replace("851ejYcv2BoNPjrkw93G", "voz-del-ejemplo"), encoding="utf-8")

    # 6 · comprobaciones: nada personal dentro
    malas = re.compile(r"TE LO CUENTO|telocuentobro|POR ESO\.TV|851ejYcv2BoNPjrkw93G|zapatero|zapatoia|Metricool|ppgoncar", re.I)
    for p in DST.rglob("*"):
        if p.is_file() and p.suffix in (".py", ".md", ".json", ".txt", ".sh", ".ps1"):
            for i, ln in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                if malas.search(ln) and not (p.name == "LEEME.md" and "poreso.tv" in ln.lower()):
                    sys.exit(f"empaquetar: dato personal en {p.relative_to(DST)}:{i}: {ln.strip()[:90]}")

    # 7 · zip
    z = OUT.parent / "spyrex.zip"
    if z.exists(): z.unlink()
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(DST.rglob("*")):
            if p.is_file(): zf.write(p, p.relative_to(OUT))
    n = sum(1 for p in DST.rglob("*") if p.is_file())
    print(f"Spyrex listo: {DST.relative_to(RAIZ)} ({n} archivos) · {z.relative_to(RAIZ)} ({z.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
