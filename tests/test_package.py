import og_django_utils


def test_package_version():
    """Test that package has a version"""
    assert hasattr(og_django_utils, "__version__")
    assert isinstance(og_django_utils.__version__, str)
    assert len(og_django_utils.__version__) > 0


def test_package_import():
    """Test that package can be imported"""
    assert og_django_utils is not None


def test_django_compatibility():
    """Test Django 4.x compatibility"""
    import django

    django_version = tuple(map(int, django.__version__.split(".")[:2]))
    assert django_version >= (4, 2), f"Django version {django.__version__} is not 4.2+"


def test_stdimage_compatibility():
    """Test that django-stdimage is compatible"""
    from stdimage.models import StdImageField

    assert StdImageField is not None


def test_version_matches_installed_metadata():
    """__version__ is the single source of the package version"""
    from importlib.metadata import version

    assert og_django_utils.__version__ == version("og-django-utils")


def test_templates_render_with_package_installed():
    """Every templatetags module must import, or all template rendering breaks"""
    from django.template import engines

    assert engines["django"].from_string("ok").render({}) == "ok"
