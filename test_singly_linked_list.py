import os, sys, unittest
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import singly_linked_list

import unittest
from singly_linked_list import Node, LinkedList

class TestNode(unittest.TestCase):
    def test_node_creation(self):
        node = Node(20)
        self.assertEqual(node.data, 20)
        self.assertIsNone(node.next_node)

        node = Node("Hello, world!")
        self.assertEqual(node.data, "Hello, world!")
        self.assertIsNone(node.next_node)

        node = Node(None)
        self.assertIsNone(node.data)
        self.assertIsNone(node.next_node)

        node = Node(True)
        self.assertTrue(node.data)
        self.assertIsNone(node.next_node)


class TestLinkedList(unittest.TestCase):
    def test_linked_list_creation(self):
        linked_list = LinkedList()
        self.assertIsNone(linked_list.head)

    def test_insert_tail(self):
        linked_list = LinkedList()
        linked_list.insert_tail("tail")
        self.assertEqual(str(linked_list), "tail")

        linked_list.insert_tail("tail_2")
        self.assertEqual(str(linked_list), "tail -> tail_2")

        linked_list.insert_tail("tail_3")
        self.assertEqual(str(linked_list), "tail -> tail_2 -> tail_3")

    def test_insert_head(self):
        linked_list = LinkedList()
        linked_list.insert_head("head")
        self.assertEqual(str(linked_list), "head")

        linked_list.insert_head("head_2")
        self.assertEqual(str(linked_list), "head_2 -> head")

        linked_list.insert_head("head_3")
        self.assertEqual(str(linked_list), "head_3 -> head_2 -> head")

    def test_insert_nth(self):
        linked_list = LinkedList()
        linked_list.insert_nth(1, "fourth")
        self.assertEqual(str(linked_list), "fourth")

        linked_list.insert_nth(0, "first")
        self.assertEqual(str(linked_list), "first -> fourth")

        linked_list.insert_nth(2, "second")
        self.assertEqual(str(linked_list), "first -> second -> fourth")

    def test_delete_head(self):
        linked_list = LinkedList()
        linked_list.insert_tail("first")
        linked_list.insert_tail("second")
        linked_list.insert_tail("third")
        self.assertEqual(linked_list.delete_head(), "first")
        self.assertEqual(str(linked_list), "second -> third")

        with self.assertRaises(IndexError):
            linked_list.delete_head()

    def test_delete_tail(self):
        linked_list = LinkedList()
        linked_list.insert_tail("first")
        linked_list.insert_tail("second")
        linked_list.insert_tail("third")
        self.assertEqual(linked_list.delete_tail(), "third")
        self.assertEqual(str(linked_list), "first -> second")

        with self.assertRaises(IndexError):
            linked_list.delete_tail()

    def test_delete_nth(self):
        linked_list = LinkedList()
        linked_list.insert_tail("first")
        linked_list.insert_tail("second")
        linked_list.insert_tail("third")
        self.assertEqual(linked_list.delete_nth(1), "second")
        self.assertEqual(str(linked_list), "first -> third")

        with self.assertRaises(IndexError):
            linked_list.delete_nth(5)

        with self.assertRaises(IndexError):
            linked_list.delete_nth(-1)

    def test_is_empty(self):
        linked_list = LinkedList()
        self.assertTrue(linked_list.is_empty())

        linked_list.insert_tail("first")
        self.assertFalse(linked_list.is_empty())

    def test_reverse(self):
        linked_list = LinkedList()
        linked_list.insert_tail("first")
        linked_list.insert_tail("second")
        linked_list.insert_tail("third")
        linked_list.reverse()
        self.assertEqual(str(linked_list), "third -> second -> first")

    def test_iter(self):
        linked_list = LinkedList()
        linked_list.insert_tail("tail")
        linked_list.insert_tail("tail_1")
        linked_list.insert_tail("tail_2")
        self.assertEqual(list(linked_list), ["tail", "tail_1", "tail_2"])

    def test_len(self):
        linked_list = LinkedList()
        self.assertEqual(len(linked_list), 0)

        linked_list.insert_tail("tail")
        self.assertEqual(len(linked_list), 1)

        linked_list.insert_head("head")
        self.assertEqual(len(linked_list), 2)

        _ = linked_list.delete_tail()
        self.assertEqual(len(linked_list), 1)

        _ = linked_list.delete_head()
        self.assertEqual(len(linked_list), 0)

    def test_getitem(self):
        linked_list = LinkedList()
        for i in range(0, 10):
            linked_list.insert_nth(i, i)
        self.assertTrue(all(str(linked_list[i]) == str(i) for i in range(0, 10)))

        with self.assertRaises(ValueError):
            linked_list[-10]

        with self.assertRaises(ValueError):
            linked_list[len(linked_list)]

    def test_setitem(self):
        linked_list = LinkedList()
        for i in range(0, 10):
            linked_list.insert_nth(i, i)
        linked_list[0] = 666
        self.assertEqual(linked_list[0], 666)

        linked_list[5] = -666
        self.assertEqual(linked_list[5], -666)

        with self.assertRaises(ValueError):
            linked_list[-10]

        with self.assertRaises(ValueError):
            linked_list[len(linked_list)]


if __name__ == "__main__":
    unittest.main()