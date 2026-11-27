=============
ckanext-heroslideradmin
=============

Adds a hero slider to the homepage which can be managed from the sysadmin panel.


------------------------
Development Installation
------------------------

To install ckanext-heroslideradmin for development, activate your CKAN virtualenv and
do::

    git clone https://github.com/OpenGov-OpenData/ckanext-heroslideradmin.git
    cd ckanext-heroslideradmin
    pip install -e .
    pip install -r dev-requirements.txt

Add heroslideradmin to the ckan.plugins setting in your CKAN config file (by default the config file is located at /etc/ckan/default/production.ini)::

    ckan.plugins = heroslideradmin



---------------
Config Settings
---------------

Run the following command to create the necessary tables in the database (ensuring the pyenv is activated)

On CKAN 2.9, 2.10, 2.11 and 2.12::

    (pyenv) $ ckan --config=/etc/ckan/default/ckan.ini heroslideradmin initdb

Finally, restart CKAN to have the changes take affect::

    sudo service apache2 restart



-------------------
Hero Slider Snippet
-------------------

To add the hero slider to the homepage, add the following block to the appropriate homepage template (eg: layout3.html)::

    {% snippet 'home/snippets/hero_slider.html', search_facets=search_facets %}
