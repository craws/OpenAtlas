from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional

from flask import g, json, render_template, url_for
from flask_babel import LazyString, format_number, gettext as _
from flask_login import current_user

from openatlas import app
from openatlas.display.image_processing import (
    check_iiif_file_exist, check_processed_image)
from openatlas.display.util import (
    edit_link, get_user_setting, link, remove_link)
from openatlas.display.util2 import (
    display_bool, get_file_path, is_authorized, sanitize, uc_first)
from openatlas.models.dates import format_date
from openatlas.models.entity import Entity, Link
from openatlas.models.openatlas_class import Relation
from openatlas.models.overlay import Overlay
from openatlas.models.rights_holder import RightsHolder

# For table translations
_('previous')
_('next')
_('show')
_('entries')
_('showing %(first)s to %(last)s of %(all)s entries', first=1, last=25, all=38)
_('value')  # For table column label


@dataclass
class Table:
    columns: list[str | LazyString] = field(default_factory=list)
    rows: list[Any] = field(default_factory=list)
    order: list[Any] = field(default_factory=list)
    paging: bool = True

    def display(self, name: str = 'default') -> str:
        if not self.rows:
            return f'<p>{uc_first(_('no entries'))}</p>'
        no_title = ['checkbox', 'remove', 'set logo', 'update']
        data = {
            'data': self.rows,
            'stateSave': 'true',
            'columns': [{
                'title':
                    uc_first(
                        _(name.replace('type_link', 'type').replace('_', ' ')))
                    if name and name not in no_title else ''}
                    for name in self.columns] + [
                        {'title': '', 'className': ''} for _item in
                        range(len(self.rows[0]) - len(self.columns))],
            'paging': self.paging,
            'columnDefs': self.table_defs(),
            'order': self.order or [],
            'pageLength': current_user.settings['table_rows'],
            'autoWidth': 'false'}
        return render_template(
            'util/table.html',
            table=self,
            name=name,
            data=json.dumps(data))

    def table_defs(self) -> list[dict[str, Any]]:
        defs = []
        for i, column in enumerate(self.columns):
            match column:
                case 'checkbox':
                    defs += [{"orderDataType": "dom-checkbox", "targets": i}]
                case 'code' | 'CIDOC class' | 'domain code' | 'range code':
                    defs += [
                        {'orderDataType': 'cidoc-model', 'targets': i},
                        {'sType': 'numeric', 'targets': i}]
                case 'count' | 'entities' | 'size' | 'value':
                    defs += [{'className': 'dt-body-right', 'targets': i}]
        return defs


def entity_table(
        items: list[Entity] | list[Link],
        origin: Optional[Entity] = None,
        columns: Optional[list[str]] = None,
        additional_columns: Optional[list[str]] = None,
        relation: Optional[Relation] = None,
        table_id: Optional[str] = None,
        forms: Optional[dict[str, Any]] = None) -> Table:
    if not items:
        return Table()
    inverse = relation and relation.inverse
    item = items[0]
    if isinstance(item, Link):
        if inverse:
            default_columns = item.domain.class_.group['table_columns']
        else:
            default_columns = item.range.class_.group['table_columns']
    elif isinstance(item, RightsHolder):
        default_columns = ['name', 'class', 'description']
    else:
        default_columns = item.class_.group['table_columns']
    forms = forms or {}
    columns = (columns or default_columns) + (additional_columns or [])

    order = [[0, "asc"]]
    if forms.get('checkbox'):
        columns.insert(0, 'checkbox')
        order = [[0, 'desc'], [1, 'asc']]
    elif columns[0] == 'created':
        order = [[0, "desc"]]

    if origin and relation and relation.mode.startswith('tab'):
        if relation.additional_fields:
            columns.append('update')
        if not relation.reverse_relation \
                or not relation.reverse_relation.required:
            columns.append('remove')

    overlays = origin.get_overlays() \
        if origin and 'overlay' in columns else {}
    table = Table(columns, order=order)
    for item in items:
        range_ = None
        if isinstance(item, Link):
            e = item.domain if inverse else item.range
            range_ = item.range if inverse else item.domain
        else:
            e = item
        data = []
        for name in columns:
            data.append(
                get_table_cell_content(
                    name, e, range_, item, forms, relation, origin, table_id,
                    overlays))
        table.rows.append(data)
    return table


