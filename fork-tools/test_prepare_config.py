import unittest
from prepare_config import configuration


class ConfigTests(unittest.TestCase):
    def test_simulator_offline(self):
        result = configuration({}, simulator_only=True)
        self.assertEqual(result['api_id'], '0')
        self.assertEqual(len(result['api_hash']), 32)
        self.assertFalse(result['enable_icloud'])

    def test_device_needs_credentials(self):
        with self.assertRaises(ValueError):
            configuration({})

    def test_device_valid(self):
        result = configuration({'TG_API_ID': '12345', 'TG_API_HASH': 'a'*32, 'APPLE_TEAM_ID': 'ABCD123456', 'CLIENT_BUNDLE_ID': 'com.example.client'})
        self.assertEqual(result['bundle_id'], 'com.example.client')
        self.assertEqual(result['api_id'], '12345')

    def test_official_id_rejected(self):
        with self.assertRaises(ValueError):
            configuration({'TG_API_ID': '8', 'TG_API_HASH': 'a'*32}, True)

    def test_official_bundle_rejected(self):
        with self.assertRaises(ValueError):
            configuration({'CLIENT_BUNDLE_ID': 'ph.telegra.Telegraph'}, True)

    def test_partial_credentials_rejected(self):
        with self.assertRaises(ValueError):
            configuration({'TG_API_ID': '12345'}, True)


if __name__ == '__main__':
    unittest.main()
