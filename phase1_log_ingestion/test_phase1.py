import unittest
from .structured_parser import StructuredLogParser
from .preprocessor import Preprocessor
from .drain_parser import AdvancedDrainParser

class TestPhase1(unittest.TestCase):
    def setUp(self):
        self.config = {
            "preprocessing": {"lowercase": True, "mask_ips": True},
            "drain": {"depth": 4, "sim_th": 0.5}
        }
        
    def test_preprocessor(self):
        prep = Preprocessor(self.config)
        res = prep.process("User logged in from 192.168.1.1")
        self.assertEqual(res, "user logged in from <IP>")
        
    def test_structured_parser_json(self):
        parser = StructuredLogParser()
        res = parser.parse('{"level": "ERROR", "message": "Failed", "user": "test"}')
        self.assertTrue(res["is_structured"])
        self.assertEqual(res["log_level"], "ERROR")
        
    def test_structured_parser_csv(self):
        parser = StructuredLogParser()
        res = parser.parse('2023-01-01,INFO,Process started')
        # It should parse as CSV
        self.assertTrue(res["is_structured"])
        self.assertEqual(res["format"], "csv")
        
    def test_drain_parser(self):
        parser = AdvancedDrainParser(self.config)
        res = parser.parse("2023-01-01 10:00:00 INFO User 123 logged in")
        self.assertIn("template_id", res)
        self.assertIn("template_pattern", res)

if __name__ == '__main__':
    unittest.main()
