# PyInstaller spec for the Linux .deb (driven by scripts/build_deb.sh).
#
# Why a spec and not command-line flags: PyInstaller has no flag to leave a
# library out of the bundle, and one has to be left out.
#
# PyInstaller follows sounddevice to libportaudio.so.2 and from there to
# libasound.so.2 and libjack.so.0, and copies the BUILD machine's versions into
# the executable. At runtime the frozen app then talks to the bundled
# libasound, which loads plugins from the TARGET machine's
# /usr/lib/x86_64-linux-gnu/alsa-lib. Those plugins are built against the
# target's own libasound: Ubuntu 26.04's pipewire/pulse plugins need
# ALSA_1.2.15, a bundle built on 24.04 carries 1.2.11, so the plugins fail to
# load and PortAudio is left with only raw hw: devices -- no "pipewire",
# "pulse" or "default" -- and the app dies with
# "No input device matching 'default'".
#
# Leaving these three out makes the app use the system copies, which always
# match the system's plugins on any release. libportaudio2 is already a
# package Depends (and so is libasound2*, via it).
#
# Build this on the OLDEST release the .deb must run on (24.04): a frozen
# binary needs a glibc at least as new as the one it was linked against, so a
# 24.04 build runs on 24.04 and 26.04, but not the other way round.
import os

ROOT = os.environ["MA_ROOT"]

# soname prefixes that must come from the system, not the bundle
SYSTEM_LIBS = ("libasound.so", "libportaudio.so", "libjack.so")

from PyInstaller.utils.hooks import collect_all

ort_datas, ort_binaries, ort_hidden = collect_all("onnxruntime")

a = Analysis(
    [os.path.join(ROOT, "scripts", "run_assassin_live.py")],
    pathex=[ROOT],
    binaries=ort_binaries,
    datas=ort_datas + [
        (os.path.join(ROOT, "assassin_live/ui/assets", n), ".")
        for n in ("icon.png", "icon_32.png", "icon_48.png", "icon_64.png")
    ],
    hiddenimports=ort_hidden + ["tkinter"],
    hookspath=[],
    runtime_hooks=[],
    excludes=[],
)

a.binaries = [b for b in a.binaries
              if not os.path.basename(b[0]).startswith(SYSTEM_LIBS)]

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="music-assassin-live",
    console=True,
)
