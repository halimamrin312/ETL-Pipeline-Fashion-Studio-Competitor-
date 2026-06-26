import os
import pandas as pd
from google.oauth2 import service_account
from googleapiclient.discovery import build
import logging
from sqlalchemy import create_engine

# Konfigurasi Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def load_to_csv(df: pd.DataFrame, file_path: str = "products.csv") -> None:
    """
    Menyimpan DataFrame ke dalam file CSV.
    
    Args:
        df (pd.DataFrame): DataFrame bersih hasil transform.
        file_path (str): Lokasi penyimpanan CSV.
    """
    try:
        logging.info(f"Menyimpan data ke CSV: {file_path}")
        df.to_csv(file_path, index=False)
        logging.info(f"Berhasil menyimpan {len(df)} baris ke CSV.")
    except Exception as e:
        logging.error(f"Gagal menyimpan ke CSV: {e}")
        raise e

def get_sheets_service(creds_path: str):
    """
    Mengautentikasi dan membuat service Google Sheets dan Drive.
    """
    scopes = [
        'https://www.googleapis.com/auth/spreadsheets',
        'https://www.googleapis.com/auth/drive'
    ]
    try:
        creds = service_account.Credentials.from_service_account_file(creds_path, scopes=scopes)
        sheets_service = build('sheets', 'v4', credentials=creds)
        drive_service = build('drive', 'v3', credentials=creds)
        return sheets_service, drive_service
    except Exception as e:
        logging.error(f"Gagal mengautentikasi Google Sheets API: {e}")
        raise e

def load_to_sheets(df: pd.DataFrame, creds_path: str = "google-sheets-api.json") -> str:
    """
    Menyimpan DataFrame ke Google Sheets. Membuat Spreadsheet baru jika belum ada,
    dan membagikannya ke publik dengan akses edit (writer).
    
    Args:
        df (pd.DataFrame): DataFrame bersih hasil transform.
        creds_path (str): Lokasi file kredensial Google API.
        
    Returns:
        str: URL Google Sheets yang terisi data.
    """
    if not os.path.exists(creds_path):
        logging.warning(f"File kredensial Google Sheets tidak ditemukan di {creds_path}. Lewati penyimpanan Google Sheets.")
        return ""
        
    try:
        sheets_service, drive_service = get_sheets_service(creds_path)
        
        # Baca spreadsheet_id jika sudah tersimpan sebelumnya
        id_file = "spreadsheet_id.txt"
        spreadsheet_id = None
        if os.path.exists(id_file):
            with open(id_file, "r") as f:
                spreadsheet_id = f.read().strip()
                
        # Jika belum ada spreadsheet_id, buat baru
        if not spreadsheet_id:
            logging.info("Membuat Google Spreadsheet baru...")
            spreadsheet_body = {
                'properties': {
                    'title': 'Fashion Studio Competitor Products'
                }
            }
            new_sheet = sheets_service.spreadsheets().create(
                body=spreadsheet_body,
                fields='spreadsheetId'
            ).execute()
            spreadsheet_id = new_sheet.get('spreadsheetId')
            
            # Simpan spreadsheet_id ke file local
            with open(id_file, "w") as f:
                f.write(spreadsheet_id)
                
            logging.info(f"Berhasil membuat spreadsheet baru dengan ID: {spreadsheet_id}")
            
            # Bagikan spreadsheet ke siapa saja agar bisa di-edit (writer)
            logging.info("Mengatur izin akses spreadsheet agar publik dapat meng-edit...")
            drive_service.permissions().create(
                fileId=spreadsheet_id,
                body={
                    'type': 'anyone',
                    'role': 'writer'
                }
            ).execute()
            logging.info("Akses publik berhasil diset.")
            
        # Siapkan data untuk dikirim ke Google Sheets
        header = df.columns.tolist()
        rows = df.values.tolist()
        
        values = [header]
        for row in rows:
            clean_row = []
            for val in row:
                if pd.isna(val):
                    clean_row.append("")
                else:
                    clean_row.append(str(val))
            values.append(clean_row)
            
        # Bersihkan dulu data yang ada (clear)
        sheets_service.spreadsheets().values().clear(
            spreadsheetId=spreadsheet_id,
            range='Sheet1!A1:G10000',
            body={}
        ).execute()
        
        # Tulis data baru
        body = {
            'values': values
        }
        sheets_service.spreadsheets().values().update(
            spreadsheetId=spreadsheet_id,
            range='Sheet1!A1',
            valueInputOption='RAW',
            body=body
        ).execute()
        
        sheet_url = f"https://docs.google.com/spreadsheets/d/{spreadsheet_id}/edit"
        logging.info(f"Berhasil menyimpan data ke Google Sheets. URL: {sheet_url}")
        
        return sheet_url
        
    except Exception as e:
        logging.error(f"Gagal memproses/menyimpan data ke Google Sheets: {e}")
        raise e

def load_to_postgres(df: pd.DataFrame, db_url: str = "postgresql://postgres:postgres@localhost:5432/appdb", table_name: str = "products") -> None:
    """
    Menyimpan DataFrame ke dalam database PostgreSQL.
    
    Args:
        df (pd.DataFrame): DataFrame bersih hasil transform.
        db_url (str): Connection string database PostgreSQL.
        table_name (str): Nama tabel tempat menyimpan data.
    """
    try:
        logging.info(f"Menyimpan data ke PostgreSQL tabel: {table_name}")
        engine = create_engine(db_url)
        # Menggunakan if_exists='replace' untuk membuat ulang tabel dengan data terbaru
        df.to_sql(table_name, con=engine, if_exists='replace', index=False)
        logging.info(f"Berhasil menyimpan {len(df)} baris ke PostgreSQL.")
    except Exception as e:
        logging.error(f"Gagal menyimpan ke PostgreSQL: {e}")
        raise e

