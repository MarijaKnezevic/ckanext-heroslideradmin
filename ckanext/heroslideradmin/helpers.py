# encoding: utf-8
import ckan.plugins.toolkit as toolkit

from ckanext.heroslideradmin.actions import NUM_SLIDES


def dataset_count():
    """Return a count of all datasets"""
    result = toolkit.get_action('package_search')({}, {'rows': 0})
    return result.get('count') or 0


def get_hero_images():
    image_list = []
    result = toolkit.get_action('hero_slider_list')({}, {})
    if result:
        for i in range(1, NUM_SLIDES + 1):
            image_list.append({
                'image_{}'.format(i):
                    result.get('image_display_url_{}'.format(i))
            })

    if not image_list:
        image_list = [
            {'image_1': '/assets/background_BixbyCreekBridge.jpg'},
            {'image_2': '/assets/background_SardineLake.jpg'},
        ]

    return image_list


def get_hero_text(field_name):
    hero_dict = {}
    result = toolkit.get_action('hero_slider_list')({}, {})
    if result:
        for i in range(1, NUM_SLIDES + 1):
            field_url = 'image_url_{}'.format(i)
            hero_text = 'hero_text_{}'.format(i)
            if field_name in (field_url, hero_text):
                hero_dict['hero_text'] = result.get(hero_text)
    return hero_dict


def csrf_input():
    """CSRF form field on CKAN 2.10+; nothing on CKAN 2.9 (no CSRF there)."""
    import ckan.lib.helpers as h
    ckan_csrf_input = getattr(h, 'csrf_input', None)
    return ckan_csrf_input() if ckan_csrf_input else ''


def get_max_image_size():
    return int(toolkit.config.get('ckan.max_image_size', 2))
