from typing import Optional

from flask import flash, render_template, url_for
from flask_babel import gettext as _
from werkzeug.exceptions import abort
from werkzeug.utils import redirect
from werkzeug.wrappers import Response

from openatlas import app
from openatlas.display.tab import Tab
from openatlas.display.table import Table
from openatlas.display.util import link, required_group
from openatlas.display.util2 import get_file_path, is_authorized, manual
from openatlas.forms.form import annotate_image_form
from openatlas.models.annotation import AnnotationImage, AnnotationText
from openatlas.models.dates import format_date
from openatlas.models.entity import Entity


@app.route('/annotation_text/index')
@required_group('readonly')
def annotation_text_index() -> str:
    table = Table(['source', 'text',  _('entity'), 'annotation'])
    sources = {}
    entities = {}
    for item in AnnotationText.get_all():
        if item.source_id not in sources:
            sources[item.source_id] = Entity.get_by_id(item.source_id)
        source = sources[item.source_id]
        entity = None
        if item.entity_id:
            if item.entity_id not in entities:
                entities[item.entity_id] = Entity.get_by_id(item.entity_id)
            entity = entities[item.entity_id]
        text = source.description[item.link_start:item.link_end] \
            if source.description else ''
        table.rows.append([
            link(source),
            text,
            link(entity),
            item.text])
    return render_template(
        'content.html',
        content=table.display(),
        class_='source',
        crumbs=[
            link(_('source'), url_for('index', group='source')),
            _('annotations')])


@app.route('/annotation_image_insert/<int:id_>', methods=['GET', 'POST'])
@required_group('contributor')
def annotation_image_insert(id_: int) -> str | Response:
    image = Entity.get_by_id(id_, types=True, aliases=True)
    if not get_file_path(image.id):
        return abort(404)  # pragma: no cover
    form = annotate_image_form(image.id)
    if form.validate_on_submit():
        AnnotationImage.insert(
            image_id=id_,
            coordinates=form.coordinate.data,
            entity_id=form.entity.data,
            text=form.text.data)
        return redirect(url_for('annotation_image_insert', id_=image.id))
    table = Table()
    if annotations := AnnotationImage.get_by_file_id(image.id):
        rows = []
        for annotation in annotations:
            delete = ''
            if is_authorized('contributor'):
                delete = link(
                    _('delete'),
                    url_for('annotation_image_delete', id_=annotation.id),
                    js=f"return confirm('{_('delete annotation')}?')",
                    post=True)
            rows.append([
                format_date(annotation.created),
                annotation.text,
                link(Entity.get_by_id(annotation.entity_id))
                if annotation.entity_id else '',
                link(
                    _('edit'),
                    url_for('annotation_image_update', id_=annotation.id)),
                delete])
        table = Table(['date', 'text', 'entity'], rows, [[0, 'desc']])
    return render_template(
        'tabs.html',
        tabs={
            'annotation': Tab(
                'annotation',
                content=render_template(
                    'util/annotate_image.html',
                    entity=image),
                table=table,
                buttons=[manual('tools/image_annotation')],
                form=form)},
        entity=image,
        crumbs=[link(image, index=True), image, _('annotate')])


@app.route('/annotation_image_update/<int:id_>', methods=['GET', 'POST'])
@required_group('contributor')
def annotation_image_update(id_: int) -> str | Response:
    annotation = AnnotationImage.get_by_id(id_)
    form = annotate_image_form(
        annotation.image_id,
        Entity.get_by_id(annotation.entity_id)
        if annotation.entity_id else None,
        insert=False)
    if form.validate_on_submit():
        annotation.update(form.entity.data or None, form.text.data)
        return redirect(
            url_for('annotation_image_insert', id_=annotation.image_id))
    form.text.data = annotation.text
    form.entity.data = annotation.entity_id
    return render_template(
        'tabs.html',
        tabs={'annotation': Tab('annotation', form=form)},
        crumbs=[
            [_('file'), url_for('index', group='file')],
            Entity.get_by_id(annotation.image_id),
            _('annotate')])


@app.route('/annotation/image/delete/<int:id_>', methods=['POST'])
@app.route('/annotation/image/delete/<int:id_>/<origin>', methods=['POST'])
@required_group('contributor')
def annotation_image_delete(
        id_: int,
        origin: Optional[str] = None) -> Response:
    annotation = AnnotationImage.get_by_id(id_)
    annotation.delete()
    flash(_('annotation deleted'))
    if origin == 'orphan':
        return redirect(f'{url_for('orphans')}#tab-orphaned-annotations')
    return redirect(
        url_for('annotation_image_insert', id_=annotation.image_id))


@app.route('/annotation/text/delete/<int:id_>', methods=['POST'])
@required_group('editor')
def annotation_text_delete(id_: int) -> Response:
    AnnotationText.delete_annotations_text(id_)
    flash(_('annotation deleted'), 'info')
    return redirect(f"{url_for('orphans')}#tab-orphaned-annotations")


@app.route(
    '/annotation/image/relink/<int:origin_id>/<int:entity_id>',
    methods=['POST'])
@required_group('editor')
def annotation_image_relink(origin_id: int, entity_id: int) -> Response:
    image = Entity.get_by_id(origin_id)
    image.link('P67', Entity.get_by_id(entity_id))
    flash(_('entities relinked'), 'info')
    return redirect(f'{url_for('orphans')}#tab-orphaned-annotations')


@app.route(
    '/annotation/text/relink/<int:origin_id>/<int:entity_id>',
    methods=['POST'])
@required_group('editor')
def annotation_text_relink(origin_id: int, entity_id: int) -> Response:
    source = Entity.get_by_id(origin_id)
    source.link('P67', Entity.get_by_id(entity_id))
    flash(_('entities relinked'))
    return redirect(f'{url_for('orphans')}#tab-orphaned-annotations')


@app.route(
    '/annotation/image/remove/<int:annotation_id>/<int:entity_id>',
    methods=['POST'])
@required_group('editor')
def annotation_image_remove_entity(
        annotation_id: int,
        entity_id: int) -> Response:
    AnnotationImage.remove_entity_from_annotation(annotation_id, entity_id)
    flash(_('entity removed from annotation'))
    return redirect(f"{url_for('orphans')}#tab-orphaned-annotations")


@app.route(
    '/annotation/text/remove/<int:annotation_id>/<int:entity_id>',
    methods=['POST'])
@required_group('editor')
def annotation_text_remove_entity(
        annotation_id: int,
        entity_id: int) -> Response:
    AnnotationText.remove_entity_from_annotation(annotation_id, entity_id)
    flash(_('entity removed from annotation'), 'info')
    return redirect(f"{url_for('orphans')}#tab-orphaned-annotations")
