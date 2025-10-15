import os
from video_utilities import download_video
from animefillerlist_utilities import get_filler_episodes
from themoviedb_utilities import get_serie, get_season, get_episode
import xml.etree.ElementTree as ET

def episode_to_saga_map(start, end):
    """
    Costruisce un dizionario che mappa episodio -> (numero_saga, titolo_saga, titolo_episodio)
    """
    print('downloading episodes info')
    saghe = get_sagas(start, end)
    ep_to_saga = {}
    for saga in saghe:
        numero_saga = saga['numero']
        titolo_saga = saga['titolo']
        for ep_num, episode_infos in saga['episodi'].items():
            ep_to_saga[int(ep_num)] = (numero_saga, titolo_saga, episode_infos)
    return ep_to_saga

def sanitize_filename(name):
    """
    Rimuove caratteri non validi nei nomi di file o cartelle
    """
    return "".join(c for c in name if c.isalnum() or c in " _-'").strip()

def download_episodes(start_ep, end_ep, filler_name, tmdb_id, get_episode_link_function):
    # percorso base in cui si trova questo script
    base_path = os.path.dirname(os.path.abspath(__file__))

    print('downloading filler episodes')
    filler_episodes = get_filler_episodes(filler_name)  # lista di episodi filler

    # ep_to_saga = episode_to_saga_map(start_ep, end_ep)
    # print(ep_to_saga)

    serie = get_serie(tmdb_id, fetch_episodes=False)
    seasons_to_retrieve = []
    last_episode = start_ep
    for season in serie['stagioni']:
        season_added = False
        season_range = season['range']
        # print(season, season_range, last_episode, end_ep)
        while season_range['from'] <= last_episode <= season_range['to'] and last_episode <= end_ep:
            if not season_added and last_episode not in filler_episodes:
                seasons_to_retrieve.append(season['numero_stagione'])
                season_added = True
            last_episode = last_episode + 1

    seasons = get_serie(tmdb_id, fetch_episodes=True, seasons_to_retrieve=seasons_to_retrieve)['stagioni']
    # print(seasons)

    for i in range(start_ep, end_ep + 1):
        if i in filler_episodes:
            print(f"Episodio {i} è filler, lo salto.")
            continue

        # for season in sesons

        # info = ep_to_saga.get(i)
        # if not info:
        #     print(f"Episodio {i} non trovato nelle saghe, lo salto.")
        #     continue

        season_info = get_season(i, seasons)
        if not season_info:
            print(f"Stagione non trovata.")
            continue
        # print(season_info)
        
        episode_info = get_episode(i, season_info['episodi'])
        if not episode_info:
            print(f"Episodio non trovato.")
            continue
        # print(episode_info)

        # numero_saga, titolo_saga, episode_infos = info
        folder_name = f"Season {season_info['numero_stagione']} - {sanitize_filename(season_info['titolo'])}"
        folder = os.path.join(base_path, folder_name)

        if not (os.path.exists(folder) and os.path.isdir(folder)):
            os.makedirs(folder, exist_ok=True)

            season_file = os.path.join(folder, 'season.nfo')

            # Creiamo l'elemento root
            root = ET.Element("episodedetails")

            # Aggiungiamo un sotto-elemento
            persona = ET.SubElement(root, "title")
            persona.text = folder_name

            xml_str = ET.tostring(root, encoding="utf-8").decode("utf-8")

            header = '<?xml version="1.0" encoding="UTF-8" standalone="yes" ?>\n'
            with open(season_file, "w", encoding="utf-8") as f:
                f.write(header + xml_str)

        url = get_episode_link_function(i)

        # print(url)

        file_name = f"S{season_info['numero_stagione']}E{episode_info['numero_episodio']} - {sanitize_filename(episode_info['titolo'])}.mp4"
        file_path = os.path.join(folder, file_name)

        print(f"Scaricando episodio {i}: {file_name} ...")
        try:
            download_video(url, file_path)
        except Exception as e:
            print(f"Errore nel download dell'episodio {i}: {e}")

