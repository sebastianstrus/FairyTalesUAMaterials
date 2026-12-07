# Світ Казок – materiały na Instagram

Katalog online: **https://sebastianstrus.github.io/FairyTalesUAMaterials/** – podgląd rolek, pobieranie plików
oraz przyciski „Kopiuj opis” i „Kopiuj linki” (bezpośrednie adresy JPG i MP4, np. do Buffer).

Materiały do publikacji bajek z aplikacji „Світ Казок” (Reels / Stories / posty).

| Folder / plik | Zawartość |
|---|---|
| `graphics/ua1.png` … `graphics/ua1000.png` | Grafiki 1080×1920: ikona i nazwa aplikacji, zachęta do pobrania, tytuł, ilustracja, tekst bajki |
| `graphics/template.png` | Pusty szablon (bez tytułu, ilustracji i tekstu) |
| `audio/ua1.mp3` … `audio/ua1000.mp3` | Czytane bajki; numer pliku odpowiada numerowi grafiki |
| `posts/uaN.jpg` | Post na Instagram 1080×1350 (4:5): nagłówek, tytuł, ilustracja, pod nią tekst bajki |
| `reels/uaN.mp4` | Rolka 1080×1920 (9:16): ta sama treść co post, pasek postępu i całe nagranie bajki; H.264 + AAC, 30 fps |
| `captions/uaN.txt` | Opis pod post / rolkę: tytuł, tekst bajki, zachęta, hashtagi |
| `render_posts.py` | Skrypt generujący grafiki 9:16 z `graphics/` |
| `instagram.py` | Skrypt generujący posty, rolki, opisy i `catalog.js` |
| `index.html`, `style.css`, `library.js`, `catalog.js`, `assets/` | Katalog do przeglądania, pobierania i kopiowania linków/opisów |

## Generowanie grafik

Wymaga Pythona 3 z Pillow (`pip3 install pillow`) i macOS (czcionka SF Rounded).
Teksty, ilustracje i ikona są czytane z projektu aplikacji (domyślnie `~/Desktop/FairyTalesUA`,
inną ścieżkę można podać w zmiennej `FAIRYTALES_APP`).

```bash
python3 render_posts.py template      # pusty szablon
python3 render_posts.py story ua1     # jedna bajka
python3 render_posts.py all           # wszystkie 1000
```

Kolory i układ (`LAYOUT`) są zdefiniowane na początku skryptu. Liczba bajek w zachęcie (`CTA`) jest liczona automatycznie z aplikacji.

## Posty i rolki na Instagram

Wymaga dodatkowo `ffmpeg` (`brew install ffmpeg`).

```bash
python3 instagram.py all              # posty, rolki i opisy dla wszystkich bajek
python3 instagram.py posts ua1 ua2    # tylko posty wybranych bajek
python3 instagram.py reels ua1        # tylko rolka
python3 instagram.py captions         # tylko opisy
```

- **Post 4:5** to maksymalna wysokość posta w feedzie. Ważne elementy trzymają się środkowych
  1012 px szerokości, więc siatka profilu (kadr 3:4) niczego nie ucina.
- **Kompresja:** posty i okładki to JPG o jakości 80 (ok. 0,3 MB), rolki H.264 (CRF 26, klatka kluczowa co 60 s, ok. 0,9 MB) z dźwiękiem AAC 48 kb/s mono – źródłowe nagrania mają 32 kb/s mono, więc nic nie tracą.
- **Rolka 9:16** ma całe nagranie (najdłuższe ok. 2:12, Reels pozwala do 3 min).
  Treść kończy się nad dolnym podpisem i poniżej górnego paska interfejsu Instagrama.

## Hosting (GitHub Pages)

Katalog i pliki publikuje workflow `.github/workflows/pages.yml` przy każdym pushu na `main`.
Na stronę trafiają tylko `index.html`, `assets/`, `posts/`, `reels/` i `captions/` (ok. 0,9 GB) –
`graphics/` i `audio/` zostają tylko w repozytorium, bo limit strony GitHub Pages to 1 GB.

Jednorazowo: **Settings → Pages → Build and deployment → Source: GitHub Actions**, potem
**Actions → Deploy catalog to Pages → Run workflow**.

Bezpośrednie adresy plików (do Buffer):
`https://sebastianstrus.github.io/FairyTalesUAMaterials/posts/ua1.jpg`,
`https://sebastianstrus.github.io/FairyTalesUAMaterials/reels/ua1.mp4`.
