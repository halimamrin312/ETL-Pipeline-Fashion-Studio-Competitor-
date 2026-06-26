import unittest
from unittest.mock import patch, MagicMock, mock_open
import pandas as pd
import os
from utils.load import load_to_csv, load_to_sheets, get_sheets_service

class TestLoad(unittest.TestCase):

    @patch('utils.load.pd.DataFrame.to_csv')
    def test_load_to_csv_success(self, mock_to_csv):
        df = pd.DataFrame([{"Title": "A", "Price": 100.0}])
        load_to_csv(df, "dummy.csv")
        mock_to_csv.assert_called_once_with("dummy.csv", index=False)

    @patch('utils.load.pd.DataFrame.to_csv')
    def test_load_to_csv_failure(self, mock_to_csv):
        mock_to_csv.side_effect = Exception("Write Error")
        df = pd.DataFrame([{"Title": "A", "Price": 100.0}])
        with self.assertRaises(Exception):
            load_to_csv(df, "dummy.csv")

    @patch('utils.load.os.path.exists')
    @patch('utils.load.get_sheets_service')
    def test_load_to_sheets_new_spreadsheet(self, mock_get_service, mock_exists):
        # Set agar file kredensial ada, tapi spreadsheet_id.txt tidak ada
        mock_exists.side_effect = lambda path: True if path == "google-sheets-api.json" else False
        
        # Buat mock untuk sheets dan drive service
        mock_sheets = MagicMock()
        mock_drive = MagicMock()
        mock_get_service.return_value = (mock_sheets, mock_drive)
        
        # Mock fluent API untuk sheets.spreadsheets().create().execute()
        mock_create = MagicMock()
        mock_create.execute.return_value = {'spreadsheetId': 'mock-sheet-123'}
        mock_sheets.spreadsheets.return_value.create.return_value = mock_create
        
        # Mock fluent API untuk drive.permissions().create().execute()
        mock_perm_create = MagicMock()
        mock_perm_create.execute.return_value = {}
        mock_drive.permissions.return_value.create.return_value = mock_perm_create
        
        # Mock clear() dan update()
        mock_clear = MagicMock()
        mock_clear.execute.return_value = {}
        mock_sheets.spreadsheets.return_value.values.return_value.clear.return_value = mock_clear
        
        mock_update = MagicMock()
        mock_update.execute.return_value = {}
        mock_sheets.spreadsheets.return_value.values.return_value.update.return_value = mock_update
        
        df = pd.DataFrame([{"Title": "A", "Price": 100.0}])
        
        # Mock open untuk menulis file spreadsheet_id.txt secara virtual
        m_open = mock_open()
        with patch('builtins.open', m_open):
            url = load_to_sheets(df, "google-sheets-api.json")
            
        self.assertEqual(url, "https://docs.google.com/spreadsheets/d/mock-sheet-123/edit")
        
        # Verifikasi pemanggilan API
        mock_sheets.spreadsheets.return_value.create.assert_called_once()
        mock_drive.permissions.return_value.create.assert_called_once_with(
            fileId='mock-sheet-123',
            body={'type': 'anyone', 'role': 'writer'}
        )
        mock_sheets.spreadsheets.return_value.values.return_value.clear.assert_called_once()
        mock_sheets.spreadsheets.return_value.values.return_value.update.assert_called_once()

    @patch('utils.load.os.path.exists')
    @patch('utils.load.get_sheets_service')
    def test_load_to_sheets_existing_spreadsheet(self, mock_get_service, mock_exists):
        # Set agar file kredensial dan spreadsheet_id.txt ada
        mock_exists.return_value = True
        
        # Buat mock untuk sheets dan drive service
        mock_sheets = MagicMock()
        mock_drive = MagicMock()
        mock_get_service.return_value = (mock_sheets, mock_drive)
        
        # Mock clear() dan update()
        mock_clear = MagicMock()
        mock_clear.execute.return_value = {}
        mock_sheets.spreadsheets.return_value.values.return_value.clear.return_value = mock_clear
        
        mock_update = MagicMock()
        mock_update.execute.return_value = {}
        mock_sheets.spreadsheets.return_value.values.return_value.update.return_value = mock_update
        
        df = pd.DataFrame([{"Title": "A", "Price": 100.0}])
        
        # Mock open untuk membaca spreadsheet_id.txt yang sudah ada secara virtual
        m_open = mock_open(read_data="existing-sheet-id-456")
        with patch('builtins.open', m_open):
            url = load_to_sheets(df, "google-sheets-api.json")
            
        self.assertEqual(url, "https://docs.google.com/spreadsheets/d/existing-sheet-id-456/edit")
        
        # Verifikasi create spreadsheet TIDAK dipanggil karena sudah ada
        mock_sheets.spreadsheets.return_value.create.assert_not_called()
        mock_sheets.spreadsheets.return_value.values.return_value.clear.assert_called_once()
        mock_sheets.spreadsheets.return_value.values.return_value.update.assert_called_once()

    @patch('utils.load.os.path.exists')
    def test_load_to_sheets_no_credentials(self, mock_exists):
        mock_exists.return_value = False
        df = pd.DataFrame([{"Title": "A", "Price": 100.0}])
        url = load_to_sheets(df, "google-sheets-api.json")
        self.assertEqual(url, "")

    @patch('utils.load.service_account.Credentials.from_service_account_file')
    def test_get_sheets_service_failure(self, mock_creds):
        mock_creds.side_effect = Exception("Credentials error")
        with self.assertRaises(Exception):
            get_sheets_service("invalid_path.json")
            
    @patch('utils.load.get_sheets_service')
    @patch('utils.load.os.path.exists')
    def test_load_to_sheets_general_failure(self, mock_exists, mock_get_service):
        mock_exists.return_value = True
        mock_get_service.side_effect = Exception("Service creation failed")
        df = pd.DataFrame([{"Title": "A", "Price": 100.0}])
        with self.assertRaises(Exception):
            load_to_sheets(df, "google-sheets-api.json")

    @patch('utils.load.create_engine')
    @patch('utils.load.pd.DataFrame.to_sql')
    def test_load_to_postgres_success(self, mock_to_sql, mock_create_engine):
        mock_engine = MagicMock()
        mock_create_engine.return_value = mock_engine
        
        df = pd.DataFrame([{"Title": "A", "Price": 100.0}])
        from utils.load import load_to_postgres
        load_to_postgres(df, "postgresql://postgres:postgres@localhost:5432/appdb", "products")
        
        mock_create_engine.assert_called_once_with("postgresql://postgres:postgres@localhost:5432/appdb")
        mock_to_sql.assert_called_once_with("products", con=mock_engine, if_exists='replace', index=False)

    @patch('utils.load.create_engine')
    def test_load_to_postgres_failure(self, mock_create_engine):
        mock_create_engine.side_effect = Exception("Connection Failed")
        df = pd.DataFrame([{"Title": "A", "Price": 100.0}])
        from utils.load import load_to_postgres
        with self.assertRaises(Exception):
            load_to_postgres(df, "postgresql://postgres:postgres@localhost:5432/appdb", "products")
