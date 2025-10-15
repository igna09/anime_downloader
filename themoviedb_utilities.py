import requests
from bs4 import BeautifulSoup
import time

BASE_URL = "https://www.themoviedb.org"

def get_episode_infos(link, season_number):
    """
    Recupera i titoli degli episodi per una stagione data la pagina di link.
    """
    if not link:
        return {}

    headers = {"User-Agent": "Mozilla/5.0 (compatible; Bot/0.1)"}
    
    try:
        resp = requests.get(link, headers=headers)
        resp.raise_for_status()
    except requests.exceptions.RequestException as e:
        print(f"Errore nel recuperare {link}: {e}")
        return {}
    
    soup = BeautifulSoup(resp.text, "html.parser")

    episodi = {}

    # Cerca tutte le card degli episodi
    # Possibili selettori: 'div.card', 'div.episode_card', etc.
    episode_cards = soup.find_all('div', class_='card')
    
    if not episode_cards:
        # Prova con altri selettori
        episode_cards = soup.find_all('div', class_='episode')
    
    for card in episode_cards:
        try:
            # Numero episodio - cerca in vari possibili elementi
            numero_episodio = None
            
            # Prova a cercare in span, div o h4 con class contenente 'episode'
            episode_num_elem = (
                card.find('span', class_=lambda x: x and 'episode' in x.lower()) or
                card.find('div', class_=lambda x: x and 'episode' in x.lower()) or
                card.find('h4')
            )
            
            if episode_num_elem:
                text = episode_num_elem.get_text(strip=True)
                # Estrae il primo numero trovato
                import re
                match = re.search(r'\d+', text)
                if match:
                    numero_episodio = int(match.group())
            
            if numero_episodio is None:
                continue
            
            # Titolo episodio - cerca in h3, h4, o link con class 'title'
            title_elem = (
                card.find('a', class_=lambda x: x and 'title' in x.lower()) or
                card.find('h3') or
                card.find('h4') or
                card.find('strong')
            )
            
            if title_elem:
                # print(title_elem.get_text(strip=True), title_elem.get_text(strip=False))
                titolo = title_elem.get_text(strip=True)
            else:
                titolo = f"Episodio {numero_episodio}"
            
            # Overview/descrizione (opzionale)
            # overview_elem = card.find('div', class_=lambda x: x and 'overview' in x.lower())
            # overview = overview_elem.get_text(strip=True) if overview_elem else ""
            
            # Data di uscita (opzionale)
            air_date_elem = card.find('span', class_=lambda x: x and 'date' in x.lower())
            air_date = air_date_elem.get_text(strip=True) if air_date_elem else ""
            
            episodi[numero_episodio] = {
                'numero_episodio': numero_episodio,
                'stagione': season_number,
                'titolo': titolo,
                'data_uscita': air_date,
                # 'descrizione': overview[:100] + '...' if len(overview) > 100 else overview
            }
            
        except (ValueError, AttributeError) as e:
            continue

    return episodi

