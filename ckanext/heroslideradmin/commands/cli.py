# encoding: utf-8
import click

from ckanext.heroslideradmin.db import create_table


@click.group()
def heroslideradmin():
    """heroslideradmin commands"""


@heroslideradmin.command()
def initdb():
    """Create the hero_slider database table."""
    create_table()
    click.secho('DB tables created', fg='green')


def get_commands():
    return [heroslideradmin]
