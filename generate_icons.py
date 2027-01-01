from PIL import Image, ImageDraw
from pathlib import Path

ROOT = Path("android/app/src/main/res")
SOURCE = Path("assets/icon.png")
BACKGROUND = "#08051f"

if not SOURCE.exists():
    raise FileNotFoundError("Не найден assets/icon.png")

original = Image.open(SOURCE).convert("RGBA")

# Делаем квадратную основу
side = min(original.size)
left = (original.width - side) // 2
top = (original.height - side) // 2
original = original.crop((left, top, left + side, top + side))

# Android density: legacy icon 48dp, adaptive icon 108dp
densities = {
    "mdpi": 1,
    "hdpi": 1.5,
    "xhdpi": 2,
    "xxhdpi": 3,
    "xxxhdpi": 4
}

for density, scale in densities.items():
    folder = ROOT / f"mipmap-{density}"
    folder.mkdir(parents=True, exist_ok=True)

    # Обычная иконка
    size = round(48 * scale)
    icon = original.resize((size, size), Image.Resampling.LANCZOS)
    icon.save(folder / "ic_launcher.png")

    # Круглая иконка
    round_icon = icon.copy()
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, size - 1, size - 1), fill=255)
    round_icon.putalpha(mask)
    round_icon.save(folder / "ic_launcher_round.png")

    # Передний слой адаптивной иконки
    adaptive_size = round(108 * scale)
    foreground = original.resize(
        (adaptive_size, adaptive_size),
        Image.Resampling.LANCZOS
    )
    foreground.save(folder / "ic_launcher_foreground.png")

# Цвет фона адаптивной иконки
values = ROOT / "values"
values.mkdir(parents=True, exist_ok=True)

(values / "colors.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<resources>\n'
    f'    <color name="ic_launcher_background">{BACKGROUND}</color>\n'
    '</resources>\n',
    encoding="utf-8"
)

# Конфигурация Adaptive Icons
adaptive_dir = ROOT / "mipmap-anydpi-v26"
adaptive_dir.mkdir(parents=True, exist_ok=True)

adaptive_xml = '''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@color/ic_launcher_background"/>
    <foreground android:drawable="@mipmap/ic_launcher_foreground"/>
</adaptive-icon>
'''

(adaptive_dir / "ic_launcher.xml").write_text(adaptive_xml, encoding="utf-8")
(adaptive_dir / "ic_launcher_round.xml").write_text(adaptive_xml, encoding="utf-8")

# Название приложения
strings = values / "strings.xml"
content = strings.read_text(encoding="utf-8")

import re
content = re.sub(
    r'(<string name="(?:app_name|title_activity_main)">).*?(</string>)',
    r'\g<1>Friend-Catch\2',
    content
)
strings.write_text(content, encoding="utf-8")

print("Успешно! Android-иконки Friend-Catch созданы.")
print("Созданы 5 плотностей, круглые и адаптивные иконки.")
print("Название приложения: Friend-Catch")
