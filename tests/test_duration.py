import unittest

from Analysis_Engine.duration import(
    calculate_duration,
    convert_to_milliseconds,
    convert_to_seconds
)

class TestDuration(unittest.TestCase):
    def test_normal_duration(self):
        result=calculate_duration(
            1_000_000_000,
            3_000_000_000
        )
        
        self.assertEqual(result,2_000_000_000)
        
    def test_milliseconds(self):
        result=convert_to_milliseconds(2_000_000_000)
        self.assertEqual(result,2000.0)
        
    def test_seconds(self):
        
        result=convert_to_seconds(2_000_000_000)
        
        self.assertEqual(result,2.0)
        
    def test_invalid_duration(self):
        with self.assertRaises(ValueError):
            calculate_duration(300,100)
            
if __name__=="__main__":
    unittest.main()