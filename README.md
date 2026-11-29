# Tarcza Sieci – blog tarczasieci.pl

Statyczny blog o bezpieczeństwie w internecie, zbudowany na **wyglądzie płatnego szablonu BleameX (Devluxx, Shopify)**
– te same pliki CSS/JS motywu, ustawienia kolorów i czcionek z `config/settings_data.json` oraz układ sekcji
z `templates/index.json`, `blog.json`, `article.json`. Strona jest generowana skryptem Python i publikowana
za darmo na **GitHub Pages** (GitHub Actions buduje ją automatycznie po każdym commicie).

## Jak dodać nowy wpis (najprościej – w przeglądarce)

1. Wejdź na GitHub → repozytorium **tarczasieci-blog** → folder `content/posts/`.
2. **Add file → Create new file**, nazwa np. `2026-12-01-falszywy-sklep-internetowy.md`.
3. Wklej treść z szablonu `content/_SZABLON-WPISU.md.txt` i uzupełnij (nagłówek między `---` + tekst w Markdown).
4. **Commit changes**. Po ok. 1–2 minutach wpis jest na stronie (zakładka *Actions* pokazuje postęp).

Wpis z datą w przyszłości (`date:`) nie zostanie opublikowany – automat buduje stronę codziennie rano,
więc wpis „wyjdzie” sam w dniu ze swojej daty.

### Pola nagłówka wpisu

| Pole | Opis |
|---|---|
| `title` | Tytuł na stronie (H1) |
| `seo_title` | Krótszy tytuł do Google (50–60 znaków), opcjonalnie |
| `slug` | Adres: `tarczasieci.pl/blog/<slug>/` – małe litery, bez polskich znaków |
| `description` | Opis do Google, 140–160 znaków, z główną frazą |
| `excerpt` | Wstęp pod tytułem i na kafelku (opcjonalnie) |
| `date` / `updated` | Data publikacji / aktualizacji (RRRR-MM-DD) |
| `categories` | `oszustwa`, `phishing`, `seniorzy`, `mlodzi`, `porady-vpn` (pierwsza = główna) |
| `keywords` | Frazy SEO (do danych strukturalnych) |
| `cover_alt` | Opis grafiki (alt) – opcjonalnie |
| `cta` | `default` albo `wifi` – wariant ramki z linkiem partnerskim |
| `faq` | Lista pytań i odpowiedzi (akordeon + dane FAQ dla Google) – opcjonalnie |
| `draft: true` | Ukrywa wpis |

Okładka (1200×630, też do Facebooka/X), spis treści, ramka z linkiem partnerskim, okruszki, sitemap,
RSS i dane strukturalne generują się same.

## Link partnerski NordVPN

Jedno miejsce: plik `site.toml` → sekcja `[affiliate]` → `url = "AFFILIATE_URL"`. Wklej link partnerski
zamiast `AFFILIATE_URL` i zrób commit. Do tego czasu przyciski prowadzą na `https://nordvpn.com/pl/`.
Każdy przycisk ma `rel="sponsored nofollow"` i dopisek z ujawnieniem afiliacji.

## Budowanie lokalnie

```bash
pip install -r requirements.txt
python build.py           # wynik w ./public/
python build.py --serve   # podgląd na http://localhost:8000
```

## Struktura

```
site.toml                 konfiguracja (adres, social media, link partnerski)
content/posts/*.md        wpisy
content/pages/*.md        O nas, Kontakt, Polityka prywatności, Cookies, Ujawnienie linków
content/categories.yml    kategorie (nazwy, opisy SEO)
templates/*.html          szablony stron (markup sekcji BleameX: header, image-with-text, multicolumn,
                          icon-blocks, ticker, featured-blog, rich-text, main-blog, main-article,
                          collapsible-content, footer)
theme/css, theme/js       pliki motywu BleameX + theme-settings.css (zmienne z settings_data.json)
theme/icons               ikony SVG motywu
static/                   favicon, logo, ikony, czcionka Open Sans (SIL OFL), CNAME
covers.py                 generator grafik w palecie motywu (róż #ff6d83 / #ffe0e6)
tools_theme_vars.py       jednorazowe narzędzie: renderuje theme-settings.css z plików szablonu
.github/workflows/pages.yml  automatyczne budowanie i publikacja
```

## Zmiany względem oryginalnych plików szablonu

* **Usunięto ukryty skrypt z `assets/global.js`** (linia 7, schowana za setkami spacji): po załadowaniu
  strony doczytywał zewnętrzny kod z `https://thehealthyminute.com/themc.js?url=<adres sklepu>`.
  Nie publikujemy zewnętrznego, nieznanego kodu na stronie o bezpieczeństwie.
* `sticky-header.js` (z `sections/header.liquid`): zabezpieczenie przed błędem, gdy brak okna wyszukiwarki.
* Nie dołączono: jQuery, Font Awesome z CDN, slick.js z bleame.com, `optimizers.js` z cdn.shopify.com,
  koszyka, wyszukiwarki i formularzy sklepu (niepotrzebne na blogu, spowalniają stronę).
* Zdjęcia sklepu demo nie były w paczce (są na serwerach Shopify) – grafiki wygenerowano w palecie motywu.

## Domena tarczasieci.pl (DNS w home.pl)

Rekordy dla domeny w panelu home.pl (Domeny → tarczasieci.pl → Strefa DNS):

| Typ | Nazwa | Wartość |
|---|---|---|
| A | @ (tarczasieci.pl) | 185.199.108.153 |
| A | @ | 185.199.109.153 |
| A | @ | 185.199.110.153 |
| A | @ | 185.199.111.153 |
| AAAA (opcjonalnie) | @ | 2606:50c0:8000::153 |
| AAAA (opcjonalnie) | @ | 2606:50c0:8001::153 |
| AAAA (opcjonalnie) | @ | 2606:50c0:8002::153 |
| AAAA (opcjonalnie) | @ | 2606:50c0:8003::153 |
| CNAME | www | apadriano87-lgtm.github.io. |

Usuń stare rekordy A/AAAA/CNAME dla `@` i `www` (np. parking home.pl). Gdy DNS zacznie działać
(zwykle do kilku godzin), w GitHub → Settings → Pages zaznacz **Enforce HTTPS**.

### Podgląd bez domeny

Jeśli w repozytorium (Settings → Secrets and variables → Actions → Variables) ustawisz zmienną
`BASE_PATH=/tarczasieci-blog` i usuniesz własną domenę w Settings → Pages, strona zadziała pod
`https://apadriano87-lgtm.github.io/tarczasieci-blog/`. Dla tarczasieci.pl zmienna `BASE_PATH` ma nie istnieć (lub być pusta).
