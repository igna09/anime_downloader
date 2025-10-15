from orchestrator import download_episodes
from serverfile_utilities import get_episode_link

if __name__ == "__main__":
    start_ep = int(input("Inserisci episodio di inizio: "))
    end_ep = int(input("Inserisci episodio di fine: "))
    download_episodes(start_ep, end_ep, "naruto-shippuden", '31910', lambda e: get_episode_link("naruto-shippuden", "NS", e))