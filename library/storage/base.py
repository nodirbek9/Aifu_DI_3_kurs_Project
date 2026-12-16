"""Saqlash uchun umumiy interfeys. Hamma storage shu klassdan meros oladi."""
from abc import ABC, abstractmethod


class Storage(ABC):
    """Ma'lumot "collection" nomi bilan saqlanadi: "books", "members", "loans", "history".
    Har bir collection - dict'lar ro'yxati.
    """

    @abstractmethod
    def load(self, collection):
        """collection'dagi dict'lar ro'yxatini qaytaradi. Yo'q bo'lsa bo'sh ro'yxat."""

    @abstractmethod
    def save(self, collection, items):
        """items (dict'lar ro'yxati) ni collection ga yozadi, eskisini almashtiradi."""
