# encoding: utf-8
import logging

import ckan.lib.helpers as h
import ckan.plugins.toolkit as tk
import ckan.lib.uploader as uploader
import ckan.lib.navl.dictization_functions as dict_fns
import ckan.logic as logic
import ckan.model as model

from ckanext.heroslideradmin.actions import NUM_SLIDES

_ = tk._

log = logging.getLogger(__name__)

ADMIN_ROUTE = 'heroslideradmin_blueprint.hero_slider_admin'


def _get_flat_dict(data):
    return logic.clean_dict(
        dict_fns.unflatten(
            logic.tuplize_dict(
                logic.parse_params(data)
            )
        )
    )


def _current_user_name():
    current_user = getattr(tk, 'current_user', None)  # CKAN 2.10+
    if current_user is not None:
        return getattr(current_user, 'name', None) or ''
    return getattr(tk.g, 'user', None) or ''  # CKAN 2.9


def _get_hero_uploader(old_filename):
    """Uploader for hero images, on CKAN 2.9 to 2.12.

    CKAN 2.12 looks up ``ckan.files.default_storages.hero``, which is not
    declared for custom upload types, and raises KeyError instead of falling
    back. In that case use the local-disk uploader that CKAN 2.9-2.11 use,
    which stores files in <ckan.storage_path>/storage/uploads/hero/ and is
    served at /uploads/hero/<file>.
    """
    try:
        return uploader.get_uploader('hero', old_filename)
    except KeyError:
        return uploader.Upload('hero', old_filename)


def hero_slider_admin():
    context = {
        'model': model,
        'session': model.Session,
        'user': _current_user_name(),
    }

    try:
        tk.check_access('sysadmin', context, {})
    except tk.NotAuthorized:
        return tk.abort(403, _('User not authorized to view page'))

    if tk.request.method == 'POST':
        form_data = _get_flat_dict(tk.request.form)
        form_data.update(_get_flat_dict(tk.request.files))

        # Upload images to filestore
        try:
            for i in range(1, NUM_SLIDES + 1):
                field_url = 'image_url_{}'.format(i)
                image_upload = 'image_upload_{}'.format(i)
                clear_upload = 'clear_upload_{}'.format(i)

                upload = _get_hero_uploader(form_data.get(field_url))
                upload.update_data_dict(
                    form_data, field_url, image_upload, clear_upload
                )
                upload.upload(uploader.get_max_image_size())
        except tk.ValidationError as e:
            # e.g. unsupported file type or file too large
            h.flash_error(e.error_summary)
            return tk.redirect_to(ADMIN_ROUTE)

        # Save metadata to DB
        try:
            tk.get_action('hero_slider_update')(context, form_data)
        except tk.NotAuthorized:
            return tk.abort(403, _('Unauthorized to perform that action'))
        except tk.ValidationError as e:
            h.flash_error(e.error_summary)
        else:
            h.flash_success(_('The hero slider has been updated.'))
        return tk.redirect_to(ADMIN_ROUTE)

    extra_vars = {
        'data': tk.get_action('hero_slider_list')(context, {}) or {},
        'errors': {},
        'error_summary': {},
        'form_action': h.url_for(ADMIN_ROUTE),
    }
    return tk.render('admin/manage_hero_slider_admin.html', extra_vars=extra_vars)
