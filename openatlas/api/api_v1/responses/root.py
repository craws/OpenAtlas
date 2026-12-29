from http import HTTPStatus

from openatlas.api.api_v1.models.root import (
    ApiIndexResponse, HealthErrorResponse, HealthOkResponse)

index_response = {HTTPStatus.OK: ApiIndexResponse}
health_response = {
    HTTPStatus.OK: HealthOkResponse,
    HTTPStatus.SERVICE_UNAVAILABLE: HealthErrorResponse}
