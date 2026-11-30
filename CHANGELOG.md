# Changelog

All notable changes to this project are documented here. The project follows
[Semantic Versioning](https://semver.org/).

## 2.0.1 - 2026-11-30

### Fixed

- `progressive-images.js`: removed a stray `setTimeout()` call that threw a `TypeError` in `removeLoader`, so the
  spinner of images rendered with `loader=True` was never hidden.

### Changed

- Removed the obsolete Grunt, Compass and CoffeeScript build in `frontend_src/`. The CoffeeScript source was
  older than the shipped JavaScript, which had been fixed by hand, so the static JS and CSS are now the source
  and are edited directly.
- Upgraded all locked development and test dependencies in `uv.lock`. This does not change what projects
  using the package install.

## 2.0.0 - 2026-11-30

### Breaking changes

- **Removed `og_django_utils.secure_media`.** Its file-serving part did not work on any supported Django version:
  its URLs used `django.conf.urls.url` (removed in Django 4.0), and its views needed the unmaintained
  `django-sendfile`. Its model fields still imported, so they may be referenced by existing models.
  If a project's migrations reference `og_django_utils.secure_media.fields.*`, replace those fields with
  Django's `FileField` / `ImageField` (or stdimage's `StdImageField`) in the models and the migration files
  before upgrading.
- **Removed the `encrypted_media_paths` extra** (`cryptography`), which only `secure_media` used.
- **Removed `og_django_utils.custom_permissions.auth_backends`**, which was an empty module.
- **Removed the `packaging` dependency**, which was only used by dead code.

### Fixed

- Adding `og_django_utils` to `INSTALLED_APPS` no longer breaks all template rendering when `six` is not
  installed. `six` has been removed from the code entirely.
- `custom_permissions`: setting `CUSTOM_PERMISSIONS_MODULE` no longer makes `migrate` crash with
  `AttributeError`.
- `custom_permissions`: `UserCustomPermissionMixin.has_custom_perm()` returned `None` for names with the
  `custom_permissions.` prefix; it now checks them like short names.
- `custom_permissions`: permissions are now created once per `migrate` run instead of once per installed app.
- `{% render_progressive %}` and `{% render_progressive_as_bg %}` no longer raise `AttributeError` for an empty
  image field; they fall back to `default_image` as intended.
- `og_django_utils.__version__` now matches the package version (it said `1.0.0`).

### Added

- Support for Django 5.2 and 6.1 and Python 3.15, tested in CI.
- `progressbar` extra (`og-django-utils[progressbar]`) for the `rendervariations_safe` command, which now
  explains what to install when `progressbar2` is missing.
- CI now really tests each Django version in the matrix; before, every row ran against the locked Django 4.2.
- Tests for custom permissions, `SafePath` and the progressive image template tags.
- README with documentation for every module, `LICENSE` (BSD 3-Clause), `THIRD_PARTY_NOTICES.md` and this
  changelog.

### Changed

- The package is licensed under the BSD 3-Clause License. The progressive image script and styles, adapted
  from [progressively](https://github.com/thinker3197/progressively), keep their MIT notice.
- The version is defined once, in `og_django_utils/__init__.py`.

## 1.2.0 - 2026-07-21

### Added

- `NamedEnum` subclasses can be iterated over: `list(MyEnum)` returns the member values.

## 1.1.0 - 2026-02-26

### Added

- Support for Django 6.0.
- tox configuration for testing the full Python × Django matrix locally.
- `og_django_utils.utils.storage.get_storage_class()`, a replacement for the helper Django 5.1 removed.

## 1.0.0 - 2025-12-23

### Changed

- Modernized packaging: `pyproject.toml`, uv, ruff and a GitHub Actions CI.
- Requires Python 3.10+ and Django 4.2+; upgraded django-stdimage to 6.x.
