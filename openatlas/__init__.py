import datetime
import json
import locale
import os
import shutil
from typing import Optional

from flask import g, redirect, request, session, url_for
from flask_babel import Babel
from flask_jwt_extended import JWTManager, verify_jwt_in_request
from flask_login import current_user
from flask_openapi3.models.info import Info
from flask_openapi3.openapi import OpenAPI
from flask_wtf.csrf import CSRFProtect
from psycopg2 import extras
from werkzeug.wrappers import Response

from openatlas.api.api_v04.resources.error import AccessDeniedError
from openatlas.database.checks import check_type_count_needed
from openatlas.database.connect import close_connection, open_connection
from openatlas.database.token import check_token_revoked
from openatlas.database.user import admins_available
from openatlas.models.openatlas_class import get_classes

app: OpenAPI = OpenAPI(
    __name__,
    instance_relative_config=True,
    doc_prefix="/api/1/docs",
    security_schemes={
        "bearerAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT"}})

csrf = CSRFProtect(app)  # Make sure all forms are CSRF protected
app.config.from_object('config.default')
app.config.from_object('config.api')

app.info = Info(
    title="OpenAtlas API",
    version=app.config['API_VERSIONS'].get('1', '1'),
    description=(
        "OpenAtlas REST and Linked Open Data (LOD) API v1. Provides "
        "endpoints for entities, CIDOC CRM mapping, Linked Art profiles, "
        "controlled vocabularies (SKOS), digital assets (IIIF), and "
        "system metadata."))

CONFIG_PATH = ''
if 'INSTANCE_PATH' in os.environ:  # Used for multi instance
    CONFIG_PATH = os.environ['INSTANCE_PATH'] + 'instance/'  # pragma: no cover
app.config.from_pyfile(f'{CONFIG_PATH}production.py')

app.config['WTF_CSRF_TIME_LIMIT'] = None  # Set CSRF token valid for session
locale.setlocale(locale.LC_ALL, 'en_US.utf-8')
jwt = JWTManager(app)

# pylint: disable=cyclic-import, import-outside-toplevel, wrong-import-position
from openatlas.models.logger import Logger
from openatlas.api import api
from openatlas.views import (
    admin, ajax, annotation, changelog, checks, entity, error, export, file,
    hierarchy, index, imports, link, login, model, note, overlay, profile,
    rights_holder, search, token, tools, type as type_, user, vocabs)


def get_locale() -> str:
    if request.path.startswith('/api/') \
            and request.args.get('locale') in app.config['LANGUAGES']:
        return str(request.args.get('locale'))
    if 'language' in session:
        return str(session['language'])
    best_match = request.accept_languages.best_match(app.config['LANGUAGES'])
    return best_match or g.settings['default_language']


babel = Babel(app, locale_selector=get_locale)


@app.before_request
def before_request() -> Response | None:
    from openatlas.models.cidoc import cidoc_classes, cidoc_properties
    from openatlas.models.entity import Entity
    from openatlas.models.settings import get_settings

    if (request.path.startswith('/static')
            or request.endpoint == 'api_v1_root.health_check'
            or (request.method == 'OPTIONS'
                and request.path.startswith('/api/'))):
        return None  # Avoid overheads for static files, health and preflight

    g.logger = Logger()
    g.db = open_connection(app.config)
    g.db.autocommit = True
    g.cursor = g.db.cursor(cursor_factory=extras.DictCursor)
    g.settings = get_settings()
    if request.path.startswith('/display'):
        return None  # Avoid overheads for file display

    if request.path.startswith((
            '/swagger',
            '/openapi.json',
            '/api/0.4/openapi_schema/')):
        write_openapi_instance()
        return None  # Avoid overheads for swagger and docs

    session['language'] = get_locale()
    setup_api()
    if request.path.startswith('/api/1'):
        setup_files()
        setup_api_v1()
        return None

    g.admins_available = admins_available()
    if not g.admins_available \
            and request.endpoint not in ['first_admin', 'set_locale']:
        return redirect(url_for('first_admin'))
    g.cidoc_classes = cidoc_classes(
        session['language'],
        (request.path.startswith('/overview/model/cidoc_class_index')))
    g.properties = cidoc_properties(
        session['language'],
        (request.path.startswith('/overview/model/property')))
    get_classes()  # Sets g.classes
    g.types = Entity.get_all_types(count_type())
    g.case_study_type = Entity.get_hierarchy('Case study')
    g.radiocarbon_type = Entity.get_hierarchy('Radiocarbon')
    g.sex_type = Entity.get_hierarchy('Features for sexing')
    g.reference_match_type = Entity.get_hierarchy('External reference match')
    g.reference_systems = Entity.get_reference_systems()
    g.writable_paths = [
        app.config['EXPORT_PATH'],
        app.config['RESIZED_IMAGES'],
        app.config['ARCHE_PATH'],
        app.config['RDF_PATH'],
        app.config['SQL_PATH'],
        app.config['UPLOAD_PATH'],
        app.config['TMP_PATH']]
    g.arche_uri_rules = None
    setup_files()
    return None