def get_table_cell_content(
        name: str,
        e: Entity,
        range_: Entity | None,
        item: Entity | Link,
        forms: dict[str, Any],
        relation: Relation | None,
        origin: Entity | None,
        table_id: str | None,
        overlays: dict[int, Overlay]) -> str:
    html: str | None = 'no table function'
    match name:
        case 'api':
            html = e.api
        case 'begin':
            html = table_date('first', e, range_, item, relation)
        case 'checkbox':
            html = f"""
                <input
                    id="{e.id}"
                    name="values"
                    type="checkbox"
                    data-entity-name="{sanitize(e.name)}"
                    value="{e.id}"
                    {"checked" if e.id in forms.get('selection_ids', [])
                     else ""}>"""
        case 'class':
            if isinstance(e, RightsHolder):
                html = uc_first(_(e.class_))
            else:
                html = e.class_.label
        case 'created':
            html = format_date(e.created)
        case 'creator':
            creators = g.file_info.get(e.id, {}).get('creator', [])
            html = '<br>'.join([
                link(rh, url_for('rights_holder_view', id_=rh.id))
                for rh in creators])
        case 'content' | 'description':
            html = e.description
            if relation and name in relation.additional_fields:
                html = item.description
        case 'count':
            html = format_number(e.count)
        case 'default_precision':
            html = link(next(iter(e.types), None))
        case 'domain' | 'name' | 'preceding' | 'super':
            html = format_name_and_aliases(e, str(table_id), forms)
        case 'end':
            html = table_date('last', e, range_, item, relation)
        case 'example_id':
            html = e.example_id
        case 'extension':
            html = e.get_file_ext()
        case 'external_reference_match' if origin:
            html = item.description
            if url := origin.resolver_url:
                html = link(
                    item.description,
                    url + item.description,
                    external=True)
        case 'icon':
            html = \
                f'<a href="{url_for("view", id_=e.id)}">' \
                f'{file_preview(e.id)}</a>'
        case 'license_holder':
            lh = g.file_info.get(e.id, {}).get('license_holder', [])
            html = '<br>'.join([
                link(rh, url_for('rights_holder_view', id_=rh.id))
                for rh in lh])
        case 'main_image' if origin:
            html = profile_image_table_link(origin, e)
        case 'page':
            html = item.description or ''
        case 'overlay' if origin:
            html = ''
            if is_authorized('editor') and \
                    e.get_file_ext().lower() in app.config['DISPLAY_FILE_EXT']:
                if e.id in overlays:
                    html = edit_link(
                        url_for(
                            'overlay_update',
                            place_id=origin.id,
                            overlay_id=overlays[e.id].id))
                else:
                    html = link(
                        _('link'),
                        url_for(
                            'overlay_insert',
                            image_id=e.id,
                            place_id=origin.id))
        case 'property' if isinstance(item, Link):
            html = item.property.code
        case 'public':
            html = display_bool(False)
            if hasattr(e, 'public'):
                html = display_bool(e.public, False)
        case 'range' | 'sub' | 'succeeding':
            html = link(range_)
        case 'remove' if origin and isinstance(item, Link):
            html = ''
            if not origin.root or not g.types[origin.root[0]].required:
                tab_id = e.class_.group['name']
                if relation and relation.mode == 'tab':
                    tab_id = relation.name
                html = remove_link(e.name, item, origin, tab_id)
        case 'set_logo':
            html = link(_('set'), url_for('logo_set', id_=e.id), post=True)
        case 'size':
            html = e.get_file_size()
        case 'system_classes':
            html = ', '.join(g.classes[class_].label for class_ in e.classes)
        case 'type' | 'license':
            html = link(e.standard_type)
            if forms:
                html = e.standard_type.name if e.standard_type else ''
        case 'precision' | 'type_link' if isinstance(item, Link):
            html = ''
            if item.type:
                html = link(
                    item.type.get_name_directed(
                        item.domain.id == item.range.id),
                    url_for('view', id_=item.type.id))
        case 'update':
            html = ''
            if relation and isinstance(item, Link):
                range_ = origin or item.range
                html = edit_link(
                    url_for(
                        'link_update',
                        id_=item.id,
                        origin_id=range_.id,
                        name=relation.name))
        case 'resolver_url' | 'website_url':
            url = getattr(e, name)
            html = link(url, url, external=True) if url else ''
        case 'value':
            html = format_number(item.description)
    return html or ''


