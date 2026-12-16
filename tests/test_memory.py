import unittest

from memory.hindsight_manager import (
    get_customer_bank_id,
    store_customer_memory,
    recall_customer_memory
)


class TestCustomerMemory(unittest.TestCase):

    def test_customer_bank_is_separate(self):
        bank_one = get_customer_bank_id("CUST001")
        bank_two = get_customer_bank_id("CUST002")

        self.assertNotEqual(bank_one, bank_two)

    def test_memory_functions_exist(self):
        self.assertTrue(callable(store_customer_memory))
        self.assertTrue(callable(recall_customer_memory))


if __name__ == "__main__":
    unittest.main()
