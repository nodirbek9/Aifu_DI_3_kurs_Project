
from history import History


class FakeStorage:
    def __init__(self):
        self.data = {}

    def load(self, name):
        return self.data.get(name, [])

    def save(self, name, items):
        self.data[name] = items.copy()


storage = FakeStorage()
h = History(storage)

h.add_record("borrow", "111", 1)
h.add_record("return", "111", 1)

print("Oxirgi yozuv:", h.last(1))
print("Barcha tarix:", h.get_all())
print("Amallar soni:", h.count_by_action())
print("A'zo tarixi:", h.get_by_member(1))
print("Kitob tarixi:", h.get_by_isbn("111"))

h.clear()

print("Tozalangandan keyin:", h.get_all())
