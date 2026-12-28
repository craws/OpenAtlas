from http import HTTPStatus
from typing import Any

from flask import url_for
from rdflib import Dataset, RDF, URIRef

from openatlas import app
from openatlas.api.api_v1.formatters.la_formatter import format_la_entities
from openatlas.api.api_v1.formatters.lod import format_lod_entities
from openatlas.api.api_v1.models.geographic import GeoJsonFeatureCollection
from openatlas.api.api_v1.responses.iiif import (
    IIIF_CONTENT_TYPE, IIIF_GEOREF_CONTEXT, IIIF_PRESENTATION_CONTEXT)
from openatlas.api.api_v1.util.files import get_overlay_corners
from openatlas.database import gis as db_gis
from openatlas.database import overlay as db_overlay
from openatlas.models.annotation import AnnotationImage
from openatlas.models.settings import set_logo
from tests.base import ApiTestCase, insert


class ApiV1(ApiTestCase):

    def test_lod(self) -> None:
        c = self.client
        e = self.get_api_entities()

        rv = c.get(url_for('api_v1_lod.get_entity', uuid=e.place.uuid))
        assert 'application/ld+json' in rv.headers.get('Content-Type', '')
        rv_json = rv.get_json()
        assert rv_json[
                   '@context'] == 'https://linked.art/ns/v1/linked-art.json'
        assert '@graph' not in rv_json
        assert rv_json['type'] == 'Physical Thing'
        assert rv_json['_label'] == 'Shire'

        rv = c.get(
            url_for('api_v1_lod.get_entity_ext', uuid=e.place.uuid, ext='ttl'))
        assert 'text/turtle' in rv.headers.get('Content-Type', '')

        for params in [
            {'caseStudy': e.case_study.id, 'limit': 1, 'page': 2},
            {'caseStudy': e.place.uuid, 'limit': 5, 'offset': 2},
            {'startDate': '1988-02-03', 'endDate': '1988-04-03'},
            {
                'startDate': '-400',
                'endDate': '2000-05',
                'caseStudy': e.case_study.uuid,
                'sortBy': 'name',
                'sort': 'desc'},
            {'startDate': '2000', 'endDate': '-500'},
            {'startDate': '2000-02', 'endDate': '1900-02'},
            {'endDate': '2004-02'},
            {'endDate': '2001-02', 'search': e.place.name},
            {'endDate': '2020-04'},
            {
                'startDate': '-400-02-28',
                'endDate': '-500-03-15',
                'typeId': e.boundary_mark.id},
            {'startDate': '   '}]:
            rv = c.get(
                url_for(
                    'api_v1_lod.get_entities',
                    entity_class='acquisition',
                    **params))
            assert rv.status_code == HTTPStatus.OK

        for sort_field, sort_order in [
            ('startDate', 'asc'),
            ('start_date', 'desc'),
            ('endDate', 'asc'),
            ('end_date', 'desc')]:
            rv = c.get(
                url_for(
                    'api_v1_lod.get_entities',
                    entity_class='acquisition',
                    sortBy=sort_field,
                    sort=sort_order))
            assert rv.status_code == HTTPStatus.OK

        rv = c.get(
            url_for(
                'api_v1_lod.get_entities',
                entity_class='acquisition',
                sortBy='invalid_field'))
        assert rv.status_code == HTTPStatus.UNPROCESSABLE_ENTITY

        rv = c.get(
            url_for(
                'api_v1_lod.get_entities',
                entity_class='acquisition',
                startDate='0'))
        assert rv.status_code == HTTPStatus.UNPROCESSABLE_ENTITY
        assert b'There is no year 0' in rv.data

        for params in [
            {'startDate': '2000-13'},
            {'startDate': '2000-13-15'},
            {'startDate': '2001-02-29'},
            {'startDate': 'invalid'},
            {'startDate': '2020-01-01-01'},
            {'startDate': '999999999'},
            {'search': 'bad\x00search'}]:
            rv = c.get(
                url_for(
                    'api_v1_lod.get_entities',
                    entity_class='acquisition'),
                query_string=params)
            assert rv.status_code == HTTPStatus.UNPROCESSABLE_ENTITY

        rv = c.get(
            url_for(
                'api_v1_lod.get_entities',
                entity_class='type',
                limit=1,
                page=2))
        assert rv.status_code == HTTPStatus.OK
        assert 'prev' in rv.get_json()

        rv = c.get(
            url_for(
                'api_v1_lod.get_entities',
                entity_class='place',
                search='%'))
        assert rv.status_code == HTTPStatus.OK
        assert rv.get_json()['partOf']['totalItems'] == 0

        rv = c.get(
            url_for(
                'api_v1_lod.get_entities',
                entity_class='place',
                limit=1,
                page=999))
        assert rv.status_code == HTTPStatus.OK
        out_of_range = rv.get_json()
        assert out_of_range['partOf']['totalItems'] > 0
        assert out_of_range['orderedItems'] == []

        assert format_lod_entities([]) == {
            '@context': [
                'https://linked.art/ns/v1/linked-art.json',
                'https://linked.art/ns/v1/search.json'],
            'type': 'OrderedCollection',
            'totalItems': 0,
            'orderedItems': []}

        rv = c.get(
            url_for(
                'api_v1_lod.get_entity',
                uuid='7404a969-97ba-4861-a555-3a97be2be967'))
        assert rv.status_code == HTTPStatus.NOT_FOUND

    def test_la(self) -> None:
        c = self.client
        self.upload_logo()
        e = self.get_api_entities()
        with app.test_request_context():
            app.preprocess_request()
            e.logo.link('P67', e.place)
            e.logo.link('P2', e.open_license)

        rv = c.get(url_for('api_v1_la.get_entity', uuid=e.place.uuid))
        response = rv.headers.get('Content-Type')
        assert response and 'application/ld+json' in response
        rv_json = rv.get_json()
        assert rv_json[
                   '@context'] == 'https://linked.art/ns/v1/linked-art.json'
        assert '@graph' not in rv_json
        assert rv_json['type'] == 'HumanMadeObject'
        assert rv_json['current_location']['type'] == 'Place'
        shire_location = rv_json['current_location']
        assert shire_location['id'] != rv_json['id']
        assert 'POLYGON' in shire_location['defined_by']
        assert 'POINT' in shire_location['defined_by']
        assert rv_json['_label'] == 'Shire'

        rv = c.get(
            url_for(
                'api_v1_la.get_entity_ext',
                uuid=e.place.uuid,
                ext='ttl'))
        response = rv.headers.get('Content-Type')
        assert response and 'text/turtle' in response

        rv = c.get(
            url_for(
                'api_v1_la.get_entity',
                uuid='7404a969-97ba-4861-a555-3a97be2be967'))
        assert rv.status_code == HTTPStatus.NOT_FOUND

        for class_ in ['place', 'person', 'artifact', 'file', 'type']:
            rv = c.get(
                url_for('api_v1_la.get_entities', entity_class=class_))
            assert rv.status_code == HTTPStatus.OK
            rv_json = rv.get_json()
            assert rv_json['type'] == 'OrderedCollectionPage'
            assert rv_json['orderedItems']
            assert rv_json['partOf']['type'] == 'OrderedCollection'

        rv = c.get(
            url_for(
                'api_v1_la.get_entities',
                entity_class='type',
                limit=1,
                page=2))
        assert rv.status_code == HTTPStatus.OK
        assert 'prev' in rv.get_json()

        assert format_la_entities([]) == {
            '@context': [
                'https://linked.art/ns/v1/linked-art.json',
                'https://linked.art/ns/v1/search.json'],
            'type': 'OrderedCollection',
            'totalItems': 0,
            'orderedItems': []}

        rv = c.get(url_for('api_v1_la.get_entity', uuid=e.move.uuid))
        part = rv.get_json()['part'][0]
        assert part['type'] == 'Move'
        assert part['moved'][0]['id'].endswith(e.artifact.uuid)
        assert part['moved_to']['type'] == 'Place'
        assert part['moved_from']['type'] == 'Place'
        assert part['moved_to']['id'] == shire_location['id']
        assert part['moved_from']['id'] == shire_location['id']
        assert 'influenced_by' in rv.get_json()

        rv = c.get(url_for('api_v1_la.get_entity', uuid=e.empty_move.uuid))
        assert 'part' not in rv.get_json()

        rv = c.get(url_for('api_v1_la.get_entity', uuid=e.artifact.uuid))
        rv_json = rv.get_json()
        assert rv_json['produced_by']['type'] == 'Production'
        assert rv_json['destroyed_by']['type'] == 'Destruction'
        assert 'timespan' in rv_json['destroyed_by']
        assert 'changed_ownership_through' in rv_json
        assert 'modified_by' in rv_json

        rv = c.get(url_for('api_v1_la.get_entity', uuid=e.event.uuid))
        rv_json = rv.get_json()
        assert rv_json['type'] == 'Activity'
        assert 'took_place_at' in rv_json
        assert rv_json['took_place_at'][0]['type'] == 'Place'
        assert 'carried_out_by' in rv_json
        assert 'participant' in rv_json
        assert 'before' in rv_json
        assert 'timespan' in rv_json
        assert 'referred_to_by' in rv_json

        rv = c.get(url_for('api_v1_la.get_entity', uuid=e.event2.uuid))
        rv_json = rv.get_json()
        assert rv_json['part_of']['type'] == 'Activity'
        assert 'after' in rv_json

        rv = c.get(url_for('api_v1_la.get_entity', uuid=e.actor.uuid))
        rv_json = rv.get_json()
        assert rv_json['type'] == 'Person'
        assert 'member_of' in rv_json
        assert 'participated_in' in rv_json
        assert 'residence' in rv_json
        assert rv_json['residence'][0]['id'] == shire_location['id']
        assert rv_json['born']['took_place_at'][0]['id'] == shire_location['id']
        assert rv_json['died']['took_place_at'][0]['id'] == shire_location['id']
        assert 'referred_to_by' in rv_json

        rv = c.get(url_for('api_v1_la.get_entity', uuid=e.logo.uuid))
        rv_json = rv.get_json()
        assert rv_json['type'] == 'DigitalObject'
        assert 'dimension' in rv_json
        assert 'access_point' in rv_json
        assert 'created_by' in rv_json

        rv = c.get(url_for('api_v1_la.get_entity', uuid=e.source.uuid))
        rv_json = rv.get_json()
        assert rv_json['type'] == 'LinguisticObject'
        assert 'referred_to_by' in rv_json

        rv = c.get(url_for('api_v1_la.get_entity', uuid=e.bibliography.uuid))
        rv_json = rv.get_json()
        assert 'about' in rv_json

        rv = c.get(
            url_for(
                'api_v1_la.get_entity', uuid=e.stratigraphic_unit.uuid))
        assert 'attributed_by' in rv.get_json()

        rv = c.get(
            url_for('api_v1_la.get_entity', uuid=e.administrative_unit.uuid))
        assert 'defined_by' not in rv.get_json()

        for entity in (e.group, e.production, e.translation):
            rv = c.get(url_for('api_v1_la.get_entity', uuid=entity.uuid))
            assert rv.status_code == HTTPStatus.OK

        for entity in (e.place, e.feature):
            rv = c.get(url_for('api_v1_la.get_entity', uuid=entity.uuid))
            rv_json = rv.get_json()
            assert rv_json['type'] == 'HumanMadeObject'

    def test_system(self) -> None:
        c = self.client
        e = self.get_api_entities()

        rv = c.get(url_for('api_v1_root.api_v1_index'))
        assert rv.status_code == HTTPStatus.OK
        rv_json = rv.get_json()
        assert rv_json['name'] == "OpenAtlas API"
        assert 'version' in rv_json
        assert 'openapiSchema' in rv_json
        assert 'documentation' in rv_json
        assert 'manual' in rv_json

        rv = c.get(url_for('api_v1_system.get_system_info'))
        assert rv.status_code == HTTPStatus.OK
        rv_json = rv.get_json()
        assert 'apiVersions' in rv_json
        assert isinstance(rv_json['apiVersions'], dict)
        assert 'defaultLanguage' in rv_json
        assert 'iiif' in rv_json
        assert isinstance(rv_json['iiif'], dict)
        assert rv_json['iiif']['version'] == (
            '3' if rv_json['iiif']['enabled'] else None)
        assert 'imageProcessing' in rv_json
        assert isinstance(rv_json['imageProcessing'], dict)
        assert 'logoFileId' in rv_json
        assert 'mapConfig' in rv_json
        assert isinstance(rv_json['mapConfig'], dict)
        assert 'siteName' in rv_json
        assert 'version' in rv_json

        rv = c.get(
            url_for(
                'api_v1_system.get_entity_count',
                case_study=e.case_study.id))
        assert 'counts' in rv.get_json()

        rv = c.get(url_for('api_v1_system.get_system_classes'))
        assert rv.status_code == HTTPStatus.OK
        rv_json = rv.get_json()
        assert 'locale' in rv_json
        assert 'results' in rv_json
        assert isinstance(rv_json['results'], list)
        rv = c.get(url_for('api_v1_system.get_system_classes', locale='de'))
        assert 'de' in rv.get_json()['locale']

        rv = c.get(url_for('api_v1_system.get_entity_count'))
        assert 'counts' in rv.get_json()

        rv = c.get(url_for('api_v1_system.get_system_properties'))
        assert rv.status_code == HTTPStatus.OK
        assert 'properties' in rv.get_json()

    def test_vocabulary(self) -> None:
        c = self.client
        e = self.get_api_entities()

        rv = c.get(url_for('api_v1_vocabulary.get_vocabulary_list'))
        assert rv.status_code == HTTPStatus.OK
        assert any(
            v['timespan']['start']['earliest']
            for v in rv.get_json()['data'].values()
            if v['timespan'])

        rv = c.get(url_for('api_v1_vocabulary.get_vocabulary_tree'))
        assert rv.status_code == HTTPStatus.OK
        rv_json = rv.get_json()
        assert 'standard' in rv_json
        assert 'custom' in rv_json
        assert 'place' in rv_json
        assert 'value' in rv_json
        assert 'system' in rv_json
        assert 'tools' in rv_json

        rv = c.get(
            url_for(
                'api_v1_vocabulary.get_vocabulary_item',
                id=e.open_license.id))
        assert rv.status_code == HTTPStatus.OK

        rv = c.get(
            url_for(
                'api_v1_vocabulary.get_vocabulary_item',
                id=e.place.id))
        assert rv.status_code == HTTPStatus.NOT_FOUND

        rv = c.get(
            url_for(
                'api_v1_vocabulary.get_vocabulary_tree_by_class',
                openatlas_class='place'))
        assert rv.status_code == HTTPStatus.OK
        rv_json = rv.get_json()
        assert 'place' in rv_json

        rv = c.get(
            url_for(
                'api_v1_vocabulary.get_vocabulary_standard_by_class',
                openatlas_class='place',
                case_study=e.case_study.id))
        assert rv.status_code == HTTPStatus.OK
        rv_json = rv.get_json()
        assert 'data' in rv_json
        assert isinstance(rv_json['data'], list)

    def test_vocabulary_skos(self) -> None:
        skos = 'http://www.w3.org/2004/02/skos/core#'
        c = self.client
        e = self.get_api_entities()
        root_uri = URIRef(
            url_for(
                'api.entity_uuid', uuid=e.license.uuid, _external=True))
        sub_uri = URIRef(
            url_for(
                'api.entity_uuid', uuid=e.open_license.uuid, _external=True))

        rv = c.get(
            url_for(
                'api_v1_vocabulary.get_vocabulary_skos_ext',
                id=e.license.id,
                ext='ttl'))
        assert rv.status_code == HTTPStatus.OK
        assert 'text/turtle' in rv.headers.get('Content-Type', '')
        graph = Dataset()
        graph.parse(data=rv.data, format='turtle')
        assert (root_uri, RDF.type, URIRef(f'{skos}ConceptScheme')) in graph
        assert (sub_uri, RDF.type, URIRef(f'{skos}Concept')) in graph
        assert (sub_uri, URIRef(f'{skos}topConceptOf'), root_uri) in graph
        assert (root_uri, URIRef(f'{skos}hasTopConcept'), sub_uri) in graph
        assert bool(
            list(graph.triples((None, URIRef(f'{skos}broader'), None))))
        assert bool(
            list(graph.triples((None, URIRef(f'{skos}narrower'), None))))
        assert bool(
            list(graph.triples((None, URIRef(f'{skos}inScheme'), root_uri))))
        assert bool(list(graph.objects(sub_uri, URIRef(f'{skos}exactMatch'))))
        assert bool(list(graph.objects(sub_uri, URIRef(f'{skos}closeMatch'))))
        assert bool(list(graph.objects(sub_uri, URIRef(f'{skos}scopeNote'))))

        rv = c.get(
            url_for('api_v1_vocabulary.get_vocabulary_skos', id=e.license.id))
        assert rv.status_code == HTTPStatus.OK
        assert 'application/ld+json' in rv.headers.get('Content-Type', '')

        rv = c.get(
            url_for(
                'api_v1_vocabulary.get_vocabulary_skos',
                id=999999))
        assert rv.status_code == HTTPStatus.NOT_FOUND
        rv = c.get(
            url_for(
                'api_v1_vocabulary.get_vocabulary_skos_ext',
                id=999999,
                ext='ttl'))
        assert rv.status_code == HTTPStatus.NOT_FOUND

    def test_metadata(self) -> None:
        c = self.client
        e = self.get_api_entities()

        rv = c.get(url_for('api_v1_metadata.get_case_studies'))
        assert rv.status_code == HTTPStatus.OK
        rv_json = rv.get_json()
        assert 'data' in rv_json
        assert isinstance(rv_json['data'], list)

        rv = c.get(
            url_for(
                'api_v1_metadata.get_case_study_by_id',
                id=e.case_study.id))
        assert rv.status_code == HTTPStatus.OK
        rv_json = rv.get_json()
        assert 'id' in rv_json
        assert 'name' in rv_json

        rv = c.get(url_for('api_v1_metadata.get_case_study_by_id', id=99999))
        assert rv.status_code == HTTPStatus.NOT_FOUND

        rv = c.get(url_for('api_v1_metadata.get_agents'))
        assert rv.status_code == HTTPStatus.OK
        rv_json = rv.get_json()
        assert 'data' in rv_json
        assert isinstance(rv_json['data'], list)

        rv = c.get(url_for('api_v1_metadata.get_agent_by_id', id=999999))
        assert rv.status_code == HTTPStatus.NOT_FOUND
        assert rv.get_json()['details']['provided_id'] == '999999'

        rv = c.get(url_for('api_v1_metadata.get_agent_by_id', id=1))
        assert rv.status_code == HTTPStatus.OK
        rv_json = rv.get_json()
        assert 'name' in rv_json
        assert 'class' in rv_json

    def test_files(self) -> None:
        c = self.client
        self.upload_logo()
        e = self.get_api_entities()
        lic_url = 'https://creativecommons.org/licenses/by/4.0/'
        with app.test_request_context():
            app.preprocess_request()
            lic_ext_ref = insert('external_reference', lic_url)
            lic_ext_ref.link('P67', e.open_license)
            e.logo.link('P2', e.open_license)
            e.logo.link('P67', e.actor)
            e.file_not_public.link('P67', e.actor)
            e.file_without_licences.link('P67', e.actor)

        with c.get(
                url_for('api_v1_files.display_file', id=e.logo.id)) as rv:
            assert rv.status_code in (HTTPStatus.OK, HTTPStatus.FOUND)
        with c.get(
                url_for(
                    'api_v1_files.display_file',
                    id=e.file_without_file.id)) as rv:
            assert rv.status_code == HTTPStatus.NOT_FOUND
        with c.get(
                url_for(
                    'api_v1_files.display_file',
                    id=e.logo.id,
                    download=True)) as rv:
            assert rv.status_code == HTTPStatus.OK
            assert f'filename={e.logo.id}.png' in rv.headers.get(
                'Content-Disposition', '')

        with c.get(
                url_for('api_v1_files.display_thumbnail', id=e.logo.id)) as rv:
            assert rv.status_code in (HTTPStatus.OK, HTTPStatus.FOUND)
        with c.get(
                url_for(
                    'api_v1_files.display_thumbnail',
                    id=e.file_without_file.id)) as rv:
            assert rv.status_code == HTTPStatus.NOT_FOUND
        with c.get(
                url_for(
                    'api_v1_files.display_thumbnail',
                    id=e.logo.id,
                    download=True)) as rv:
            assert rv.status_code == HTTPStatus.OK
            assert f'filename={e.logo.id}.png' in rv.headers.get(
                'Content-Disposition', '')

        with c.get(
                url_for(
                    'api_v1_files.display_thumbnail',
                    id=e.file_not_public.id)) as rv:
            assert rv.status_code == HTTPStatus.FORBIDDEN

        with c.get(
                url_for(
                    'api_v1_files.display_thumbnail',
                    id=e.file_without_licences.id)) as rv:
            assert rv.status_code == HTTPStatus.FORBIDDEN

        with c.get(
                url_for(
                    'api_v1_files.display_thumbnail',
                    id=e.place.id)) as rv:
            assert rv.status_code == HTTPStatus.NOT_FOUND

        rv = c.get(url_for('api_v1_files.get_public_files'))
        assert rv.status_code == HTTPStatus.OK
        assert 'data' in rv.get_json()

        rv = c.get(
            url_for('api_v1_files.get_public_files_by_entity', id=e.actor.id))
        assert rv.status_code == HTTPStatus.OK
        json_data = rv.get_json()
        assert 'data' in json_data
        file_ids = [item['id'] for item in json_data['data']]
        assert e.logo.id in file_ids
        assert e.file_not_public.id not in file_ids
        assert e.file_without_licences.id not in file_ids
        file_item = next(
            item for item in json_data['data'] if item['id'] == e.logo.id)
        assert file_item['iiifManifestUrl'].endswith(
            f'/api/1/iiif/{e.logo.id}/manifest')

        rv = c.get(
            url_for('api_v1_files.get_public_files_by_entity', id=e.weight.id))
        assert rv.status_code == HTTPStatus.OK
        assert rv.get_json()['data'] == []
        assert rv.get_json()['totalItems'] == 0

        rv = c.get(url_for('api_v1_files.get_overlay_files'))
        assert rv.status_code == HTTPStatus.OK
        overlay_json = rv.get_json()
        assert 'data' in overlay_json
        assert overlay_json['totalItems'] == len(overlay_json['data'])
        assert overlay_json['first'] is not None
        assert overlay_json['last'] is not None
        assert e.logo.id not in [item['id'] for item in overlay_json['data']]

        with app.test_request_context():
            app.preprocess_request()
            db_overlay.insert({
                'image_id': e.logo.id,
                'bounding_box': (
                    '[[48.791618, 15.505868], '
                    '[48.791630, 15.514762], '
                    '[48.787146, 15.505882]]')})

        rv = c.get(url_for('api_v1_files.get_overlay_files', limit=1, page=1))
        assert rv.status_code == HTTPStatus.OK
        page1 = rv.get_json()
        assert page1['totalItems'] == overlay_json['totalItems'] + 1
        assert len(page1['data']) == 1
        assert page1['previous'] is None
        assert page1['next'] is not None

        rv = c.get(url_for('api_v1_files.get_overlay_files', limit=1, page=2))
        assert rv.status_code == HTTPStatus.OK
        page2 = rv.get_json()
        assert len(page2['data']) == 1
        assert page2['previous'] is not None
        assert page2['data'][0]['id'] != page1['data'][0]['id']

    def test_iiif(self) -> None:
        c = self.client
        self.upload_logo()
        e = self.get_api_entities()
        lic_url = 'https://creativecommons.org/licenses/by/4.0/'
        with app.test_request_context():
            app.preprocess_request()
            lic_ext_ref = insert('external_reference', lic_url)
            lic_ext_ref.link('P67', e.open_license)
            xss_source = insert(
                'external_reference',
                'https://example.org/source',
                description='&lt;img src=x onerror=alert(1)&gt;')
            e.logo.link('P2', e.open_license)
            e.logo.link('P67', e.actor)
            e.logo.link('P67', lic_ext_ref, inverse=True)
            e.logo.link('P67', xss_source, description='p."1"', inverse=True)
            set_logo(e.logo.id)
            overlay_data = {
                'image_id': e.logo.id,
                'bounding_box': (
                    '[[48.58653, 15.64356], [48.58709, 15.64294]]')}
            db_overlay.insert(overlay_data)

            AnnotationImage.insert(
                image_id=e.logo.id,
                coordinates='10,10,50,50',
                entity_id=e.place.id,
                text='Sample IIIF annotation')
            AnnotationImage.insert(
                image_id=e.logo.id,
                coordinates='20,20,40,40',
                entity_id=e.actor.id,
                text='Second IIIF annotation')
            annotations = AnnotationImage.get_by_file_id(e.logo.id)
            annotation_id = annotations[0].id

        assert IIIF_CONTENT_TYPE == (
            f'application/ld+json;profile="{IIIF_PRESENTATION_CONTEXT}"')

        rv = c.get(
            url_for(
                'api_v1_iiif.get_iiif_manifest',
                id=e.logo.id))
        assert rv.status_code == HTTPStatus.OK
        assert rv.headers['Content-Type'] == IIIF_CONTENT_TYPE
        manifest = rv.get_json()
        assert manifest['type'] == 'Manifest'
        assert manifest['@context'] == [
            IIIF_GEOREF_CONTEXT,
            IIIF_PRESENTATION_CONTEXT]
        assert '@context' not in manifest['items'][0]
        assert '@context' not in manifest['items'][0]['items'][0]['items'][0]
        assert (
                '@context' not in
                manifest['items'][0]['annotations'][0]['items'][0])
        assert manifest['id'].endswith(
            f'/api/1/iiif/{e.logo.id}/manifest')
        assert manifest['rights'] == lic_url
        assert manifest['seeAlso'][0]['format'] == 'text/html'
        site_provider = manifest['provider'][0]
        assert site_provider['type'] == 'Agent'
        assert site_provider['label']['en'] == [
            c.get(url_for('api_v1_system.get_system_info')).get_json()[
                'siteName']]
        assert site_provider['homepage'][0] == {
            'id': url_for('overview', _external=True),
            'type': 'Text',
            'label': site_provider['label'],
            'format': 'text/html'}
        assert site_provider['logo']
        statement = manifest['requiredStatement']['value']['en'][0]
        assert 'Public domain' in statement

        rv = c.get(
            url_for('api_v1_iiif.get_iiif_georeference', id=e.logo.id))
        assert rv.status_code == HTTPStatus.OK
        assert rv.headers['Content-Type'] == IIIF_CONTENT_TYPE
        georeference = rv.get_json()
        georeference_path = f'/api/1/iiif/{e.logo.id}/georeference'
        assert georeference['id'].endswith(georeference_path)
        assert georeference['@context'] == [
            IIIF_GEOREF_CONTEXT,
            IIIF_PRESENTATION_CONTEXT]
        georeference_annotation = georeference['items'][0]
        assert '@context' not in georeference_annotation
        assert georeference_annotation['id'].endswith('#annotation')
        assert georeference_annotation['motivation'] == 'georeferencing'
        georeference_source = georeference_annotation['target']['source']
        assert georeference_source['type'] == 'ImageService2'
        assert georeference_source['partOf'] == [
            {
                'id': manifest['id'],
                'type': 'Manifest'}]
        assert georeference_source['provider'] == [site_provider]
        features = georeference_annotation['body']['features']
        assert (
                [feature['geometry']['coordinates'] for feature in features]
                == [
                    [15.64294, 48.58709], [15.64356, 48.58709],
                    [15.64294, 48.58653]])

        rv = c.get(
            url_for('api_v1_iiif.get_iiif_canvas', id=e.logo.id))
        assert rv.status_code == HTTPStatus.OK
        canvas = rv.get_json()
        assert canvas['@context'] == IIIF_PRESENTATION_CONTEXT
        assert '@context' not in canvas['items'][0]['items'][0]
        assert '@context' not in canvas['annotations'][0]['items'][0]
        canvas_path = f'/api/1/iiif/{e.logo.id}/canvas'
        assert canvas['id'].endswith(canvas_path)
        assert manifest['items'][0]['id'].endswith(canvas_path)
        assert canvas['items'][0]['id'].endswith(f'{canvas_path}#page-1')
        assert canvas['thumbnail'][0]['format'] == 'image/jpeg'
        assert any(
            annotation_page['id'].endswith(georeference_path)
            for annotation_page in canvas['annotations'])

        # Image
        rv = c.get(
            url_for('api_v1_iiif.get_iiif_image', id=e.logo.id))
        assert rv.status_code == HTTPStatus.OK
        image = rv.get_json()
        assert rv.headers['Content-Type'] == IIIF_CONTENT_TYPE
        image_path = f'/api/1/iiif/{e.logo.id}/image'
        assert image['@context'] == IIIF_PRESENTATION_CONTEXT
        assert image['body']['service'][0]['type'] == 'ImageService2'
        assert image['body']['id'].endswith('/full/full/0/default.jpg')
        assert image['body']['format'] == 'image/jpeg'
        assert image['id'].endswith(image_path)
        assert image['target'].endswith(canvas_path)
        assert canvas['items'][0]['items'][0]['id'].endswith(image_path)

        # Annotation list
        rv = c.get(
            url_for(
                'api_v1_iiif.get_iiif_annotation_list',
                id=e.logo.id))
        assert rv.status_code == HTTPStatus.OK
        annotation_list = rv.get_json()
        assert rv.headers['Content-Type'] == IIIF_CONTENT_TYPE
        annotation_list_path = f'/api/1/iiif/{e.logo.id}/annotation-page'
        assert annotation_list['@context'] == IIIF_PRESENTATION_CONTEXT
        assert annotation_list['type'] == 'AnnotationPage'
        assert annotation_list['id'].endswith(annotation_list_path)
        annotation_texts = {
            item['body'][-1]['value'] for item in annotation_list['items']}
        assert annotation_texts == {
            'Sample IIIF annotation',
            'Second IIIF annotation'}
        assert '@context' not in annotation_list['items'][0]
        assert canvas['annotations'][0]['id'].endswith(annotation_list_path)

        # Annotation
        rv = c.get(
            url_for(
                'api_v1_iiif.get_iiif_annotation',
                id=annotation_id))
        assert rv.status_code == HTTPStatus.OK
        annotation = rv.get_json()
        assert rv.headers['Content-Type'] == IIIF_CONTENT_TYPE
        annotation_path = f'/api/1/iiif/annotation/{annotation_id}'
        assert annotation['@context'] == IIIF_PRESENTATION_CONTEXT
        assert annotation['type'] == 'Annotation'
        assert annotation['id'].endswith(annotation_path)
        assert annotation['body'][0]['type'] == 'TextualBody'
        assert annotation['target']['type'] == 'SpecificResource'
        assert annotation['target']['source'].endswith(canvas_path)
        assert [s['type'] for s in annotation['target']['selector']] == [
            'FragmentSelector', 'SvgSelector']

        rv = c.get(
            url_for(
                'api_v1_iiif.get_iiif_manifest',
                id=e.logo.id,
                url='https://front.example/entity/'))
        assert rv.status_code == HTTPStatus.OK
        override = rv.get_json()
        assert override['seeAlso'][0]['id'] == (
            f'https://front.example/entity/{e.actor.id}')
        assert 'url=' in override['items'][0]['annotations'][0]['id']

        rv = c.get(f'/api/1/iiif/{e.logo.id}/manifest?url=ftp://example.org/')
        assert rv.status_code == HTTPStatus.UNPROCESSABLE_ENTITY

        logo = site_provider['logo'][0]
        assert logo['format'] == 'image/jpeg'
        assert 'service' not in logo

        with app.test_request_context():
            app.preprocess_request()
            set_logo()
        no_logo_manifest = c.get(
            url_for('api_v1_iiif.get_iiif_manifest', id=e.logo.id)).get_json()
        no_logo_provider = no_logo_manifest['provider'][0]
        assert no_logo_provider['label'] == site_provider['label']
        assert no_logo_provider['homepage'] == site_provider['homepage']
        assert 'logo' not in no_logo_provider
        no_logo_georeference = c.get(
            url_for(
                'api_v1_iiif.get_iiif_georeference',
                id=e.logo.id)).get_json()
        no_logo_source = no_logo_georeference['items'][0][
            'target']['source']
        assert no_logo_source['provider'] == [no_logo_provider]

        with app.test_request_context():
            app.preprocess_request()
            set_logo(e.logo.id)

        openapi = c.get('/api/1/docs/openapi.json').get_json()
        iiif_paths = {
            f'/api/1/iiif/{{id}}/{endpoint}'
            for endpoint in (
                'manifest', 'canvas', 'image', 'annotation-page',
                'georeference')}
        iiif_paths.add('/api/1/iiif/annotation/{id}')
        assert iiif_paths <= openapi['paths'].keys()
        assert not any(
            path.startswith('/api/1/iiif/') and '{version}' in path
            for path in openapi['paths'])

        for path in (
                f'/api/1/iiif/{e.logo.id}/annotation-list',
                f'/api/1/iiif/{annotation_id}/annotation',
                f'/api/1/iiif/{e.logo.id}/georeference/annotation',
                f'/api/1/iiif/{e.logo.id}/manifest/3',
                f'/api/1/iiif/{e.logo.id}/canvas/3',
                f'/api/1/iiif/{e.logo.id}/image/3',
                f'/api/1/iiif/{e.logo.id}/annotation-page/3',
                f'/api/1/iiif/annotation/{annotation_id}/3'):
            assert c.get(path).status_code == HTTPStatus.NOT_FOUND

        rv = c.get('/api/1/iiif/999999/manifest')
        assert rv.status_code == HTTPStatus.NOT_FOUND
        assert rv.mimetype == 'application/json'
        assert rv.get_json()['details']['provided_id'] == '999999'

        for id_ in [0, 999999]:
            rv = c.get(f'/api/1/iiif/annotation/{id_}')
            assert rv.status_code == HTTPStatus.NOT_FOUND
            assert rv.get_json()['details']['provided_id'] == str(id_)

        for bad_box in (
                'bad-box[',
                '123',
                '[[48, 15]]',
                '[[0, 0], [0, 0], [0, 0]]',
                '[[95, 15], [96, 16], [95, 17]]',
                '[[1e309, 0], [1, 0], [0, 1]]'):
            assert get_overlay_corners(bad_box) is None

        with app.test_request_context():
            app.preprocess_request()
            db_overlay.update({
                    'image_id': e.logo.id,
                    'bounding_box': 'bad-box['})
        rv = c.get(
            url_for('api_v1_iiif.get_iiif_georeference', id=e.logo.id))
        assert rv.status_code == HTTPStatus.NOT_FOUND
        assert rv.get_json()['title'] == 'Georeference not found'

        with app.test_request_context():
            app.preprocess_request()
            overlay = db_overlay.get_by_object([e.logo.id])[0]
            db_overlay.remove(overlay['id'])
        rv = c.get(
            url_for('api_v1_iiif.get_iiif_georeference', id=e.logo.id))
        assert rv.status_code == HTTPStatus.NOT_FOUND
        assert rv.get_json()['title'] == 'Georeference not found'

    def test_search(self) -> None:
        c = self.client
        e = self.get_api_entities()
        with app.test_request_context():
            app.preprocess_request()
            insert('person', 'Smith', 'Exact match')
            insert('person', 'Smithson', 'Prefix match')
            insert('person', 'John Smith', 'Substring match')
            insert('person', 'Smyth', 'Phonetic match')
            insert('person', '1230', 'Numeric match')

        rv = c.get(
            url_for(
                'api_v1_frontend.search_entities',
                search='Smith',
                entityClass='person'))
        assert rv.status_code == HTTPStatus.OK
        data = rv.get_json()
        names = [item['name'] for item in data['data']]
        assert names[:4] == ['Smith', 'Smithson', 'John Smith', 'Smyth']
        assert data['data'][0]['systemClass'] == 'person'
        assert data['data'][0]['description'] == 'Exact match'

        rv = c.get('/api/1/search?search=0')
        assert rv.status_code == HTTPStatus.OK
        assert '1230' in [item['name'] for item in rv.get_json()['data']]

        rv = c.get(
            url_for(
                'api_v1_frontend.search_entities',
                search='Shire',
                entityClass='place'))
        assert rv.status_code == HTTPStatus.OK
        place_data = rv.get_json()['data']
        assert place_data[0]['name'] == 'Shire'
        assert place_data[0]['timespan'] is not None

        search_params: list[dict[str, Any]] = [
            {'entityClass': 'place', 'limit': 1, 'page': 2},
            {'startDate': '-400', 'endDate': '2050-05'},
            {'typeId': e.boundary_mark.id},
            {'typeId': str(e.boundary_mark.uuid)},
            {'caseStudy': e.case_study.id},
            {'caseStudy': str(e.case_study.uuid)},
            {'sortBy': 'startDate', 'sort': 'desc'}]
        for params in search_params:
            rv = c.get(
                url_for('api_v1_frontend.search_entities', **params))
            assert rv.status_code == HTTPStatus.OK
            res = rv.get_json()
            assert 'totalItems' in res
            assert 'first' in res
            assert 'last' in res

        rv = c.get(
            url_for(
                'api_v1_frontend.search_entities',
                typeId=999999))
        assert rv.status_code == HTTPStatus.OK
        assert rv.get_json()['data'] == []
        assert rv.get_json()['totalItems'] == 0

        rv = c.get('/api/1/search?search=%25')
        assert rv.status_code == HTTPStatus.OK
        assert rv.get_json()['totalItems'] == 0

        rv = c.get('/api/1/search?search=_')
        assert rv.status_code == HTTPStatus.OK
        underscore_data = rv.get_json()
        assert underscore_data['totalItems'] == 1
        assert '_' in underscore_data['data'][0]['name']

        rv = c.get('/api/1/search?search=foo%00bar')
        assert rv.status_code == HTTPStatus.UNPROCESSABLE_ENTITY

        rv = c.get('/api/1/search?startDate=999999-01-01')
        assert rv.status_code == HTTPStatus.BAD_REQUEST

    def test_geographic(self) -> None:
        c = self.client

        openapi = c.get('/api/1/docs/openapi.json').get_json()
        assert 'Geographic' in [t['name'] for t in openapi['tags']]
        bbox_op = openapi['paths']['/api/1/geographic/bbox']['get']
        assert bbox_op['tags'] == ['Geographic']

        rv = c.get('/api/1/geographic/bbox?bbox=-180,-90,180,90')
        assert rv.status_code == HTTPStatus.OK
        data = rv.get_json()
        GeoJsonFeatureCollection.model_validate(data)
        assert data['type'] == 'FeatureCollection'
        features = data['features']
        expected_total = 6
        point_dims = 2
        assert len(features) == expected_total
        names = {f['properties']['name'] for f in features}
        assert names == {'Shire', 'Mordor', 'Home of Baggins', 'Bar'}
        assert 'Gondor' not in names

        expected_keys = {
            'id', 'uuid', 'name', 'systemClass', 'description', 'timespan',
            'locationId', 'geometryId', 'geometryName', 'geometryDescription',
            'shapeType'}
        for feature in features:
            assert feature['type'] == 'Feature'
            assert expected_keys <= feature['properties'].keys()

        shire_features = [
            f for f in features if f['properties']['name'] == 'Shire']
        assert len(shire_features) == point_dims
        assert {f['geometry']['type'] for f in shire_features} == {
            'Point', 'Polygon'}
        assert shire_features[0]['properties']['timespan'] is not None

        mordor_features = [
            f for f in features if f['properties']['name'] == 'Mordor']
        assert {f['geometry']['type'] for f in mordor_features} == {
            'LineString', 'Polygon'}

        baggins = next(
            f for f in features
            if f['properties']['name'] == 'Home of Baggins')
        assert baggins['properties']['systemClass'] == 'feature'
        assert baggins['geometry']['type'] == 'Polygon'

        bar = next(f for f in features if f['properties']['name'] == 'Bar')
        assert bar['properties']['systemClass'] == 'stratigraphic_unit'
        assert bar['geometry']['type'] == 'LineString'

        rv = c.get(
            url_for(
                'api_v1_geographic.get_bbox',
                bbox='16.0,48.0,16.5,48.5'))
        assert rv.status_code == HTTPStatus.OK
        vienna_names = {
            f['properties']['name'] for f in rv.get_json()['features']}
        assert vienna_names == {'Shire', 'Bar'}

        for param in ('centroid_only', 'centroidOnly'):
            rv = c.get(f'/api/1/geographic/bbox?bbox=5,57,21,64&{param}=true')
            assert rv.status_code == HTTPStatus.OK
            scand = rv.get_json()['features']
            assert len(scand) == 1
            assert scand[0]['properties']['name'] == 'Home of Baggins'
            assert scand[0]['geometry']['type'] == 'Point'
            assert len(scand[0]['geometry']['coordinates']) == point_dims

        rv = c.get(
            '/api/1/geographic/bbox?bbox=5,57,21,64&centroid_only=false')
        assert rv.status_code == HTTPStatus.OK
        assert rv.get_json()['features'][0]['geometry']['type'] == 'Polygon'

        rv = c.get(
            '/api/1/geographic/bbox?bbox=-180,-90,180,90&centroid_only=true')
        assert rv.status_code == HTTPStatus.OK
        centroid_features = rv.get_json()['features']
        assert len(centroid_features) == len(features)
        for feature in centroid_features:
            assert feature['geometry']['type'] == 'Point'
            coords = feature['geometry']['coordinates']
            assert len(coords) == point_dims
            assert all(isinstance(v, float) for v in coords)

        rv = c.get('/api/1/geographic/bbox?bbox=-170,-80,-160,-70')
        assert rv.status_code == HTTPStatus.OK
        assert rv.get_json() == {'type': 'FeatureCollection', 'features': []}

        point_bbox = (
            '16.370696110389183,48.20857123273274,'
            '16.370696110389183,48.20857123273274')
        rv = c.get(f'/api/1/geographic/bbox?bbox={point_bbox}')
        assert rv.status_code == HTTPStatus.OK
        assert any(
            f['properties']['name'] == 'Shire'
            for f in rv.get_json()['features'])

        line_bbox = '16.370696110389183,48.0,16.370696110389183,49.0'
        rv = c.get(f'/api/1/geographic/bbox?bbox={line_bbox}')
        assert rv.status_code == HTTPStatus.OK
        assert any(
            f['properties']['name'] == 'Shire'
            for f in rv.get_json()['features'])

        rv = c.get(
            '/api/1/geographic/bbox?bbox=-180,-90,180,90&cluster=true&zoom=2')
        assert rv.status_code == HTTPStatus.OK
        clustered = rv.get_json()
        GeoJsonFeatureCollection.model_validate(clustered)
        cluster_feats = clustered['features']
        assert len(cluster_feats) < expected_total
        clusters = [
            f for f in cluster_feats if f['properties'].get('cluster')]
        assert clusters
        assert sum(
            f['properties'].get('pointCount', 1)
            for f in cluster_feats) == expected_total
        bbox_len = 4
        for cl in clusters:
            assert cl['geometry']['type'] == 'Point'
            assert cl['properties']['pointCount'] > 1
            exp_bbox = cl['properties']['expansionBbox']
            assert len(exp_bbox) == bbox_len
            assert exp_bbox[0] <= exp_bbox[2]
            assert exp_bbox[1] <= exp_bbox[3]

        rv = c.get(
            '/api/1/geographic/bbox?bbox=-180,-90,180,90&cluster=true')
        assert rv.status_code == HTTPStatus.OK
        auto_clustered = rv.get_json()
        GeoJsonFeatureCollection.model_validate(auto_clustered)
        assert sum(
            f['properties'].get('pointCount', 1)
            for f in auto_clustered['features']) == expected_total

        rv = c.get(f'/api/1/geographic/bbox?bbox={point_bbox}&cluster=true')
        assert rv.status_code == HTTPStatus.OK
        assert any(
            f['properties'].get('name') == 'Shire'
            for f in rv.get_json()['features'])

        rv = c.get(
            '/api/1/geographic/bbox?bbox=-180,-90,180,90&cluster=true&zoom=12')
        assert rv.status_code == HTTPStatus.OK
        unclustered_at_12 = rv.get_json()['features']
        assert len(unclustered_at_12) == expected_total
        assert not any(
            f['properties'].get('cluster') for f in unclustered_at_12)

        for centroid, expected_type in (
                ('false', 'Polygon'),
                ('true', 'Point')):
            rv = c.get(
                f'/api/1/geographic/bbox?bbox=5,57,21,64'
                f'&cluster=true&zoom=5&centroidOnly={centroid}')
            assert rv.status_code == HTTPStatus.OK
            singleton = rv.get_json()['features']
            assert len(singleton) == 1
            assert singleton[0]['properties']['name'] == 'Home of Baggins'
            assert singleton[0]['geometry']['type'] == expected_type

        for bad_zoom in ('-1', '26'):
            rv = c.get(
                f'/api/1/geographic/bbox?bbox=0,0,10,10'
                f'&cluster=true&zoom={bad_zoom}')
            assert rv.status_code == HTTPStatus.UNPROCESSABLE_ENTITY

        with app.test_request_context():
            app.preprocess_request()
            direct_place = insert('place', 'Direct GIS Place')
            db_gis.insert(
                {
                    'entity_id': direct_place.id,
                    'name': 'Direct Point',
                    'description': '',
                    'type': 'centerpoint',
                    'geojson': (
                        '{"type": "Point", "coordinates": [11.5, 48.1]}')},
                'point')
        rv = c.get('/api/1/geographic/bbox?bbox=11.0,48.0,12.0,48.5')
        assert rv.status_code == HTTPStatus.OK
        direct_data = rv.get_json()
        GeoJsonFeatureCollection.model_validate(direct_data)
        assert len(direct_data['features']) == 1
        direct_feat = direct_data['features'][0]
        assert direct_feat['properties']['name'] == 'Direct GIS Place'
        assert direct_feat['properties']['locationId'] is None
        assert direct_feat['geometry'] == {
            'type': 'Point',
            'coordinates': [11.5, 48.1]}

        rv = c.get(
            '/api/1/geographic/bbox?bbox=%2016.0,%2048.0,%2017.0,%2049.0%20')
        assert rv.status_code == HTTPStatus.OK

        rv = c.get('/api/1/geographic/bbox')
        assert rv.status_code == HTTPStatus.UNPROCESSABLE_ENTITY

        for bad_bbox in (
                'null',
                '16,48,17',
                '1,2,3,4,5',
                'a,b,c,d',
                'nan,0,1,1',
                'inf,0,1,1',
                '-181,0,10,10',
                '0,0,181,10',
                '0,-91,10,10',
                '0,0,10,91',
                '17,48,16,49',
                '16,49,17,48'):
            rv = c.get(
                url_for('api_v1_geographic.get_bbox', bbox=bad_bbox))
            assert rv.status_code == HTTPStatus.UNPROCESSABLE_ENTITY

    def test_docs(self) -> None:
        c = self.client
        for url in [
            '/api/1/docs/swagger',
            '/api/1/docs/openapi.json',
            '/api/1/docs/']:
            rv = c.get(url)
            assert rv.status_code == HTTPStatus.OK
        rv = c.get('/api/1/docs/Wrong!')
        assert rv.status_code == HTTPStatus.NOT_FOUND
        assert '/api/1/docs/swagger' in rv.get_json()['message']
