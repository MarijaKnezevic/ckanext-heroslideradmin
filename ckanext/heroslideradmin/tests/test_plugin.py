# encoding: utf-8
"""Tests for ckanext-heroslideradmin (CKAN 2.10, 2.11, 2.12)."""
import pytest

import ckan.plugins.toolkit as tk
import ckan.tests.factories as factories
import ckan.tests.helpers as helpers

from ckanext.heroslideradmin import db

ADMIN_URL = '/ckan-admin/hero_slider_admin'


def _auth_headers(user):
    """API token header; works on CKAN 2.9 through 2.12."""
    token = helpers.call_action(
        'api_token_create', context={'user': user['name']},
        user=user['name'], name='test',
    )['token']
    return {'Authorization': token}


@pytest.fixture
def hero_table(clean_db, with_plugins):
    db.create_table()


@pytest.mark.ckan_config('ckan.plugins', 'heroslideradmin')
@pytest.mark.usefixtures('hero_table')
class TestActions(object):

    def test_list_is_empty_initially(self):
        assert helpers.call_action('hero_slider_list') is None

    def test_update_and_list(self):
        sysadmin = factories.Sysadmin()
        context = {'user': sysadmin['name'], 'ignore_auth': False}

        result = helpers.call_action(
            'hero_slider_update', context=context,
            image_url_1='https://example.com/one.jpg',
            hero_text_1='First slide',
        )
        assert result['image_url_1'] == 'https://example.com/one.jpg'

        listed = helpers.call_action('hero_slider_list')
        assert listed['hero_text_1'] == 'First slide'
        assert listed['image_display_url_1'] == 'https://example.com/one.jpg'

    def test_update_is_sysadmin_only(self):
        user = factories.User()
        context = {'user': user['name'], 'ignore_auth': False}
        with pytest.raises(tk.NotAuthorized):
            helpers.call_action(
                'hero_slider_update', context=context,
                image_url_1='https://example.com/one.jpg',
            )

    def test_list_is_public(self):
        context = {'user': '', 'ignore_auth': False}
        helpers.call_action('hero_slider_list', context=context)


@pytest.mark.ckan_config('ckan.plugins', 'heroslideradmin')
@pytest.mark.usefixtures('hero_table')
class TestAdminPage(object):

    def test_anonymous_is_refused(self, app):
        app.get(ADMIN_URL, status=403)

    def test_normal_user_is_refused(self, app):
        user = factories.User()
        app.get(ADMIN_URL, headers=_auth_headers(user), status=403)

    def test_sysadmin_can_view(self, app):
        sysadmin = factories.Sysadmin()
        resp = app.get(ADMIN_URL, headers=_auth_headers(sysadmin),
                       status=200)
        assert 'Manage Hero Slider' in resp.body

    def test_home_page_renders(self, app):
        app.get('/', status=200)


@pytest.mark.ckan_config('ckan.plugins', 'heroslideradmin')
@pytest.mark.usefixtures('hero_table', 'with_request_context')
class TestDefaultImages(object):

    def _images(self):
        from ckanext.heroslideradmin import helpers as hero_helpers
        return [value for item in hero_helpers.get_hero_images()
                for value in item.values() if value]

    def test_defaults_before_first_save(self):
        assert self._images() == [
            '/assets/background_BixbyCreekBridge.jpg',
            '/assets/background_SardineLake.jpg',
        ]

    def test_defaults_when_saved_without_images(self):
        helpers.call_action('hero_slider_update', hero_text_1='Text only')
        assert len(self._images()) == 2

    def test_configured_image_replaces_defaults(self):
        helpers.call_action('hero_slider_update',
                            image_url_1='https://example.com/one.jpg')
        assert self._images() == ['https://example.com/one.jpg']
