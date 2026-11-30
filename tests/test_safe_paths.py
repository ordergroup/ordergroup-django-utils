import re

from og_django_utils.utils.safe_paths import SafePath, normalize_polish_chars, safe_ascii


def test_normalize_polish_chars():
    assert normalize_polish_chars("Zażółć gęślą jaźń") == "Zazolc gesla jazn"


def test_safe_ascii():
    assert safe_ascii("Faktura źółć 2024") == "fakturazolc2024"


def test_safe_path_adds_hash_and_keeps_extension():
    path = SafePath("documents/invoices")(None, "Faktura źółć 2024.PDF")
    assert re.fullmatch(r"documents/invoices/fakturazolc2024_[0-9a-f]{10}\.PDF", path)


def test_safe_path_without_hash():
    assert SafePath("avatars", add_hash=False)(None, "Zdjęcie profilowe.jpg") == "avatars/zdjecieprofilowe.jpg"


def test_safe_path_with_callable():
    def upload_to(instance, filename):
        return f"users/42/{filename}"

    assert SafePath(upload_to, add_hash=False)(None, "Ćma.png") == "users/42/cma.png"


def test_safe_path_is_deconstructible():
    path, args, kwargs = SafePath("docs", add_hash=False).deconstruct()
    assert path == "og_django_utils.utils.safe_paths.SafePath"
