# Tarcza Sieci – zasady pisania wpisów SEO

Dotyczy każdego nowego wpisu z backlogu [`keywords.md`](keywords.md). Jeden wpis = **jedna 3-wyrazowa fraza główna** (kolumna „Fraza”). Rytm: 1 wpis co 3 dni.

## 1. Przed pisaniem

1. Weź pierwszy wiersz ze statusem `todo` z `keywords.md`.
2. Sprawdź podpowiedzi Google dla frazy (warianty → nagłówki H2/H3 i pytania FAQ) i przejrzyj top 5 wyników: czego brakuje konkurencji, czego czytelnik szuka (intencja).
3. Upewnij się, że fraza nie jest frazą główną ani poboczną istniejącego wpisu (pole `keywords:` w `content/posts/*.md`). Jeśli jest – rozbuduj tamten wpis zamiast pisać nowy.

## 2. Długość, język, styl

- **1000–1400 słów** po polsku (bez front matter). Krótkie akapity (2–4 zdania), listy, pogrubienia najważniejszych rad.
- Głos marki **Tarcza Sieci**: przyjaźnie, konkretnie, bez straszenia i bez żargonu. Pisz do „Ty”. Każdy wpis ma być zrozumiały i dla nastolatka, i dla seniora – trudne słowo (np. „phishing”, „2FA”) wyjaśnij w jednym zdaniu przy pierwszym użyciu.
- Praktyka ponad teorię: lista kroków „co zrobić teraz”, „po czym poznać”, „jak się zabezpieczyć”.
- Otwarcie: krótka historia-scenariusz (imię bez nazwiska) **z dopiskiem kursywą**, że to przykładowy scenariusz złożony z typowych elementów oszustwa – tak jak w istniejących wpisach.

## 3. Fraza główna – gdzie musi być

| Miejsce | Pole / element | Zasada |
|---|---|---|
| Tytuł SEO | `seo_title` | fraza możliwie na początku; ≤ 58 znaków (strona dokleja „ \| Tarcza Sieci”) |
| H1 | `title` | zawiera frazę; może być dłuższy i bardziej „ludzki” niż `seo_title` |
| Pierwsze 100 słów | treść | fraza dosłownie, w naturalnym zdaniu |
| Adres | `slug` | slug z backlogu: małe litery, bez polskich znaków, myślniki |
| Opis | `description` | fraza + korzyść/wezwanie; 120–155 znaków |
| Co najmniej jeden H2 | `## …` | fraza lub jej bliski wariant (np. „Jak działa VPN na telefonie?”) |
| Alt okładki | `cover_alt` | „Grafika: tarcza z kłódką i napis …” + fraza |
| Słowa kluczowe | `keywords:` | fraza główna jako pierwsza + 3–5 wariantów z podpowiedzi Google |

- **Naturalna gęstość:** fraza dosłownie 3–6 razy na cały wpis, reszta to odmiany i synonimy. Nigdy nie upychaj frazy kosztem gramatyki.
- Frazy niegramatyczne (np. „czy warto vpn”, „phishing co to”) wpisuj w naturalnej formie, która zawiera **wszystkie słowa frazy w tej samej kolejności** („Czy warto mieć VPN?”, „Phishing – co to jest?”). W pierwszych 100 słowach dopuszczalna jest taka forma.

## 4. Front matter (szablon: `content/_SZABLON-WPISU.md.txt`)

```yaml
---
title: "Jak działa VPN? Proste wyjaśnienie bez technicznego żargonu"
seo_title: "Jak działa VPN? Proste wyjaśnienie bez technicznego żargonu"
slug: jak-dziala-vpn
description: "Jak działa VPN: szyfrowany tunel, ukryty adres IP i co VPN naprawdę daje, a czego nie zrobi. ..."
excerpt: "1–2 zdania na kafelek i pod tytułem."
date: 2026-12-05          # data z kolumny „Plan” – wpis z przyszłą datą wyjdzie sam tego dnia
categories: [porady-vpn]  # oszustwa | phishing | seniorzy | mlodzi | porady-vpn (pierwsza = główna)
keywords: [jak działa vpn, co to vpn, vpn na telefonie, ...]
cover_alt: "Grafika: tarcza z kłódką i napis Jak działa VPN"
cover_label: "Porady i VPN"   # opcjonalnie – etykieta na okładce (domyślnie nazwa kategorii)
cta: default              # default | wifi (wifi dla wpisów o sieciach, podróżach, publicznym Wi‑Fi)
faq:
  - q: "Pytanie z podpowiedzi Google?"
    a: "Konkretna odpowiedź w 2–4 zdaniach."
---
```

Plik: `content/posts/RRRR-MM-DD-<slug>.md`. Po publikacji zmień status w `keywords.md` na `published RRRR-MM-DD`.

## 5. Struktura treści

1. Historia-scenariusz (60–120 słów) + dopisek kursywą.
2. `## Czym jest / Jak działa …` – z frazą główną.
3. `## Po czym poznać …` / `## Jak to zrobić krok po kroku` – lista.
4. `## Co zrobić, jeśli …` – numerowane kroki (bank, zastrzeżenie karty, CERT Polska / SMS na 8080, policja – tylko gdy pasuje).
5. Ramka `<div class="alert alert--ok" markdown="1">**W skrócie:** …</div>` z najważniejszą zasadą.
6. `## Podsumowanie` – 3–5 zdań, bez nowego wątku.

