"""Jednorazowe narzędzie: renderuje zmienne CSS z layout/theme.liquid + config/settings_data.json
szablonu BleameX (Shopify) do theme/css/theme-settings.css, tak jak robi to Shopify.
Użycie: python3 tools_theme_vars.py /ścieżka/do/rozpakowanego/szablonu"""
import json, re, sys
from pathlib import Path
from liquid import Environment

src = Path(sys.argv[1] if len(sys.argv) > 1 else "../template")
layout = (src / "layout/theme.liquid").read_text(encoding="utf-8")
block = layout[layout.index("{% for scheme in settings.color_schemes"):layout.index("{% endstyle %}")]
data = json.loads(re.sub(r"/\*.*?\*/", "", (src / "config/settings_data.json").read_text(), flags=re.S))["current"]


def Color(hx):
    hx = hx.lstrip("#")
    r, g, b = (int(hx[i:i + 2], 16) for i in (0, 2, 4))
    return dict(red=r, green=g, blue=b, rgb=f"{r} {g} {b}", hex="#" + hx.lower())


# kolor wypisywany bezpośrednio ({{ scheme.settings.background }}) -> wartość hex
block = block.replace("{{ scheme.settings.background }}", "{{ scheme.settings.background.hex }}")

schemes = []
for sid, sc in data["color_schemes"].items():
    st = {k: (Color(v) if isinstance(v, str) and v.startswith("#") else v) for k, v in sc["settings"].items()}
    schemes.append({"id": sid, "settings": st})
settings = dict(data)
settings["color_schemes"] = schemes
# czcionki: open_sans_n4 / open_sans_n7 (Shopify font library) -> lokalny Open Sans
settings["type_body_font"] = {"family": '"Open Sans"', "fallback_families": "sans-serif", "style": "normal", "weight": 400}
settings["type_header_font"] = {"family": '"Open Sans"', "fallback_families": "sans-serif", "style": "normal", "weight": 700}
for k in ["media_padding", "popup_border_thickness", "popup_border_opacity", "popup_corner_radius", "popup_shadow_opacity",
          "popup_shadow_horizontal_offset", "popup_shadow_vertical_offset", "popup_shadow_blur", "drawer_border_thickness",
          "drawer_border_opacity", "drawer_shadow_opacity", "drawer_shadow_horizontal_offset",
          "drawer_shadow_vertical_offset", "drawer_shadow_blur"]:
    settings.setdefault(k, 0)

css = Environment().parse(block).render({"settings": settings, "scheme_classes": ""})
css = re.sub(r"\n\s*\n+", "\n", css)
head = ("/* Zmienne motywu BleameX wygenerowane z layout/theme.liquid + config/settings_data.json\n"
        "   (odpowiednik bloku {% style %} renderowanego przez Shopify). */\n"
        "@font-face{font-family:\"Open Sans\";src:url(/fonts/open-sans.woff2) format(\"woff2\");font-weight:300 800;font-style:normal;font-display:swap}\n")
out = Path(__file__).parent / "theme/css/theme-settings.css"
out.write_text(head + css.replace("body, .color-", "body, .color-"), encoding="utf-8")
print("zapisano", out, len(css))
