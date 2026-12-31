import sys
import os
import unittest
from unittest.mock import MagicMock
from PIL import Image

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))
from src.ocr_utils import generate_latex_header

class TestBatching(unittest.TestCase):
    def test_batching(self):
        # Mock client and chat
        mock_client = MagicMock()
        mock_chat = MagicMock()
        mock_client.chats.create.return_value = mock_chat
        
        # Mock response
        mock_response = MagicMock()
        mock_response.text = "Mock Header"
        mock_chat.send_message.return_value = mock_response
        
        # Create dummy images
        images = [Image.new('RGB', (10, 10)) for _ in range(10)]
        
        # Call function
        header = generate_latex_header(mock_client, "model-name", images)
        
        # Verify calls
        # 10 images, batch size 3 -> batches of 3, 3, 3, 1
        # Calls:
        # 1. First batch (3 images)
        # 2. Second batch (3 images)
        # 3. Third batch (3 images)
        # 4. Fourth batch (1 image)
        # 5. Final trigger
        # Total 5 calls
        
        self.assertEqual(mock_chat.send_message.call_count, 5)
        
        # Verify first call has prompt + 3 images
        args, _ = mock_chat.send_message.call_args_list[0]
        content = args[0]
        self.assertTrue(isinstance(content[0], str)) # Prompt
        self.assertEqual(len(content), 4) # Prompt + 3 images
        
        # Verify last call is just text
        args, _ = mock_chat.send_message.call_args_list[-1]
        content = args[0]
        self.assertTrue(isinstance(content, str))
        self.assertIn("generate the LaTeX header", content)

if __name__ == '__main__':
    unittest.main()
