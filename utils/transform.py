import pandas as pd
import re
import logging

# Konfigurasi Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def clean_price(price_str) -> float:
    """
    Mengubah format harga string USD menjadi rupiah float (dengan kurs Rp16.000).
    """
    try:
        if not isinstance(price_str, str):
            return None
        price_str = price_str.strip()
        if "Unavailable" in price_str or price_str == "":
            return None
        
        # Hapus simbol dolar dan koma
        clean_str = price_str.replace('$', '').replace(',', '').strip()
        usd_val = float(clean_str)
        return usd_val * 16000.0
    except Exception as e:
        logging.warning(f"Gagal membersihkan harga '{price_str}': {e}")
        return None

def clean_rating(rating_str) -> float:
    """
    Membersihkan teks rating dan mengembalikannya sebagai float.
    """
    try:
        if not isinstance(rating_str, str):
            return None
        rating_str = rating_str.strip()
        if "Invalid" in rating_str or "Not Rated" in rating_str or rating_str == "":
            return None
            
        # Contoh format: "Rating: ⭐ 3.9 / 5" atau "⭐ 3.9 / 5"
        # Kita ambil angka sebelum "/ 5" atau setelah bintang
        clean_str = rating_str.replace("Rating:", "").replace("⭐", "").replace("/ 5", "").strip()
        return float(clean_str)
    except Exception as e:
        logging.warning(f"Gagal membersihkan rating '{rating_str}': {e}")
        return None

def clean_colors(colors_str) -> int:
    """
    Mengambil jumlah warna berupa angka dari teks string.
    """
    try:
        if not isinstance(colors_str, str):
            return None
        # Contoh format: "3 Colors" atau "5 Colors"
        match = re.search(r'\d+', colors_str)
        if match:
            return int(match.group(0))
        return None
    except Exception as e:
        logging.warning(f"Gagal membersihkan warna '{colors_str}': {e}")
        return None

def clean_size(size_str) -> str:
    """
    Menghilangkan prefix 'Size: ' pada data size.
    """
    try:
        if not isinstance(size_str, str):
            return None
        return size_str.replace("Size:", "").strip()
    except Exception as e:
        logging.warning(f"Gagal membersihkan size '{size_str}': {e}")
        return None

def clean_gender(gender_str) -> str:
    """
    Menghilangkan prefix 'Gender: ' pada data gender.
    """
    try:
        if not isinstance(gender_str, str):
            return None
        return gender_str.replace("Gender:", "").strip()
    except Exception as e:
        logging.warning(f"Gagal membersihkan gender '{gender_str}': {e}")
        return None

def transform_data(raw_products: list) -> pd.DataFrame:
    """
    Melakukan transformasi data kotor hasil scraping menjadi DataFrame yang bersih.
    
    Args:
        raw_products (list): Daftar dictionary produk kotor hasil scraping.
        
    Returns:
        pd.DataFrame: DataFrame pandas berisi data yang bersih.
    """
    logging.info("Memulai tahapan transformasi data...")
    try:
        if not raw_products:
            logging.warning("Data mentah kosong. Mengembalikan DataFrame kosong.")
            return pd.DataFrame()
            
        df = pd.DataFrame(raw_products)
        
        # 1. Bersihkan masing-masing kolom
        df['Price'] = df['Price'].apply(clean_price)
        df['Rating'] = df['Rating'].apply(clean_rating)
        df['Colors'] = df['Colors'].apply(clean_colors)
        df['Size'] = df['Size'].apply(clean_size)
        df['Gender'] = df['Gender'].apply(clean_gender)
        
        # 2. Hapus data invalid seperti 'Unknown Product'
        initial_len = len(df)
        df = df[df['Title'] != 'Unknown Product']
        removed_unknown = initial_len - len(df)
        if removed_unknown > 0:
            logging.info(f"Menghapus {removed_unknown} baris dengan Title 'Unknown Product'.")
            
        # 3. Hapus data duplikat
        len_before_dup = len(df)
        df.drop_duplicates(subset=['Title', 'Price', 'Rating', 'Colors', 'Size', 'Gender'], inplace=True)
        removed_dup = len_before_dup - len(df)
        if removed_dup > 0:
            logging.info(f"Menghapus {removed_dup} baris duplikat.")
            
        # 4. Hapus data null/NaN
        len_before_na = len(df)
        df.dropna(subset=['Title', 'Price', 'Rating', 'Colors', 'Size', 'Gender'], inplace=True)
        removed_na = len_before_na - len(df)
        if removed_na > 0:
            logging.info(f"Menghapus {removed_na} baris dengan nilai null.")
            
        # 5. Konversi tipe data yang sesuai
        df['Price'] = df['Price'].astype(float)
        df['Rating'] = df['Rating'].astype(float)
        df['Colors'] = df['Colors'].astype(int)
        df['Size'] = df['Size'].astype(str)
        df['Gender'] = df['Gender'].astype(str)
        df['Title'] = df['Title'].astype(str)
        
        # Atur urutan kolom agar rapi
        columns_order = ['Title', 'Price', 'Rating', 'Colors', 'Size', 'Gender', 'timestamp']
        df = df[columns_order]
        
        logging.info(f"Transformasi selesai. Sisa data bersih: {len(df)} produk.")
        return df
        
    except Exception as e:
        logging.critical(f"Kesalahan fatal pada fungsi transform_data: {e}")
        raise e
