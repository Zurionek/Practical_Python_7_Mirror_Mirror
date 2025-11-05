from turtledemo.penrose import start

from bs4 import BeautifulSoup
import requests
from urllib.parse import urljoin
import sys

def find_flag():
    #Starting URL
    start_url = "https://py10-day7-577570284557.europe-west1.run.app/ex3/"

    #set for keeping visited urls
    visited_urls = set()

    #queue of addresses to visit
    urls_to_visit = [start_url]

    page_counter = 0

    print("Start reviewing pages...")

    while urls_to_visit:
        current_url = urls_to_visit.pop(0)

        if current_url in visited_urls:
            continue

        visited_urls.add(current_url)
        page_counter += 1

        try:
            response = requests.get(current_url, timeout = 3)
            response.raise_for_status()

            sys.stdout.write(f"Pages visited: {page_counter}, queue to visit: {len(urls_to_visit)}")
            sys.stdout.flush()

            if "HexA{" in response.text:
                print(f"Flag found on page: {current_url}")
                start_index = response.text.find("HexA{")
                end_index = response.text.find("}",start_index)
                flag = response.text[start_index:end_index + 1]
                print(f'Flag found: {flag}')
                return

            soup = BeautifulSoup(response.text, 'html.parser')

            for link in soup.find_all('a', href = True):
                absolute_url = urljoin(current_url, link['href'])

                if absolute_url not in visited_urls:
                    urls_to_visit.append(absolute_url)

        except requests.exceptions.RequestException as e:
            print(f"Error in connection with {current_url}: {e}")
            continue

    print("Sorry, all urls visited but flag not found...")

if __name__=="__main__":
    find_flag()
