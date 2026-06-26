import unittest
from unittest.mock import patch, MagicMock
import requests
from utils.extract import scrape_page, scrape_all_pages

class TestExtract(unittest.TestCase):

    @patch('utils.extract.requests.get')
    def test_scrape_page_success(self, mock_get):
        # HTML dummy untuk testing
        html_content = """
        <html>
            <body>
                <div class="collection-card">
                    <h3 class="product-title">T-shirt 2</h3>
                    <div class="price-container"><span class="price">$102.15</span></div>
                    <p>Rating: ⭐ 3.9 / 5</p>
                    <p>3 Colors</p>
                    <p>Size: M</p>
                    <p>Gender: Women</p>
                </div>
                <div class="collection-card">
                    <h3 class="product-title">Unknown Product</h3>
                    <div class="price-container"><span class="price">$100.00</span></div>
                    <p>Rating: ⭐ Invalid Rating / 5</p>
                    <p>5 Colors</p>
                    <p>Size: M</p>
                    <p>Gender: Men</p>
                </div>
            </body>
        </html>
        """
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = html_content
        mock_get.return_value = mock_response
        
        products = scrape_page(1)
        
        self.assertEqual(len(products), 2)
        self.assertEqual(products[0]["Title"], "T-shirt 2")
        self.assertEqual(products[0]["Price"], "$102.15")
        self.assertEqual(products[0]["Rating"], "Rating: ⭐ 3.9 / 5")
        self.assertEqual(products[0]["Colors"], "3 Colors")
        self.assertEqual(products[0]["Size"], "Size: M")
        self.assertEqual(products[0]["Gender"], "Gender: Women")
        
        self.assertEqual(products[1]["Title"], "Unknown Product")

    @patch('utils.extract.requests.get')
    def test_scrape_page_no_products(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = "<html><body>No products here</body></html>"
        mock_get.return_value = mock_response
        
        products = scrape_page(2)
        self.assertEqual(len(products), 0)

    @patch('utils.extract.requests.get')
    def test_scrape_page_http_error_retry(self, mock_get):
        # Set agar 2 request pertama memicu HTTPError, dan request ke-3 sukses
        mock_err_response = MagicMock()
        mock_err_response.raise_for_status.side_effect = requests.HTTPError("Service Unavailable")
        
        mock_ok_response = MagicMock()
        mock_ok_response.status_code = 200
        mock_ok_response.text = """
        <html>
            <body>
                <div class="collection-card">
                    <h3 class="product-title">Retry Success</h3>
                </div>
            </body>
        </html>
        """
        
        mock_get.side_effect = [
            requests.RequestException("Conn error 1"),
            requests.RequestException("Conn error 2"),
            mock_ok_response
        ]
        
        # Jalankan scrape_page dengan jeda time.sleep di-mock agar tes berjalan cepat
        with patch('utils.extract.time.sleep') as mock_sleep:
            products = scrape_page(3, max_retries=3)
            self.assertEqual(len(products), 1)
            self.assertEqual(products[0]["Title"], "Retry Success")
            self.assertEqual(mock_get.call_count, 3)

    @patch('utils.extract.scrape_page')
    def test_scrape_all_pages(self, mock_scrape_page):
        # Mock scrape_page mengembalikan list berisi satu produk
        mock_scrape_page.return_value = [{"Title": "Product A"}]
        
        products = scrape_all_pages(start_page=1, end_page=3)
        
        self.assertEqual(len(products), 3)
        self.assertEqual(mock_scrape_page.call_count, 3)
        mock_scrape_page.assert_any_call(1)
        mock_scrape_page.assert_any_call(2)
        mock_scrape_page.assert_any_call(3)
