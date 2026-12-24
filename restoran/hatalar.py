"""Sistemin kullanıcıya gösterilebilecek bütün hatalarının ortak üst sınıfı."""


class RestoranHatasi(Exception):
    """Mesajı garsona olduğu gibi gösterilebilir; program çalışmaya devam eder."""
