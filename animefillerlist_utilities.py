import requests
from bs4 import BeautifulSoup

FILLER_URL_ROOT = "https://www.animefillerlist.com/shows"

def get_filler_episodes(name):
    headers = {"User-Agent": "Mozilla/5.0 (compatible; Bot/0.1)"}
    resp = requests.get(f"{FILLER_URL_ROOT}/{name}", headers=headers)
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "html.parser")
    filler_episodes = []

    # Trova tutti i div con class "filler"
    filler_divs = soup.find_all("div", class_="filler")

    for div in filler_divs:
        span = div.find("span", class_="Episodes")
        if not span:
            continue

        # tutti i <a> dentro lo span
        for a_tag in span.find_all("a"):
            text = a_tag.get_text(strip=True)
            if "-" in text:
                # intervallo da-a
                start, end = text.split("-")
                filler_episodes.extend(range(int(start), int(end)+1))
            else:
                filler_episodes.append(int(text))

    # opzionale: rimuove duplicati e ordina
    filler_episodes = sorted(set(filler_episodes))
    return filler_episodes

if __name__ == "__main__":
    print('one_piece_fillers',"__main__")
    filler = get_filler_episodes()
    print(f"Filler episodes: {filler}")
