import unittest
from decimal import Decimal
from pricing import quote


class TestQuote(unittest.TestCase):
    def test_normal_calculation(self):
        self.assertEqual(quote(1000, 500, 0), Decimal('0.0900000'))

    def test_cached_discount_applied(self):
        self.assertEqual(quote(1000, 500, 200), Decimal('0.0841200'))

    def test_all_input_cached(self):
        self.assertEqual(quote(1000, 0, 1000), Decimal('0.0006000'))

    def test_zero_tokens(self):
        self.assertEqual(quote(0, 0, 0), Decimal('0E-7'))

    def test_single_input_token(self):
        self.assertEqual(quote(1, 0, 0), Decimal('0.0000300'))

    def test_single_output_token(self):
        self.assertEqual(quote(0, 1, 0), Decimal('0.0001200'))

    def test_cached_input_cheaper_than_normal(self):
        normal = quote(1000, 0, 0)
        cached = quote(1000, 0, 1000)
        self.assertLess(cached, normal)

    def test_return_type_is_decimal(self):
        result = quote(100, 50, 10)
        self.assertIsInstance(result, Decimal)

    def test_no_rounding_preserves_decimals(self):
        # Nemkreis ketjegyos kerekites nem tortenhet.
        self.assertEqual(quote(7, 3, 2), Decimal('0.0005112'))

    def test_default_cached_is_zero(self):
        self.assertEqual(quote(1000, 500), quote(1000, 500, 0))

    def test_cached_equals_input_allowed(self):
        self.assertEqual(quote(50, 10, 50), Decimal('0.0012300'))

    def test_deterministic(self):
        self.assertEqual(quote(123, 456, 78), quote(123, 456, 78))

    def test_negative_input_raises(self):
        with self.assertRaises(ValueError):
            quote(-1, 0, 0)

    def test_negative_output_raises(self):
        with self.assertRaises(ValueError):
            quote(0, -1, 0)

    def test_negative_cached_raises(self):
        with self.assertRaises(ValueError):
            quote(10, 0, -1)

    def test_cached_greater_than_input_raises(self):
        with self.assertRaises(ValueError):
            quote(5, 0, 10)

    def test_bool_input_rejected(self):
        with self.assertRaises(ValueError):
            quote(True, 0, 0)

    def test_bool_output_rejected(self):
        with self.assertRaises(ValueError):
            quote(0, False, 0)

    def test_float_input_rejected(self):
        with self.assertRaises(ValueError):
            quote(1.5, 0, 0)

    def test_string_input_rejected(self):
        with self.assertRaises(ValueError):
            quote('100', 0, 0)

    def test_none_input_rejected(self):
        with self.assertRaises(ValueError):
            quote(None, 0, 0)


if __name__ == "__main__":
    unittest.main()
