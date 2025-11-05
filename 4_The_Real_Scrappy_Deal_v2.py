import requests
import re
import time
from collections import deque
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
import sys

# --- Konfiguracja Naszego Skanera ---

# Adres URL, od którego zaczynamy
BASE_URL = "https://gynvael.coldwind.pl/"

# Wyrażenie regularne do wyszukiwania flagi.
# Szukamy "HexA{", potem dowolnych znaków (niezachłannie '.*?'), aż do "}"
FLAG_REGEX = re.compile(r"HexA\{.*?\}")

# Kluczowe ograniczenie: 1 sekunda przerwy między zapytaniami
RATE_LIMIT = 1

# Ustawiamy User-Agenta, żeby serwer wiedział, kto go odwiedza.
# To dobra praktyka, Marcinku! Zawsze bądź "miłym" botem.
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (compatible; Sekurak Crawler Test)'
}

# Lista rozszerzeń binarnych, które ignorujemy (zgodnie z poleceniem)
BINARY_EXTS = [
    '.png', '.jpg', '.jpeg', '.gif', '.zip', '.pdf', '.bin', '.exe',
    '.dmg', '.pkg', '.mp3', '.mp4', '.avi', '.iso', '.tar.gz', '.rar',
    '.msi', '.deb', '.rpm', '.woff', '.woff2', '.ttf', '.eot'
]


def find_flag():
    """
    Główna funkcja skanera.
    Przechodzi przez blog Gynvaela w poszukiwaniu flagi.
    """

    # Używamy deque dla wydajnej kolejki FIFO (First-In, First-Out)
    to_visit = deque([BASE_URL])

    # Używamy zbioru (set) do śledzenia odwiedzonych URLi.
    # Zapewnia to błyskawiczne sprawdzanie, czy już gdzieś byliśmy.
    visited = set()

    # Przechowujemy 'netloc' (np. 'gynvael.coldwind.pl'), by nie wyjść poza domenę
    base_netloc = urlparse(BASE_URL).netloc

    try:
        while to_visit:
            # Bierzemy następny URL z kolejki
            current_url = to_visit.popleft()

            # 1. Sprawdzamy, czy już tu nie byliśmy
            if current_url in visited:
                continue

            visited.add(current_url)

            # --- Filtrowanie linków (zanim jeszcze wyślemy zapytanie) ---

            parsed_current_url = urlparse(current_url)

            # 2. Sprawdzamy, czy link jest w dozwolonej domenie (origin)
            # To kluczowe dla bezpieczeństwa i zgodności z zadaniem!
            if parsed_current_url.netloc != base_netloc:
                print(f"[-] Pomijam (zewnętrzny): {current_url}")
                continue

            # 3. Sprawdzamy, czy rozszerzenie pliku nie jest binarne
            path = parsed_current_url.path
            if any(path.lower().endswith(ext) for ext in BINARY_EXTS):
                print(f"[-] Pomijam (binarny): {current_url}")
                continue

            # Jeśli przeszliśmy filtry, czas na zapytanie
            print(f"[+] Skanuję: {current_url}")

            try:
                # 4. Czekamy 1 sekundę - najważniejsza zasada!
                time.sleep(RATE_LIMIT)

                response = requests.get(
                    current_url,
                    headers=HEADERS,
                    timeout=10  # Ustawiamy timeout, by nie wisieć w nieskończoność
                )

                # 5. Sprawdzamy, czy strona odpowiada poprawnie
                if response.status_code != 200:
                    print(f"[!] Błąd {response.status_code} na: {current_url}")
                    continue

                # 6. Sprawdzamy typ zawartości (Content-Type)
                content_type = response.headers.get('Content-Type', '').lower()
                is_text = content_type.startswith('text/') or \
                          'javascript' in content_type or \
                          'json' in content_type or \
                          'xml' in content_type

                if not is_text:
                    print(f"[-] Pomijam (typ nietekstowy: {content_type}): {current_url}")
                    continue

                # 7. Mamy tekst! Szukamy flagi.
                content = response.text
                match = FLAG_REGEX.search(content)

                if match:
                    print(f"\n{'=' * 50}")
                    print(f"[!!!] ZNALAZŁEM FLAGĘ NA: {current_url}")
                    print(f"[!!!] Flaga: {match.group(0)}")
                    print(f"{'=' * 50}\n")
                    return  # Kończymy pracę!

                # 8. Jeśli nie ma flagi, szukamy nowych linków (tylko jeśli to HTML)
                if 'text/html' in content_type:
                    soup = BeautifulSoup(content, 'html.parser')

                    # Szukamy linków w <a> (linki), <link> (CSS), <script> (JS)
                    tags_to_check = soup.find_all(['a', 'link'], href=True)
                    tags_to_check.extend(soup.find_all('script', src=True))

                    for tag in tags_to_check:
                        # Bierzemy atrybut 'href' lub 'src'
                        link = tag.get('href') or tag.get('src')
                        if not link:
                            continue

                        # Tworzymy pełny, absolutny adres URL
                        absolute_link = urljoin(current_url, link)

                        # Czyścimy URL z fragmentów (kotwic typu #comments)
                        absolute_link = urlparse(absolute_link)._replace(fragment="").geturl()

                        # Dodajemy do kolejki, jeśli jeszcze go nie znamy
                        if absolute_link not in visited and absolute_link not in to_visit:
                            to_visit.append(absolute_link)

            except requests.RequestException as e:
                print(f"[!] Błąd zapytania przy {current_url}: {e}")
            except Exception as e:
                # Łapiemy inne błędy, np. błędy parsowania
                print(f"[!] Nieoczekiwany błąd przy {current_url}: {e}")

        print("\n[---] Skanowanie zakończone. Flagi nie znaleziono. [---]")

    except KeyboardInterrupt:
        # Umożliwiamy bezpieczne przerwanie skryptu (Ctrl+C)
        print("\n[!] Skanowanie przerwane przez użytkownika.")
        sys.exit(0)


if __name__ == "__main__":
    find_flag()