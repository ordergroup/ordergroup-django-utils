from django.db import models
from django.template import engines

from og_django_utils.progressive_images.fields import ProgressiveImageField


class Article(models.Model):
    cover = ProgressiveImageField(
        upload_to="covers",
        blank=True,
        variations={"min": {"width": 40, "height": 40}, "large": {"width": 1600, "height": 1000}},
    )

    class Meta:
        app_label = "tests"


class FakeImage:
    """Stands in for a stdimage file with rendered variations, without touching storage"""

    def __init__(self, url):
        self.url = url

    def __bool__(self):
        return True


class FakeImageWithVariations(FakeImage):
    min = FakeImage("/media/covers/a.min.jpg")
    large = FakeImage("/media/covers/a.large.jpg")


def render(template, **context):
    return engines["django"].from_string("{% load progressive %}" + template).render(context)


def test_render_progressive_uses_min_variation_as_placeholder():
    html = render(
        "{% render_progressive image 'large' classes='img-fluid' data_id=7 %}",
        image=FakeImageWithVariations("/media/covers/a.jpg"),
    )
    assert 'src="/media/covers/a.min.jpg"' in html
    assert 'data-progressive="/media/covers/a.large.jpg"' in html
    assert "img-fluid" in html
    assert "data-id=7" in html


def test_render_progressive_falls_back_to_default_image_for_empty_field():
    html = render("{% render_progressive article.cover 'large' default_image='/static/x.png' %}", article=Article())
    assert 'src="/static/x.png"' in html
    assert 'data-progressive="/static/x.png"' in html


def test_render_progressive_as_bg_falls_back_to_default_image_for_none():
    html = render("{% render_progressive_as_bg image 'large' default_image='/static/x.png' %}", image=None)
    assert "url('/static/x.png')" in html