def setup_files() -> None:
    if request.path.startswith('/api/1'):
        g.file_info = {}
        g.api_file_paths = {}
        g.api_rights_holders = {}
        g.api_overlay_bounds = {}
        return
    from openatlas.models.rights_holder import RightsHolder
    g.files = {}
    for file_ in app.config['UPLOAD_PATH'].iterdir():
        if file_.stem.isdigit():
            g.files[int(file_.stem)] = file_
    app.config['MAX_CONTENT_LENGTH'] = \
        g.settings['file_upload_max_size'] * 1024 * 1024  # Max upload in MB
    g.display_file_ext = app.config['DISPLAY_FILE_EXT']
    if g.settings['image_processing']:
        g.display_file_ext = \
            app.config['DISPLAY_FILE_EXT'] + app.config['PROCESSABLE_EXT']
    if g.settings['iiif'] and g.settings['iiif_path']:
        g.writable_paths.append(g.settings['iiif_path'])
    g.rights_holder = RightsHolder.get_rights_holders()
    rights_holder_info = RightsHolder.get_rights_holder_information()
    file_info = {}
    for file_id in g.files:
        rights = rights_holder_info.get(file_id, {})
        file_info[file_id] = {
            'creator': rights.get('creator', []),
            'license_holder': rights.get('license_holder', [])}
    g.file_info = file_info


def setup_api() -> None:
    if (request.path.startswith('/api/')
            and not request.path.startswith('/api/1/docs')):
        ip = request.environ.get('HTTP_X_REAL_IP', request.remote_addr)
        if not current_user.is_authenticated \
                and not g.settings['api_public'] \
                and ip not in app.config['ALLOWED_IPS'] \
                and not verify_jwt_in_request(
                    optional=True,
                    locations='headers'):
            raise AccessDeniedError


def count_type() -> bool:
    prefixes = [
        '/index/type',
        '/orphans',
        '/api/1/vocabulary',
        '/api/type_tree',
        '/api/0.4/type_tree']
    if request.path.startswith(tuple(prefixes)):
        return True
    if request.path.startswith('/entity/') and \
            request.path.split('/entity/')[1].isdigit():
        return check_type_count_needed(int(request.path.split('/entity/')[1]))
    return False


def setup_api_v1() -> None:
    from openatlas.models.cidoc import cidoc_classes, cidoc_properties
    from openatlas.models.entity import Entity

    path = request.path
    if path.startswith((
            '/api/1/system/classes',
            '/api/1/system/crm-properties')):
        g.cidoc_classes = cidoc_classes(session['language'], False)
        get_classes()
        if path.startswith('/api/1/system/crm-properties'):
            g.properties = cidoc_properties(session['language'], False)
        return

    if path.startswith((
            '/api/1/vocabulary',
            '/api/1/case-studies',
            '/api/1/entity',
            '/api/1/entities',
            '/api/1/linked-art',
            '/api/1/files',
            '/api/1/iiif')):
        g.cidoc_classes = cidoc_classes(session['language'], False)
        get_classes()
        g.types = Entity.get_all_types(count_type())
        if path.startswith('/api/1/case-studies'):
            g.case_study_type = Entity.get_hierarchy('Case study')
        else:
            g.properties = cidoc_properties(session['language'], False)
            g.reference_systems = Entity.get_reference_systems()


@app.after_request
def apply_caching(response: Response) -> Response:
    response.headers['Strict-Transport-Security'] = \
        'max-age=31536000; includeSubDomains'
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'SAMEORIGIN'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    response.headers['Content-Security-Policy'] = app.config['CSP_HEADER']
    return response


@app.teardown_request
def teardown_request(_exception: Optional[object]) -> None:
    close_connection()


@jwt.token_in_blocklist_loader
def check_incoming_tokens(
        jwt_header: dict[str, str],
        jwt_payload: dict[str, str]) -> bool:
    if jwt_header['typ'] != 'JWT':
        return True
    token_ = check_token_revoked(jwt_payload["jti"])
    if token_['revoked'] \
            or not token_['active'] \
            or token_['valid_until'] < datetime.datetime.now():
        return True
    return False


def write_openapi_instance() -> None:
    openapi = app.config['OPENAPI_FILE']
    openapi_instance = app.config['OPENAPI_INSTANCE_FILE']
    if not openapi_instance.exists():
        shutil.copy(openapi, openapi_instance)
    with openapi_instance.open(mode='r+') as i, openapi.open(mode='r') as f:
        original = json.load(f)
        instance = json.load(i)
        if original['info']['version'] != instance['info']['version']:
            shutil.copy(openapi, openapi_instance)
        server = {
            'url': request.host_url + 'api/{basePath}',
            'description': f'{g.settings['site_name']} Server',
            'variables': {'basePath': {'default': '0.4', 'enum': ['0.4']}}}
        modified = False
        if len(instance['servers']) == 2:
            instance['servers'].insert(0, server)
            modified = True
        elif instance['servers'][0]['description'] != server['description']:
            instance['servers'][0] = server
            modified = True
        if modified:
            i.seek(0)
            json.dump(instance, i, indent=4)
            i.truncate()
