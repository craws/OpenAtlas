from http import HTTPStatus

from openatlas.api.api_v1.models.root import ApiIndexResponse, HealthResponse

index_response = {HTTPStatus.OK: ApiIndexResponse}
health_response = {
    HTTPStatus.OK: HealthResponse,
    HTTPStatus.SERVICE_UNAVAILABLE: HealthResponse}
