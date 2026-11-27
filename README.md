# Світ Казок – materiały na Instagram

Materiały do publikacji bajek z aplikacji „Світ Казок” (Reels / Stories / posty).

| Folder / plik | Zawartość |
|---|---|
| `graphics/ua1.png` … `graphics/ua320.png` | Grafiki 1080×1920: ikona i nazwa aplikacji, zachęta do pobrania, tytuł, ilustracja, tekst bajki |
| `graphics/template.png` | Pusty szablon (bez tytułu, ilustracji i tekstu) |
| `audio/ua1.mp3` … `audio/ua320.mp3` | Czytane bajki; numer pliku odpowiada numerowi grafiki |
| `render_posts.py` | Skrypt generujący grafiki |

## Generowanie grafik

Wymaga Pythona 3 z Pillow (`pip3 install pillow`) i macOS (czcionka SF Rounded).
Teksty, ilustracje i ikona są czytane z projektu aplikacji (domyślnie `~/Desktop/FairyTalesUA`,
inną ścieżkę można podać w zmiennej `FAIRYTALES_APP`).

```bash
python3 render_posts.py template      # pusty szablon
python3 render_posts.py story ua1     # jedna bajka
python3 render_posts.py all           # wszystkie 320
```

Kolory, układ (`LAYOUT`) i tekst zachęty (`CTA`) są zdefiniowane na początku skryptu.
