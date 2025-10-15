def get_episode_link(anime_name, anime_acronym, episode_number, language = "ita"):
    # Calcola il numero del centinaio (es. 1 per 1–100, 2 per 101–200, ecc.)
    centinaio = (episode_number - 1) // 100 + 1

    inizio = (centinaio - 1) * 100 + 1
    fine = centinaio * 100 if episode_number % 100 != 0 else episode_number

    # Gestione del caso esatto come 100, 200, 300, ecc.
    if episode_number % 100 == 0:
        inizio = episode_number - 99

    digit_numbers = 3
    url = f"http://serverfile.club/anime/{anime_name}/{language}/{str(inizio).zfill(digit_numbers)}_{str(fine).zfill(digit_numbers)}/{anime_acronym}{str(episode_number).zfill(digit_numbers)}.mp4"
    return url