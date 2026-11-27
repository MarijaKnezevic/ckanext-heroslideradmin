# encoding: utf-8
"""Database model for the hero slider.

Works with SQLAlchemy 1.4 (CKAN 2.10) and SQLAlchemy 2.0 (CKAN 2.11, 2.12).
"""
import datetime
import logging
import uuid

import sqlalchemy as sa

import ckan.model as model

log = logging.getLogger(__name__)

hero_slider_table = None


def _make_uuid():
    return str(uuid.uuid4())


def _map_imperatively(cls, table):
    registry = getattr(model.meta, 'registry', None)
    if registry is not None:
        return registry.map_imperatively(cls, table)
    return model.meta.mapper(cls, table)


def _get_engine():
    engine = getattr(model.meta, 'engine', None)
    if engine is None:
        engine = model.Session.get_bind()
    return engine


class Hero_Slider(model.DomainObject):

    @classmethod
    def get_hero_images(cls):
        return model.Session.query(cls).autoflush(False).first()


def define_hero_slider_table():
    global hero_slider_table
    if hero_slider_table is not None:
        return

    hero_slider_table = sa.Table(
        'hero_slider', model.meta.metadata,
        sa.Column('id', sa.types.UnicodeText, primary_key=True, default=_make_uuid),
        sa.Column('image_url_1', sa.types.UnicodeText, default=u''),
        sa.Column('hero_text_1', sa.types.UnicodeText, default=u''),
        sa.Column('image_url_2', sa.types.UnicodeText, default=u''),
        sa.Column('hero_text_2', sa.types.UnicodeText, default=u''),
        sa.Column('image_url_3', sa.types.UnicodeText, default=u''),
        sa.Column('hero_text_3', sa.types.UnicodeText, default=u''),
        sa.Column('image_url_4', sa.types.UnicodeText, default=u''),
        sa.Column('hero_text_4', sa.types.UnicodeText, default=u''),
        sa.Column('image_url_5', sa.types.UnicodeText, default=u''),
        sa.Column('hero_text_5', sa.types.UnicodeText, default=u''),
        sa.Column('created', sa.types.DateTime, default=datetime.datetime.utcnow),
        sa.Column('modified', sa.types.DateTime, default=datetime.datetime.utcnow),
        extend_existing=True
    )

    _map_imperatively(Hero_Slider, hero_slider_table)


def create_table():
    """Create the hero_slider table if it does not exist yet."""
    define_hero_slider_table()
    hero_slider_table.create(bind=_get_engine(), checkfirst=True)


def init():
    """Map the model and create the table when the database is reachable.

    Called from IConfigurable.configure. If the database is not ready yet,
    the table can be created later with ``ckan heroslideradmin initdb``.
    """
    define_hero_slider_table()
    try:
        create_table()
    except Exception as e:  # noqa: BLE001 - never block CKAN start-up
        log.warning(
            'Could not create the hero_slider table (%s). '
            'Run "ckan heroslideradmin initdb".', e
        )


def table_dictize(obj, context, **kw):
    """Represent a Hero_Slider object as a dict."""
    result_dict = {}
    for column in sa.inspect(obj).mapper.local_table.c:
        value = getattr(obj, column.name)
        if isinstance(value, datetime.datetime):
            value = value.isoformat()
        elif value is not None and not isinstance(value, (int, dict, list)):
            value = str(value)
        result_dict[column.name] = value

    result_dict.update(kw)
    return result_dict