Nagłówki `##` tworzą automatycznie spis treści – trzymaj 4–7 sekcji H2, H3 do podpunktów.

## 6. FAQ (dane FAQ dla Google)

- Sekcja `faq:` w front matter: **3–5 pytań**, najlepiej dosłownie z podpowiedzi Google („… jak odzyskać pieniądze”, „… co to znaczy”). Strona sama robi z nich akordeon i dane strukturalne FAQPage (JSON-LD) – **nie** wklejaj FAQ drugi raz w treści ani własnego `<script type="application/ld+json">`.
- Odpowiedź: 2–4 zdania, samodzielna (zrozumiała bez czytania wpisu), bez linków partnerskich.

## 7. Linki wewnętrzne

- **2–3 linki do istniejących wpisów** w treści, w naturalnym zdaniu, z opisowym tekstem (nie „kliknij tutaj”). Format: `[oszustwo na BLIK](/blog/oszustwo-na-blik/)`.
- Istniejące wpisy: `/blog/oszustwo-na-blik/`, `/blog/oszustwo-nowy-numer-dziecka/`, `/blog/falszywy-sms-urzad-skarbowy-zus-bank/`, `/blog/sms-o-paczce-doplata-phishing/`, `/blog/bezpieczne-wifi-w-kawiarni-vpn/`, `/blog/falszywy-konsultant-banku-pomoc-techniczna/` + wszystkie nowe z backlogu.
- Pary z sekcji „Uwagi do istniejących wpisów” w `keywords.md` linkuj w obie strony (dopisz link w starszym wpisie i ustaw mu `updated:`).

## 8. Link partnerski (CTA)

- Ramka z linkiem partnerskim **dodaje się sama** na końcu wpisu (`templates/_macros.html`, link z `site.toml` → `[affiliate] url`, atrybuty `rel="sponsored nofollow noopener"` i ujawnienie). **Nie wklejaj linku partnerskiego ręcznie** do treści.
- Jeśli jednak trzeba wspomnieć ofertę w treści (np. wpis „jaki vpn wybrać”), link musi mieć `rel="sponsored nofollow noopener"` i obok krótkie ujawnienie, że to link partnerski.
- Wybierz wariant ramki: `cta: wifi` dla wpisów o Wi‑Fi, podróżach, VPN na urządzeniach; w pozostałych `cta: default`.
- Uczciwie: VPN i ochrona to **dodatkowa warstwa**, nie lek na socjotechnikę. We wpisach o oszustwach telefonicznych/komunikatorach napisz wprost, czego VPN nie zrobi (jak we wpisie o Wi‑Fi). Nie obiecuj „100% bezpieczeństwa”, anonimowości ani obchodzenia regulaminów serwisów streamingowych.
- Nie porównuj marek nieuczciwie i nie podawaj cen/rabatów bez sprawdzenia ich tego samego dnia na stronie dostawcy (z datą odczytu).

## 9. Fakty – zero zmyślania

- **Nie wymyślaj statystyk, kwot, dat, cytatów, „ekspertów”, ofiar ani newsów.** Liczba lub fakt z zewnątrz tylko z wiarygodnego źródła (CERT Polska, KNF/CEBRF, policja.pl, gov.pl, UODO, bank, oficjalne strony serwisów) – z linkiem do źródła i rokiem.
- Historie na początku to wyraźnie oznaczone scenariusze, nie „prawdziwe zdarzenia”. Bez prawdziwych nazwisk i wizerunków.
- Instrukcje krok po kroku (mObywatel, Family Link, ustawienia iPhone'a) sprawdź na aktualnej stronie/pomocy dostawcy przed publikacją.
- Bez porad prawnych „na pewno” – przy przepisach odsyłaj do źródła (np. gov.pl).

## 10. Okładka

- Okładkę 1200×630 (JPG + WebP + miniatura 600 px) generuje automatycznie `build.py` funkcją `make_cover()` z `covers.py` – z pola `title` i etykiety `cover_label` (domyślnie nazwa kategorii), w palecie marki. Nie trzeba nic rysować.
- Tytuł powinien mieścić się na okładce w ≤ 4 linijkach – przy bardzo długim `title` skróć go albo sprawdź podgląd lokalnie:

```bash
cd /workspace/tarczasieci-blog/site
python3 -c "from covers import make_cover; make_cover('Jak działa VPN? Proste wyjaśnienie', 'Porady i VPN', '/tmp/podglad')"
# podgląd: /tmp/podglad.jpg
```

- `cover_alt` zawsze ustawiony i zawiera frazę główną.

## 11. Lista kontrolna przed commitem

- [ ] 1000–1400 słów, fraza w `seo_title`, `title` (H1), pierwszych 100 słowach, `slug`, `description`, ≥1 H2, `cover_alt`
- [ ] `seo_title` ≤ 58 znaków, `description` 120–155 znaków
- [ ] 3–5 pytań w `faq:`
- [ ] 2–3 linki wewnętrzne (+ link zwrotny w starszym wpisie, jeśli para)
- [ ] brak ręcznie wklejonego linku partnerskiego bez `rel="sponsored nofollow noopener"`
- [ ] każda liczba/fakt ma źródło; scenariusz oznaczony jako przykładowy
- [ ] `python build.py` przechodzi bez błędów, wpis i okładka wyglądają dobrze lokalnie
- [ ] status w `seo/keywords.md` zmieniony na `published RRRR-MM-DD`
