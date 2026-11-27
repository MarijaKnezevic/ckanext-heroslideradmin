# encoding: utf-8
import logging

import ckan.plugins as plugins
import ckan.plugins.toolkit as toolkit

import ckanext.heroslideradmin.actions as actions
import ckanext.heroslideradmin.auth as auth
import ckanext.heroslideradmin.commands.cli as cli
import ckanext.heroslideradmin.db as db
import ckanext.heroslideradmin.helpers as helpers
import ckanext.heroslideradmin.views as views


log = logging.getLogger(__name__)

# Allowed hero image uploads. CKAN 2.12 rejects every upload for an object
# type without these options; the values match CKAN's defaults for user and
# group images. They can be overridden in ckan.ini.
UPLOAD_DEFAULTS = {
    'ckan.upload.hero.types': ['image'],
    'ckan.upload.hero.mimetypes': ['image/png', 'image/gif', 'image/jpeg'],
}


def _set_upload_defaults(config):
    for key, default in UPLOAD_DEFAULTS.items():
        value = config.get(key)
        # Undeclared options arrive as strings; CKAN's type check expects lists
        config[key] = toolkit.aslist(value) if value else list(default)


class HeroSliderAdminPlugin(plugins.SingletonPlugin):
    plugins.implements(plugins.IConfigurer)
    plugins.implements(plugins.IConfigurable)
    plugins.implements(plugins.ITemplateHelpers)
    plugins.implements(plugins.IAuthFunctions)
    plugins.implements(plugins.IActions)
    plugins.implements(plugins.IBlueprint)
    plugins.implements(plugins.IClick)

    # IConfigurer
    def update_config(self, config):
        toolkit.add_template_directory(config, '../templates')
        toolkit.add_public_directory(config, '../public')
        toolkit.add_resource('../assets', 'heroslideradmin')
        _set_upload_defaults(config)
        # add_ckan_admin_tab was removed in CKAN 2.11; there the tab is added
        # in templates/admin/base.html instead.
        if hasattr(toolkit, 'add_ckan_admin_tab'):
            toolkit.add_ckan_admin_tab(
                config,
                'heroslideradmin_blueprint.hero_slider_admin',
                'Hero Slider Config',
            )

    # IConfigurable
    def configure(self, config):
        db.init()

    # ITemplateHelpers
    def get_helpers(self):
        return {
            'hero_dataset_count': helpers.dataset_count,
            'hero_get_hero_images': helpers.get_hero_images,
            'hero_get_hero_text': helpers.get_hero_text,
            'hero_get_max_image_size': helpers.get_max_image_size,
            'hero_csrf_input': helpers.csrf_input,
            'hero_uploads_enabled': helpers.uploads_enabled,
        }

    # IAuthFunctions
    def get_auth_functions(self):
        return {
            'hero_slider_update': auth.hero_slider_update,
            'hero_slider_list': auth.hero_slider_list,
        }

    # IActions
    def get_actions(self):
        return {
            'hero_slider_update': actions.hero_slider_update,
            'hero_slider_list': actions.hero_slider_list,
        }

    # IBlueprint
    def get_blueprint(self):
        return views.get_blueprints()

    # IClick
    def get_commands(self):
        return cli.get_commands()
