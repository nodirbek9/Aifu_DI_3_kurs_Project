
"""Amallar tarixi. Mas'ul: Jasurbek T."""

from datetime import datetime


class History:
    def __init__(self, storage):
        self.storage = storage
        self.records = storage.load("history") or []

    def add_record(self, action, isbn, member_id=None):
        actions = ["borrow", "return", "add_book", "remove_book"]

        if action not in actions:
            raise ValueError("Noto'g'ri action!")

        record = {
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "action": action,
            "isbn": isbn,
            "member_id": member_id
        }

        self.records.append(record)
        self.storage.save("history", self.records)

    def get_all(self):
        return [record.copy() for record in reversed(self.records)]

    def get_by_member(self, member_id):
        return [
            record.copy()
            for record in reversed(self.records)
            if record["member_id"] == member_id
        ]

    def get_by_isbn(self, isbn):
        return [
            record.copy()
            for record in reversed(self.records)
            if record["isbn"] == isbn
        ]

    def get_by_action(self, action):
        return [
            record.copy()
            for record in reversed(self.records)
            if record["action"] == action
        ]

    def last(self, n=10):
        if not isinstance(n, int) or n <= 0:
            return []

        return [
            record.copy()
            for record in reversed(self.records[-n:])
        ]

    def count_by_action(self):
        result = {}

        for record in self.records:
            action = record["action"]
            result[action] = result.get(action, 0) + 1

        return result

    def clear(self):
        self.records = []
        self.storage.save("history", self.records)
