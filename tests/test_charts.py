"""Grafik yardımcı fonksiyonu testleri (ekran gerektirmez)."""

import unittest

from gui.charts import bar_height


class BarHeightTests(unittest.TestCase):
    """bar_height: değerden çubuk yüksekliği hesabı."""

    def test_max_value_gets_full_height(self):
        """En büyük değer tam yüksekliği alır."""
        self.assertEqual(bar_height(500, 500, 200), 200)

    def test_half_value_gets_half_height(self):
        """Yarısı kadar değer yarım yükseklik alır."""
        self.assertEqual(bar_height(250, 500, 200), 100)

    def test_all_zero_gives_zero_height(self):
        """Hiç gelir yoksa sıfıra bölünmez, yükseklik 0 olur."""
        self.assertEqual(bar_height(0, 0, 200), 0)


if __name__ == "__main__":
    unittest.main()
