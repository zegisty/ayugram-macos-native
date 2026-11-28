#!/usr/bin/env python3
"""Generate the macOS Night resource using the upstream theme as a base."""

import argparse
import json
from pathlib import Path
import re
import struct
import zipfile
import zlib


ROOT = Path(__file__).resolve().parents[1]
RESOURCE = ROOT / "Telegram/Resources/macos-native.tdesktop-theme"
DECLARATION = re.compile(r"^(\w+):\s*([^;]+);", re.MULTILINE)


def solid_background():
    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data)))

    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(b"\0\x1e\x1e\x20"))
            + chunk(b"IEND", b""))


def theme_colors():
    with zipfile.ZipFile(ROOT / "Telegram/Resources/night-green.tdesktop-theme") as base:
        original = base.read("colors.tdesktop-theme").decode("utf-8")
    overrides = json.loads((ROOT / "tools/macos-native-colors.json").read_text())
    known = dict(DECLARATION.findall(
        (ROOT / "Telegram/lib_ui/ui/colors.palette").read_text()))
    colors = dict(DECLARATION.findall(original))
    unknown = overrides.keys() - (known.keys() | colors.keys())
    if unknown:
        raise ValueError(f"Unknown palette keys: {sorted(unknown)}")
    colors.update(overrides)
    known.update(colors)

    def resolve(key, chain=()):
        if key in chain:
            raise ValueError(f"Circular color reference: {chain + (key,)}")
        value = known[key]
        if re.fullmatch(r"#[0-9a-fA-F]{6}(?:[0-9a-fA-F]{2})?", value):
            return value
        return resolve(value, chain + (key,))

    for key in colors:
        resolve(key)

    def luminance(value):
        rgb = [int(value[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        linear = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4
                  for x in rgb]
        return sum(x * weight for x, weight in zip(linear, (0.2126, 0.7152, 0.0722)))

    for foreground, background in (
        ("windowFg", "windowBg"),
        ("windowSubTextFg", "windowBg"),
        ("placeholderFg", "filterInputInactiveBg"),
        ("dialogsTextFg", "dialogsBg"),
        ("dialogsDateFg", "dialogsBg"),
        ("dialogsNameFgActive", "dialogsBgActive"),
        ("dialogsUnreadFg", "dialogsUnreadBgMuted"),
        ("sideBarTextFg", "sideBarBg"),
        ("historyTextInFg", "msgInBg"),
        ("historyTextOutFg", "msgOutBg"),
        ("msgInDateFg", "msgInBg"),
        ("msgOutDateFg", "msgOutBg"),
    ):
        values = sorted((luminance(resolve(foreground)), luminance(resolve(background))))
        ratio = (values[1] + 0.05) / (values[0] + 0.05)
        if ratio < 4.5:
            raise ValueError(f"Insufficient contrast {foreground}/{background}: {ratio:.2f}")
        print(f"{foreground}/{background}: {ratio:.2f}:1")
    return "\n".join(f"{key}: {value};" for key, value in colors.items()) + "\n"


def generate():
    contents = {
        "colors.tdesktop-theme": theme_colors().encode("utf-8"),
        "background.png": solid_background(),
    }
    with zipfile.ZipFile(RESOURCE, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, data in contents.items():
            info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, data)
    print(f"Generated {RESOURCE}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    generate()
