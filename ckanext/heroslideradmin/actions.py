# encoding: utf-8
import datetime
import logging

import ckan.lib.helpers as h
import ckan.lib.navl.dictization_functions as dict_fns
import ckan.plugins.toolkit as toolkit

from ckanext.heroslideradmin import db

log = logging.getLogger(__name__)

NUM_SLIDES = 5


def hero_slider_schema():
    ignore_empty = toolkit.get_validator('ignore_empty')
    ignore_missing = toolkit.get_validator('ignore_missing')
    unicode_safe = toolkit.get_validator('unicode_safe')
    isodate = toolkit.get_validator('isodate')

    schema = {
        'id': [ignore_empty, unicode_safe],
        'created': [ignore_missing, isodate],
        'modified': [ignore_missing, isodate],
    }
    for i in range(1, NUM_SLIDES + 1):
        schema['image_url_{}'.format(i)] = [ignore_empty, unicode_safe]
        schema['hero_text_{}'.format(i)] = [ignore_empty, unicode_safe]
    return schema


def hero_slider_update(context, data_dict):
    toolkit.check_access('hero_slider_update', context, data_dict)

    data, errors = dict_fns.validate(
        data_dict, hero_slider_schema(), context
    )
    if errors:
        raise toolkit.ValidationError(errors)

    session = context['session']

    hero = db.Hero_Slider.get_hero_images()
    if not hero:
        hero = db.Hero_Slider()

    for i in range(1, NUM_SLIDES + 1):
        field_url = 'image_url_{}'.format(i)
        hero_text = 'hero_text_{}'.format(i)
        setattr(hero, field_url, data.get(field_url))
        setattr(hero, hero_text, data.get(hero_text))

    hero.modified = datetime.datetime.utcnow()

    session.add(hero)
    session.commit()

    return db.table_dictize(hero, context)


@toolkit.side_effect_free
def hero_slider_list(context, data_dict):
    toolkit.check_access('hero_slider_list', context, data_dict)

    hero = db.Hero_Slider.get_hero_images()
    if not hero:
        return None

    hero = db.table_dictize(hero, context)

    for i in range(1, NUM_SLIDES + 1):
        image_url = hero.get('image_url_{}'.format(i))
        if not image_url:
            continue

        image_display_url = 'image_display_url_{}'.format(i)
        if image_url.startswith('http'):
            hero[image_display_url] = image_url
        else:
            if not image_url.startswith('/uploads'):
                image_url = '/uploads/hero/{}'.format(image_url)
            hero[image_display_url] = h.url_for_static(
                image_url, qualified=True
            )

    return hero