def format_name_and_aliases(
        entity: Entity,
        table_id: str,
        forms: dict[str, Any]) -> str:
    if forms.get('mode') == 'single':
        link_ = f"""
          <a value="{entity.name}"
            onclick="selectFromTable(this,'{table_id}', {entity.id})"
          >{entity.name}</a>"""
        if not entity.aliases:
            return link_
        html = f'<p>{link_}</p>'
        for i, alias in enumerate(entity.aliases.values()):
            html += alias if i else f'<p>{alias}</p>'
        return html
    name = entity.name if forms else link(entity)
    if not entity.aliases or not get_user_setting('table_show_aliases', False):
        return name
    return f'{name}{''.join(f'<p>{i}</p>' for i in entity.aliases.values())}'


def file_preview(entity_id: int) -> str:
    size = app.config['IMAGE_SIZE']['table']
    param = (
        "loading='lazy' alt='image' "
        "style='max-width:100px; max-height:100px;'")
    if g.settings['iiif'] and check_iiif_file_exist(entity_id):
        ext = '.tiff' if g.settings['iiif_conversion'] \
            else g.files[entity_id].suffix
        url = \
            f'{g.settings['iiif_url']}{entity_id}{ext}' \
            f'/full/!100,100/0/default.jpg'
        return f'<img src="{url}" {param}>'
    if icon := get_file_path(entity_id, app.config['IMAGE_SIZE']['table']):
        url = url_for('display_file', name=icon.name, size=size)
        return f'<img src="{url}" {param}>'
    path = get_file_path(entity_id)
    if path and path.suffix.lower() == '.svg':
        url = url_for('display_file', name=path.name)
        return f'<img src="{url}" {param}>'
    if g.settings['image_processing']:
        if path and check_processed_image(path.name):
            if icon := get_file_path(
                    entity_id,
                    app.config['IMAGE_SIZE']['table']):
                url = url_for('display_file', name=icon.name, size=size)
                return f'<img src="{url}" {param}>'
    return ''


def table_date(
        mode: str,
        e: Entity,
        range_: Entity | None,
        item: Link | Entity | None,
        relation: Relation | None = None) -> str:
    html = getattr(e.dates, mode)
    if relation and 'dates' in relation.additional_fields and item:
        if not (html := getattr(item.dates, mode)) and range_:
            if e.class_.group['name'] == 'actor' \
                    and range_.class_.group['name'] == 'event' \
                    and getattr(range_.dates, mode):
                html = getattr(range_.dates, mode)
            elif e.class_.group['name'] == 'event' \
                    and range_.class_.group['name'] == 'actor' \
                    and getattr(e.dates, mode):
                html = getattr(e.dates, mode)
            html = f'<span class="text-muted">{html}</span>' if html else ''
    return html


def profile_image_table_link(entity: Entity, file: Entity) -> str:
    if file.id == entity.image_id:
        return uc_first(_('main image'))
    if is_authorized('contributor') \
            and file.get_file_ext().lower() in g.display_file_ext:
        return link(
            _('set'),
            url_for('set_profile_image', id_=file.id, origin_id=entity.id),
            post=True)
    return ''
