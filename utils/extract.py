import requests
from bs4 import BeautifulSoup
from datetime import datetime
import logging
import time

# Konfigurasi Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def scrape_page(page: int, max_retries: int = 3, timeout: int = 10) -> list:
    """
    Mengambil data produk dari halaman tertentu pada situs Fashion Studio.
    
    Args:
        page (int): Nomor halaman yang akan di-scrape (1 sampai 50).
        max_retries (int): Jumlah percobaan ulang jika terjadi kegagalan koneksi.
        timeout (int): Batas waktu request dalam detik.
        
    Returns:
        list: Daftar dictionary produk dari halaman tersebut.
    """
    if page == 1:
        url = "https://fashion-studio.dicoding.dev"
    else:
        url = f"https://fashion-studio.dicoding.dev/page{page}"
        
    logging.info(f"Memulai ekstraksi dari URL: {url}")
    
    for attempt in range(1, max_retries + 1):
        try:
            response = requests.get(url, timeout=timeout)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            cards = soup.select('.collection-card')
            
            if not cards:
                logging.warning(f"Halaman {page} tidak memiliki elemen produk (.collection-card)")
                return []
                
            products = []
            timestamp_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            for card in cards:
                try:
                    # 1. Title
                    title_elem = card.select_one('.product-title')
                    title = title_elem.text.strip() if title_elem else None
                    
                    # 2. Price
                    price_elem = card.select_one('.price')
                    price = price_elem.text.strip() if price_elem else None
                    
                    # 3. Rating
                    rating_elem = card.find(lambda tag: tag.name == "p" and "Rating" in tag.text)
                    rating = rating_elem.text.strip() if rating_elem else None
                    
                    # 4. Colors
                    colors_elem = card.find(lambda tag: tag.name == "p" and "Color" in tag.text)
                    colors = colors_elem.text.strip() if colors_elem else None
                    
                    # 5. Size
                    size_elem = card.find(lambda tag: tag.name == "p" and "Size:" in tag.text)
                    size = size_elem.text.strip() if size_elem else None
                    
                    # 6. Gender
                    gender_elem = card.find(lambda tag: tag.name == "p" and "Gender:" in tag.text)
                    gender = gender_elem.text.strip() if gender_elem else None
                    
                    products.append({
                        "Title": title,
                        "Price": price,
                        "Rating": rating,
                        "Colors": colors,
                        "Size": size,
                        "Gender": gender,
                        "timestamp": timestamp_str
                    })
                except Exception as e:
                    logging.error(f"Gagal mem-parsing elemen produk pada halaman {page}: {e}")
                    
            logging.info(f"Berhasil mengambil {len(products)} produk dari halaman {page}")
            return products
            
        except (requests.RequestException, Exception) as e:
            logging.error(f"Percobaan {attempt}/{max_retries} gagal untuk halaman {page}: {e}")
            if attempt == max_retries:
                logging.error(f"Gagal mengambil data dari halaman {page} setelah {max_retries} percobaan.")
                raise e
            time.sleep(2)  # Jeda sebelum mencoba kembali
            
    return []

def scrape_all_pages(start_page: int = 1, end_page: int = 50) -> list:
    """
    Mengambil data produk dari seluruh halaman yang ditentukan.
    
    Args:
        start_page (int): Halaman mulai.
        end_page (int): Halaman selesai.
        
    Returns:
        list: Daftar seluruh produk yang berhasil dikumpulkan.
    """
    all_products = []
    logging.info(f"Memulai proses web scraping dari halaman {start_page} hingga {end_page}...")
    
    try:
        for page in range(start_page, end_page + 1):
            try:
                page_products = scrape_page(page)
                all_products.extend(page_products)
            except Exception as e:
                logging.error(f"Terjadi kesalahan saat memproses halaman {page}: {e}. Melanjutkan ke halaman berikutnya.")
                
        logging.info(f"Proses scraping selesai. Total data kasar yang didapat: {len(all_products)} produk.")
        return all_products
    except Exception as e:
        logging.critical(f"Kesalahan fatal pada fungsi scrape_all_pages: {e}")
        raise e
