import unittest
import pandas as pd
import numpy as np
from utils.transform import (
    clean_price,
    clean_rating,
    clean_colors,
    clean_size,
    clean_gender,
    transform_data
)

class TestTransform(unittest.TestCase):

    def test_clean_price(self):
        self.assertEqual(clean_price("$100.00"), 1600000.0)
        self.assertEqual(clean_price(" $102.15 "), 1634400.0)
        self.assertIsNone(clean_price("Price Unavailable"))
        self.assertIsNone(clean_price(None))
        self.assertIsNone(clean_price(""))

    def test_clean_rating(self):
        self.assertEqual(clean_rating("Rating: ⭐ 3.9 / 5"), 3.9)
        self.assertEqual(clean_rating("⭐ 4.8 / 5"), 4.8)
        self.assertIsNone(clean_rating("Rating: ⭐ Invalid Rating / 5"))
        self.assertIsNone(clean_rating("Rating: Not Rated"))
        self.assertIsNone(clean_rating(None))
        self.assertIsNone(clean_rating(""))

    def test_clean_colors(self):
        self.assertEqual(clean_colors("3 Colors"), 3)
        self.assertEqual(clean_colors("5 Colors"), 5)
        self.assertEqual(clean_colors("10 Colors"), 10)
        self.assertIsNone(clean_colors("Colors Unavailable"))
        self.assertIsNone(clean_colors(None))

    def test_clean_size(self):
        self.assertEqual(clean_size("Size: M"), "M")
        self.assertEqual(clean_size("Size: XL"), "XL")
        self.assertIsNone(clean_size(None))

    def test_clean_gender(self):
        self.assertEqual(clean_gender("Gender: Men"), "Men")
        self.assertEqual(clean_gender("Gender: Unisex"), "Unisex")
        self.assertIsNone(clean_gender(None))

    def test_transform_data(self):
        raw_data = [
            # Data valid
            {
                "Title": "T-shirt 2",
                "Price": "$102.15",
                "Rating": "Rating: ⭐ 3.9 / 5",
                "Colors": "3 Colors",
                "Size": "Size: M",
                "Gender": "Gender: Women",
                "timestamp": "2026-06-26 11:21:38"
            },
            # Data valid kedua
            {
                "Title": "Hoodie 3",
                "Price": "$496.88",
                "Rating": "Rating: ⭐ 4.8 / 5",
                "Colors": "3 Colors",
                "Size": "Size: L",
                "Gender": "Gender: Unisex",
                "timestamp": "2026-06-26 11:21:38"
            },
            # Data duplikat dari data kedua
            {
                "Title": "Hoodie 3",
                "Price": "$496.88",
                "Rating": "Rating: ⭐ 4.8 / 5",
                "Colors": "3 Colors",
                "Size": "Size: L",
                "Gender": "Gender: Unisex",
                "timestamp": "2026-06-26 11:21:38"
            },
            # Data invalid: Unknown Product
            {
                "Title": "Unknown Product",
                "Price": "$100.00",
                "Rating": "Rating: ⭐ Invalid Rating / 5",
                "Colors": "5 Colors",
                "Size": "Size: M",
                "Gender": "Gender: Men",
                "timestamp": "2026-06-26 11:21:38"
            },
            # Data invalid: Price Unavailable
            {
                "Title": "Pants 16",
                "Price": "Price Unavailable",
                "Rating": "Rating: Not Rated",
                "Colors": "8 Colors",
                "Size": "Size: S",
                "Gender": "Gender: Men",
                "timestamp": "2026-06-26 11:21:38"
            }
        ]
        
        df = transform_data(raw_data)
        
        # Seharusnya menyisakan hanya 2 data valid
        self.assertEqual(len(df), 2)
        
        # Cek tipe data
        self.assertEqual(df.loc[0, "Title"], "T-shirt 2")
        self.assertEqual(df.loc[0, "Price"], 1634400.0)
        self.assertEqual(df.loc[0, "Rating"], 3.9)
        self.assertEqual(df.loc[0, "Colors"], 3)
        self.assertEqual(df.loc[0, "Size"], "M")
        self.assertEqual(df.loc[0, "Gender"], "Women")
        
        self.assertEqual(df.loc[1, "Title"], "Hoodie 3")
        self.assertEqual(df.loc[1, "Price"], 496.88 * 16000)
        self.assertEqual(df.loc[1, "Rating"], 4.8)
        self.assertEqual(df.loc[1, "Colors"], 3)
        self.assertEqual(df.loc[1, "Size"], "L")
        self.assertEqual(df.loc[1, "Gender"], "Unisex")

    def test_transform_empty_data(self):
        df = transform_data([])
        self.assertTrue(df.empty)
