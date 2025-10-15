import requests
import time
from urllib3.exceptions import InsecureRequestWarning

# Suppress only the single warning from urllib3 needed.
requests.packages.urllib3.disable_warnings(category=InsecureRequestWarning)

def format_bytes(size):
    # 2**10 = 1024
    power = 2**10
    n = 0
    power_labels = {0 : 'B', 1: 'KB', 2: 'MB', 3: 'GB', 4: 'TB'}
    while size > power:
        size /= power
        n += 1
    return size, power_labels[n]

def format_seconds(seconds):
    # 2**10 = 1024
    power = 60
    n = 0
    power_labels = {0 : 's', 1: 'm', 2: 'h'}
    while seconds > power and n < 2:
        seconds /= power
        n += 1
    return seconds, power_labels[n]

def download_video(url, path):
    statistics_interval = 500
    chunk_size = 8196
    last_statistics_time = 0
    total_written = 0
    written_since_last_update = 0
    r = requests.get(url, stream=True, verify=False)
    file_size = int(r.headers['Content-Length'])
    print('{} {:.2f} {}'.format(path, format_bytes(file_size)[0], format_bytes(file_size)[1]), end='\r')
    with open(path, 'wb') as f:
        for chunk in r.iter_content(chunk_size):
            if chunk: # filter out keep-alive new chunks
                written = len(chunk)
                # print(written, total_written, file_size)
                total_written += written
                written_since_last_update += written
                percentage = (total_written/file_size)*100
                now_millis = round(time.time() * 1000)
                if now_millis > last_statistics_time + statistics_interval or total_written == file_size:
                    elapsed_millis = now_millis - last_statistics_time
                    bytes_per_second = (written_since_last_update / elapsed_millis) * 1000
                    last_statistics_time = now_millis
                    written_since_last_update = 0
                    formatted_size_bytes = format_bytes(file_size)
                    formatted_bytes_per_second = format_bytes(bytes_per_second)
                    eta_seconds = (file_size - total_written) / bytes_per_second
                    formatted_eta = format_seconds(eta_seconds)
                    print('{} {:.2f} {} {:.2f}% {:.2f} {}/s {}{}           '.format(path, formatted_size_bytes[0], formatted_size_bytes[1], percentage, formatted_bytes_per_second[0], formatted_bytes_per_second[1], int(formatted_eta[0]), formatted_eta[1]), end='\r')
                f.write(chunk)
    print()