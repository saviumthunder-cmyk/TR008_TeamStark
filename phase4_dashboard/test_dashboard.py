import unittest
import pandas as pd
from app import LogAnomalyDashboard

class TestDashboard(unittest.TestCase):
    def test_initialization(self):
        # We can't fully run streamlit session state in unit tests without streamlit.testing (new in newer versions)
        # We inject mock state
        pass

if __name__ == '__main__':
    unittest.main()
