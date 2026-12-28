from http import HTTPStatus
from typing import Any

from flask import Response, jsonify, make_response, url_for
from flask_openapi3 import APIBlueprint

from openatlas import app
from openatlas.api.api_v1.error_handlers import register_error_handlers
from openatlas.api.api_v1.models.root import (
    ApiIndexResponse, HealthErrorResponse, HealthOkResponse)
from openatlas.api.api_v1.openapi_tags import system_tag
from openatlas.api.api_v1.responses.root import (
    health_response, index_response)
from openatlas.database.connect import check_connection

api_v1_root = APIBlueprint(
    'api_v1_root',
    __name__,
    url_prefix='/api/1')
register_error_handlers(api_v1_root)


@api_v1_root.get(
    '/',
    summary="API Index",
    responses=index_response,  # type: ignore[arg-type]
    security=[{'bearerAuth': []}],
    tags=[system_tag],
    strict_slashes=False)
def api_v1_index() -> dict[str, Any]:
    """
    Returns the OpenAtlas API V1 root index pointing to documentation and
    schemas.
    """
    response = ApiIndexResponse(
        name="OpenAtlas API",
        version=app.config['API_VERSIONS'].get('1', '1'),
        openapi_schema=url_for('openapi.doc_url', _external=True),
        documentation=url_for(
            'api_reference',
            doc_type='swagger',
            _external=True),
        manual=url_for(
            'static',
            filename='manual/api/index.html',
            _external=True))
    return response.model_dump(by_alias=True)


@api_v1_root.get(
    '/health',
    summary="Health check",
    responses=health_response,  # type: ignore[arg-type]
    tags=[system_tag],
    strict_slashes=False)
def health_check() -> Response:
    """
    Lightweight readiness and health probe checking database connectivity
    without loading application settings or models.
    """
    healthy = check_connection(app.config)
    status = HTTPStatus.OK if healthy else HTTPStatus.SERVICE_UNAVAILABLE
    payload: HealthOkResponse | HealthErrorResponse = (
        HealthOkResponse(status='ok')
        if healthy else HealthErrorResponse(status='error'))
    response = make_response(jsonify(payload.model_dump()), status)
    response.headers['Cache-Control'] = 'no-store'
    return response
