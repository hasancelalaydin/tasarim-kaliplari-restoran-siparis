"""Restoran sisteminin etkileşimli konsol menüsü.

Çalıştırma: python menu.py
"""

from restoran.konsol import KonsolMenusu
from restoran.sistem import RestoranSistemi

if __name__ == "__main__":
    KonsolMenusu(RestoranSistemi()).calistir()
