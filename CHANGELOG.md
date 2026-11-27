# Changelog

All notable changes to this project are documented in this file.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [1.0.0] - Unreleased

Supported CKAN versions: **2.9, 2.10, 2.11 and 2.12** (Python 3.6+).

### Added
- Support for CKAN 2.11 and 2.12 (SQLAlchemy 2.0), while keeping CKAN 2.9 and 2.10 support.
- CSRF token on the admin form, which CKAN 2.10+ requires for POST forms
  (not added on CKAN 2.9, which has no CSRF protection).
- Test suite (pytest) for the actions, permissions, admin page and home page.

### Changed
- The homepage shows two default images (`background_BixbyCreekBridge.jpg` and
  `background_SardineLake.jpg` from `public/assets/`) whenever no slide has an
  image, not only before the slider is first saved.
- The `hero_slider` table is created on start-up when the database is reachable.
  If it is not, CKAN logs a warning and keeps running; create the table with
  `ckan -c ckan.ini heroslideradmin initdb`.
- `hero_slider_update` now returns the saved slider as a dictionary, so the API
  can return it as JSON.
- Refused access to the admin page now returns 403 instead of 401.
- The stylesheet loads images from `/assets/...` (the extension's public folder),
  so they display when the CSS is served by webassets. If CKAN runs under a
  sub-path, these image paths need adjusting.
- The plugin is now a single class, and templates load assets with `{% asset %}`.
- Python 3 classifiers and `python_requires='>=3.6'` in `setup.py`.
- The README covers installation and setup on the supported versions only.

### Fixed
- Uploading a hero image failed with HTTP 500 on CKAN 2.12 (`KeyError:
  'ckan.files.default_storages.hero'`). Hero images now use the local storage
  (`<ckan.storage_path>/storage/uploads/hero/`) when no CKAN 2.12 file storage is
  configured for them, and PNG, GIF and JPEG uploads are allowed by default
  (`ckan.upload.hero.types` / `ckan.upload.hero.mimetypes` in `ckan.ini` to
  change this). An unsupported file type now shows an error message instead
  of HTTP 500, and the `h.uploads_enabled` deprecation warning is gone.
- CKAN 2.11+ did not start with the plugin enabled, because
  `toolkit.add_ckan_admin_tab` was removed there. On 2.11+ the
  "Hero Slider Config" tab is now added in `templates/admin/base.html`.
- The homepage returned HTTP 500 when the hero slider was shown, because
  CKAN's search box snippet did not get `search_facets`. Pass it through with
  `{% snippet 'home/snippets/hero_slider.html', search_facets=search_facets %}`.
- The `hero_slider_list` auth check was registered as the action itself.
- A failed save on the admin page crashed because `abort` was not defined.
- The JavaScript bundle was not minified: `webassets.yml` used `filter:` instead
  of `filters:`.
- Background images in the stylesheet pointed at the wrong URL.

### Removed
- Support for CKAN 2.8 and earlier, and for Python 2 (including CKAN 2.9 on
  Python 2.7).
- The Pylons controller and routes, the `paster` command and its entry point,
  Fanstatic `resource.config`, and the `{% resource %}` template snippets.
- The Travis CI scripts (`bin/`).