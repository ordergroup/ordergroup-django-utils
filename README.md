# og-django-utils

[![CI](https://github.com/ordergroup/ordergroup-django-utils/actions/workflows/ci.yml/badge.svg)](https://github.com/ordergroup/ordergroup-django-utils/actions/workflows/ci.yml)
[![License: BSD-3-Clause](https://img.shields.io/badge/license-BSD--3--Clause-blue.svg)](https://github.com/ordergroup/ordergroup-django-utils/blob/main/LICENSE)

Shared Django utilities that [Order Group](https://ordergroup.pl) has built and used across client projects
since 2017: model enums, upload path helpers, custom (non-model) permissions, progressive image loading,
admin filters and a few management commands.

- **Python:** 3.10 – 3.15
- **Django:** 4.2, 5.0, 5.1, 5.2, 6.0 and 6.1 (the versions tested in CI)

## Contents

- [Installation](#installation)
- [What's inside](#whats-inside)
- [Enums: `NamedEnum`](#enums-namedenum)
- [Safe upload paths: `SafePath`](#safe-upload-paths-safepath)
- [Custom permissions](#custom-permissions)
- [Progressive images](#progressive-images)
- [Admin select filter](#admin-select-filter)
- [Smaller helpers](#smaller-helpers)
- [Management commands](#management-commands)
- [Development](#development)
- [Changelog](#changelog)
- [License](#license)

## Installation

The package is not published on PyPI. Install it from GitHub, pinned to a release tag:

```bash
pip install "og-django-utils @ git+https://github.com/ordergroup/ordergroup-django-utils.git@v2.0.0"
```

or, with uv:

```bash
uv add "og-django-utils @ git+https://github.com/ordergroup/ordergroup-django-utils.git@v2.0.0"
```

Add the package to `INSTALLED_APPS`. It has no models of its own, but this is what makes its template tags,
templates, static files and management commands available:

```python
INSTALLED_APPS = [
    # ...
    "og_django_utils",
]
```

Some features integrate with packages your project may already use (Django REST framework,
django-filebrowser) and only work when those are installed; the table below lists them. The
`rendervariations_safe` command needs `progressbar2`, which you can pull in with an extra:

```bash
pip install "og-django-utils[progressbar] @ git+https://github.com/ordergroup/ordergroup-django-utils.git@v2.0.0"
```

## What's inside

| Module | What it gives you | Extra packages needed |
| --- | --- | --- |
| `og_django_utils.utils.named_enum` | `NamedEnum`: integer enums with display names and choices | none |
| `og_django_utils.utils.serializers` | DRF fields for `NamedEnum` | `djangorestframework` |
| `og_django_utils.utils.safe_paths` | `SafePath`: ASCII-safe, de-duplicated `upload_to` | none |
| `og_django_utils.custom_permissions` | Permissions that are not tied to a model, declared per app | none |
| `og_django_utils.progressive_images` | `ProgressiveImageField`, a stdimage field for progressive loading | none |
| `og_django_utils.templatetags.progressive` | `{% render_progressive %}` and `{% render_progressive_as_bg %}` | none |
| `og_django_utils.base.admin_filters` | `BaseAdminSelectFilter`: dropdown list filter for the admin | none |
| `og_django_utils.utils.validators` | Password validator: a digit, a lowercase and an uppercase letter | none |
| `og_django_utils.utils.decorators` | `class_view_decorator`: use function decorators on class-based views | none |
| `og_django_utils.utils.middleware` | `CriticalLogMiddleware`: logs unhandled exceptions with request context | none |
| `og_django_utils.utils.storage` | `get_storage_class()`, a replacement for the helper removed from Django | none |
| `og_django_utils.utils.images` | `FileObjectExtended`: django-filebrowser versions with WebP copies | `django-filebrowser` |
| Management commands | `call_function`, `makemigrations_plus`, `rendervariations_safe` | `progressbar2` (`rendervariations_safe` only, `[progressbar]` extra) |

## Enums: `NamedEnum`

An integer enum whose members get consecutive values (0, 1, 2…) in declaration order, each with a display
name. It is meant for `choices` on small integer model fields.

```python
from django.db import models
from og_django_utils.utils.named_enum import En, NamedEnum


class OrderStatus(NamedEnum):
    NEW = En("New")
    PAID = En("Paid")
    SHIPPED = En()  # no name given: the attribute name ("SHIPPED") is used


class Order(models.Model):
    status = OrderStatus.as_field(default=OrderStatus.NEW)  # a SmallIntegerField with choices
```

```python
OrderStatus.PAID              # 1
OrderStatus.choices           # [(0, "New"), (1, "Paid"), (2, "SHIPPED")]
OrderStatus.names             # {0: "New", 1: "Paid", 2: "SHIPPED"}
OrderStatus.name(1)           # "Paid"
OrderStatus.named("Paid")     # 1 (None if there is no such name)
list(OrderStatus)             # [0, 1, 2]
```

With Django REST framework installed, `og_django_utils.utils.serializers` provides two fields:

- `NamedEnumSerializerField(enum=OrderStatus)` exposes the display name in the API (`"Paid"`) and converts it
  back to the integer on input.
- `NamedEnumOptionsSerializerField` returns an enum's `choices`, for listing the options.

## Safe upload paths: `SafePath`

A callable for `FileField.upload_to`. It turns the file name into an ASCII slug (Polish characters are
transliterated, spaces and punctuation removed), adds a random suffix so names don't collide, and keeps
the extension.

```python
from og_django_utils.utils.safe_paths import SafePath


class Invoice(models.Model):
    pdf = models.FileField(upload_to=SafePath("documents/invoices"))
    # "Faktura źółć 2024.PDF" -> "documents/invoices/fakturazolc2024_49b220a688.PDF"

    scan = models.FileField(upload_to=SafePath("documents/scans", add_hash=False))
    # "Skan umowy.jpg" -> "documents/scans/skanumowy.jpg"
```

- `path` can also be a callable `(instance, filename) -> path`. The directory it returns is used as is; only
  the file name is made safe.
- The suffix is 10 characters long by default. Change it per field with `hash_length=` or for the whole
  project with the `FILE_RANDOM_HASH_LENGTH` setting.
- `SafePath` is deconstructible, so it works in migrations.

## Custom permissions

Django permissions are normally attached to a model. This app lets you declare permissions that describe
a capability instead ("can export reports"). They are stored as regular `auth.Permission` rows under one
shared content type, so they can be assigned to users and groups in the admin and checked with
`user.has_perm()`.

1. Add the app:

   ```python
   INSTALLED_APPS = [
       # ...
       "og_django_utils.custom_permissions",
   ]
   ```

2. In any installed app, create a `permissions.py` module with a `CUSTOM_PERMISSIONS` list of
   `(codename, name)` pairs:

   ```python
   # reports/permissions.py
   CUSTOM_PERMISSIONS = [
       ("export_reports", "Can export reports"),
       ("view_financials", "Can view financial data"),
   ]
   ```

3. Run `migrate`. The permissions are created (or left as they are) after every migration run.

Checking a permission:

```python
user.has_perm("custom_permissions.export_reports")
```

Protecting views:

```python
from og_django_utils.custom_permissions.decorators import (
    custom_permission_required,
    require_custom_permission,
)


@require_custom_permission("export_reports")  # the "custom_permissions." prefix is added for you
def export_view(request): ...


@custom_permission_required("export_reports")  # the same, for class-based views
class ExportView(View): ...
```

By default an anonymous user is redirected to the login page, and a logged-in user without the
permission gets a 403. Use `raise_exception` and `raise_exception_for_users_only` to change that.

If your user model uses `UserCustomPermissionMixin`, `user.has_custom_perm("export_reports")` does the same check
and accepts the name with or without the prefix.

Optional settings:

- `CUSTOM_PERMISSIONS_MODULE`: dotted path to one more module with a `CUSTOM_PERMISSIONS` list, for
  permissions that don't belong to a particular app (e.g. `"config.permissions"`).
- `CUSTOM_PERMISSIONS_APP_LABEL`: the label used as the permission prefix (default `"custom_permissions"`).

## Progressive images

Show a small, blurred thumbnail first and swap in the full image once it is in the viewport, in the style of
Medium. It has three parts.

**1. The model field.** `ProgressiveImageField` is a
[django-stdimage](https://github.com/codingjoe/django-stdimage) `StdImageField`. It needs a small variation
for the placeholder, named `min` by default:

```python
from og_django_utils.progressive_images.fields import ProgressiveImageField


class Article(models.Model):
    cover = ProgressiveImageField(
        upload_to="covers",
        variations={
            "min": {"width": 40, "height": 40},
            "small": {"width": 600, "height": 400},
            "large": {"width": 1600, "height": 1000},
        },
    )
```

Unlike the plain stdimage field, it does not fail when the source file of a variation is missing; it prints
a message and moves on.

**2. The template tags:**

```django
{% load progressive static %}

<link rel="stylesheet" href="{% static 'og_django_utils/css/progressive-images.css' %}">

{% render_progressive article.cover "large" classes="img-fluid" %}
{% render_progressive article.cover "large" sm_variation="small" %}
{% render_progressive_as_bg article.cover "large" classes="hero" %}

<script src="{% static 'og_django_utils/js/progressive-images.js' %}"></script>
<script>renderProgressiveImages();</script>
```

The arguments, after the image, are:

| Argument | Default | Meaning |
| --- | --- | --- |
| `variation` | none (the original image) | variation to load in full |
| `classes` | `""` | CSS classes on the `<img>`, or on the `<div>` for `_as_bg` |
| `min_variation` | `"min"` | variation used as the blurred placeholder |
| `sm_variation` | none | variation loaded instead on narrow screens (below 600 px) |
| `always_load` | `False` | load even when the image is outside the viewport |
| `wrapper_classes`, `loader`, `progressbar` | | `render_progressive` only: classes on `<figure>`, a spinner, a progress bar |
| `default_image` | `""` | URL to use when the field has no file |
| `data_*` | | any keyword argument starting with `data_` becomes a `data-*` attribute |

With `PROGRESSIVE_IMAGES_FILEBROWSER = True` (and django-filebrowser installed), the tags use filebrowser
versions instead of stdimage variations. In that mode, a truthy `webp_user` variable in the template context
makes them serve the versions' WebP copies.

**3. Rendering variations in bulk.** `rendervariations_safe` renders the variations of existing images, in
parallel and with a progress bar (needs the `[progressbar]` extra):

```bash
python manage.py rendervariations_safe articles.Article.cover
python manage.py rendervariations_safe articles.Article.cover --replace  # re-render existing ones
```

The script and styles are adapted from [progressively](https://github.com/thinker3197/progressively)
(MIT License, see [Third-party code](#third-party-code)).

## Admin select filter

`BaseAdminSelectFilter` is a list filter for the Django admin that shows a dropdown instead of a long list of
links, which helps when there are many related objects to choose from.

```python
from og_django_utils.base.admin_filters import BaseAdminSelectFilter


class CustomerFilter(BaseAdminSelectFilter):
    class Meta:
        model = Customer


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_filter = [CustomerFilter]
```

By default the filter:

- filters on `<model name>_id` (here `customer_id`); set `field_to_filter_against` to change it;
- labels each option `[id] name`; set `field_to_display` or override `create_display_title()`;
- lists all objects ordered by `name`; set `field_to_order` or override `get_queryset_for_lookup()`.

## Smaller helpers

**Password validator.** Requires at least one digit, one lowercase and one uppercase letter:

```python
AUTH_PASSWORD_VALIDATORS = [
    # ...
    {"NAME": "og_django_utils.utils.validators.OneNumericAndUppercaseValidator"},
]
```

**Decorating class-based views.** `class_view_decorator` applies a function decorator to a view class's
`dispatch()`:

```python
from django.contrib.auth.decorators import login_required
from og_django_utils.utils.decorators import class_view_decorator


@class_view_decorator(login_required)
class DashboardView(TemplateView): ...
```

**Critical error logging.** `CriticalLogMiddleware` logs every unhandled exception except `Http404` and
`PermissionDenied` to the `critical` logger, with the user, URL and traceback. Add it to `MIDDLEWARE` and
configure a `critical` logger in `LOGGING`:

```python
MIDDLEWARE = [
    # ...
    "og_django_utils.utils.middleware.CriticalLogMiddleware",
]
```

**Storage classes.** `get_storage_class()` replaces `django.core.files.storage.get_storage_class`, which
Django 5.1 removed. It accepts a storage alias from `STORAGES` or a dotted path, and returns the class:

```python
from og_django_utils.utils.storage import get_storage_class

get_storage_class("default")
get_storage_class("django.core.files.storage.FileSystemStorage")
```

**django-filebrowser versions with WebP.** `og_django_utils.utils.images.FileObjectExtended` extends
filebrowser's `FileObject` so that each generated version also gets a `.webp` copy. It also adds `is_webm()`
and `get_gif_frame()`, which returns the first frame of a GIF as a JPEG. It requires `django-filebrowser`.

## Management commands

| Command | What it does |
| --- | --- |
| `call_function <dotted.path>` | Imports and calls a function with no arguments, e.g. `python manage.py call_function myapp.tasks.rebuild_index`. |
| `makemigrations_plus` | Runs `makemigrations`, then `git add`s every new or changed file in a `migrations/` directory. Needs `git` and must run from inside the repository. |
| `rendervariations_safe <app.Model.field>…` | Renders `ProgressiveImageField` variations, see [Progressive images](#progressive-images). |

## Development

The project uses [uv](https://docs.astral.sh/uv/) and [tox](https://tox.wiki/).

```bash
uv sync --all-extras                         # create .venv with the dev tools
uv run pytest                                # tests on the locked Django version
uv run ruff check og_django_utils tests      # lint
uv run ruff format og_django_utils tests     # format
uv run tox                                   # full Python × Django matrix, plus lint
uv build                                     # build sdist and wheel into dist/
```

CI on GitHub Actions runs the test matrix and the lint checks for every pull request to `main` and `dev`.

### Front-end assets

The compiled `progressive-images.js` and `.css` in `og_django_utils/static/` are committed. Their sources
(CoffeeScript and SCSS) are in `frontend_src/`, and they are built with a legacy Grunt + Compass setup:

```bash
cd frontend_src
npm install
npx grunt coffee:compile compass:main:compile
```

Compass is no longer maintained. For small changes it is usually easier to edit the compiled files and the
sources by hand and keep them in sync.

## Changelog

See [CHANGELOG.md](https://github.com/ordergroup/ordergroup-django-utils/blob/main/CHANGELOG.md).

## License

Copyright (c) 2017-2026, Order Group sp. z o.o. Released under the
[BSD 3-Clause License](https://github.com/ordergroup/ordergroup-django-utils/blob/main/LICENSE).

### Third-party code

The progressive image script and styles are adapted from
[progressively](https://github.com/thinker3197/progressively), Copyright (c) 2016 Ashish, under the MIT License.
The full notice is in
[THIRD_PARTY_NOTICES.md](https://github.com/ordergroup/ordergroup-django-utils/blob/main/THIRD_PARTY_NOTICES.md).