def get_serie(tv_id, fetch_episodes=True, seasons_to_retrieve=[]):
    """
    Recupera tutte le stagioni di una serie TV da TMDB.
    
    Args:
        tv_id: ID della serie su TMDB (es: 37854 per One Piece)
        fetch_episodes: Se True, recupera anche i dettagli degli episodi
        season_to_retrieve: Lista di numeri di stagioni da recuperare. 
                           Se vuota, recupera tutte le stagioni.
    """
    url = f"{BASE_URL}/tv/{tv_id}/seasons"
    headers = {"User-Agent": "Mozilla/5.0 (compatible; Bot/0.1)"}
    resp = requests.get(url, headers=headers)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    # Recupera il titolo della serie
    title_elem = soup.find('h2') or soup.find('a', class_='title')
    titolo_serie = title_elem.get_text(strip=True) if title_elem else "Senza titolo"
    
    stagioni = []

    # Cerca tutti i div con class season_wrapper
    season_wrappers = soup.find_all('div', class_='season_wrapper')

    start_episode = 1
    end_episode = 1
    
    for wrapper in season_wrappers:
        # All'interno di h2 c'è un link con href e titolo
        h2 = wrapper.find('h2')
        if not h2:
            continue
        
        link_elem = h2.find('a', href=True)
        if not link_elem:
            continue
        
        # Link alla stagione
        link_season = BASE_URL + link_elem['href']
        
        # Titolo della saga (dal testo del link)
        titolo_stagione = link_elem.get_text(strip=True)
        
        # Numero stagione (dal link)
        try:
            season_number = int(link_elem['href'].split('/season/')[1].split('?')[0])
        except (IndexError, ValueError):
            continue

        if season_number == 0:
            continue
        
        # Numero episodi (dentro h4, esempio: "75%2016 • 55 episodi")
        h4 = wrapper.find('h4')
        if h4:
            h4_text = h4.get_text(strip=True)
            try:
                # Cerca il numero dopo il bullet point (•) e prima di "episodi"
                if '•' in h4_text:
                    # Prende la parte dopo il bullet
                    after_bullet = h4_text.split('•')[1].strip()
                    num_episodi = int(after_bullet.split()[0])
                else:
                    # Fallback: prende il primo numero
                    num_episodi = int(h4_text.split()[0])
            except (ValueError, IndexError):
                num_episodi = 0
        else:
            num_episodi = 0

        end_episode = start_episode + num_episodi - 1
        
        # Data di uscita stagione
        air_date_elem = wrapper.find('span', class_='air_date')
        data_uscita = air_date_elem.get_text(strip=True) if air_date_elem else ""
        
        episodi_infos = {}
        if fetch_episodes and num_episodi > 0:
            # Controlla se questa stagione deve essere recuperata
            if seasons_to_retrieve is None or (seasons_to_retrieve is not None and len(seasons_to_retrieve) > 0 and season_number in seasons_to_retrieve):
                episodi_infos = get_episode_infos(link_season, season_number)
                time.sleep(0.5)  # piccolo delay per non sovraccaricare TMDB
        
        stagioni.append({
            "numero_stagione": season_number,
            "titolo": titolo_stagione,
            "link": link_season,
            "numero_episodi": num_episodi,
            "data_uscita": data_uscita,
            "episodi": episodi_infos,
            "range": {
                "from": start_episode,
                "to": end_episode,
            }
        })

        start_episode = end_episode + 1
    
    return {
        "titolo_serie": titolo_serie,
        "numero_stagioni": len(stagioni),
        "stagioni": stagioni
    }

def get_season(episode_number, seasons):
    for season in seasons:
        if season['range']['from'] <= episode_number <= season['range']['to']:
            return season
    
    return None

def get_episode(episode_number, episodes):
    if episode_number not in episodes.keys():
        return None
    
    return episodes[episode_number]

if __name__ == "__main__":
    # ID della serie One Piece su TMDB
    tv_id = 37854
    
    print(f"Recupero informazioni dalla serie TV {tv_id}...\n")
    
    # Recupera solo le stagioni senza episodi
    result = get_serie(tv_id, fetch_episodes=False)
    
    print(f"Serie: {result['titolo_serie']}")
    print(f"Numero stagioni: {result['numero_stagioni']}\n")
    print("=" * 80)
    
    for season in result['stagioni']:
        print(f"Stagione {season['numero_stagione']}: {season['titolo']}")
        print(f"  Episodi: {season['numero_episodi']}")
        # print(f"  Data uscita: {season['data_uscita']}")
        print(f"  Link: {season['link']}")
        print()
    
    # Esempio: recupera anche gli episodi della prima stagione
    print("\n" + "=" * 80)
    print("Esempio con episodi di stagioni specifiche (1 e 2):")
    print("=" * 80 + "\n")
    
    result_with_episodes = get_serie(tv_id, fetch_episodes=True, seasons_to_retrieve=[1, 2])
    
    for season in result_with_episodes['stagioni']:
        if season['episodi']:
            print(f"{season['titolo']} - Season {season['numero_stagione']} - {season['numero_episodi']} episodi")
            print()
            for ep_num, ep_info in sorted(season['episodi'].items()):
                print(f"  Ep {ep_num}: {ep_info['titolo']}")
                # if ep_info['data_uscita']:
                #     print(f"    Data: {ep_info['data_uscita']}")
            print()