import requests
from datetime import datetime
import time
import concurrent.futures
import threading

lock = threading.Lock()

def log(status, filename, url):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with lock:
        with open("logger.txt", "a") as f:
            f.write(f"{timestamp} | {url} | {filename} | {status}\n")
    
def download_image(image_info):
    url, filename = image_info
    for attempt in range(4):
        try:
            if attempt > 0:
                log(f"RETRY {attempt}", filename, url)

            response = requests.get(url, timeout=3)
            response.raise_for_status()
            
            with open(filename, "wb") as f:
                f.write(response.content)
            
            log("SUCCESS", filename, url)
            return "SUCCESS"
        except requests.exceptions.Timeout:
            log("TIMEOUT", filename, url)
        except Exception:
            if attempt == 3:
                log("FAILED", filename, url)
    return "FAILED"

def serial_version(images):
    num_downloaded = 0
    start = time.perf_counter()
    for img in images:
       if download_image(img) == "SUCCESS":
           num_downloaded += 1
           print(f"Downloaded: {num_downloaded} / 100")
    
    end = time.perf_counter()
    return end - start

def parallel_version(images):
    num_downloaded = 0
    start = time.perf_counter()
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor: 
        results = list(executor.map(download_image, images))
        for res in results:
            if res == "SUCCESS":
                num_downloaded += 1
                print(f"Downloaded: {num_downloaded} / 100")

    end = time.perf_counter()
    return end - start 

if __name__ == "__main__":
    image_list = []
    for i in range(100):
        url = f"https://picsum.photos/{100 + i}"
        filename = f"image_{i+1}.jpg"
        image_list.append((url, filename))
    
    parallel_measure = parallel_version(image_list)
    print(f"Parallel time: {parallel_measure}")

    serial_measure = serial_version(image_list)
    print(f"Serial time: {serial_measure}")