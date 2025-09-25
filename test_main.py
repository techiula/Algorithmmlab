import unittest
from main import read_first_line

class TestMain(unittest.TestCase):
    file_name = 'lab01/inpython/file.txt'g

    def test_read_file(self):
        with open(self.file_name, 'r') as f:
            content = f.read().strip()
        self.assertTrue(len(content) > 0, 'File is empty')

    def test_first_line(self):
        line1 = 'This is the python file read example.'
        self.assertEqual(line1, read_first_line(self.file_name))

if __name__ == '__main__':
    unittest.main()
