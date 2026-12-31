import re
from http import HTTPStatus

from flask import g, url_for
from flask_jwt_extended import decode_token

from openatlas import app, check_incoming_tokens
from openatlas.database.token import get_tokens
from openatlas.display.util import link
from tests.base import TestBaseCase


class TokenTests(TestBaseCase):
    def test_token(self) -> None:
        c = self.client

        rv = c.get(url_for('api_token'))
        assert b'Token' in rv.data
        assert b'name="csrf_token"' in rv.data

        rv = c.get(url_for('generate_token'))
        assert b'generate' in rv.data

        generating_tokens = [
            {'expiration': 1, 'token_name': 'one day token', 'user': 1},
            {'expiration': 20, 'token_name': '20 day token', 'user': 4},
            {'expiration': 90, 'token_name': '90 day token', 'user': 3},
            {'expiration': 30, 'token_name': '30 day token', 'user': 2},
            {'expiration': 0, 'token_name': 'indefinite token', 'user': 2}]

        jwt_token_strings = []
        for token in generating_tokens:
            rv = c.post(url_for('generate_token'), data=token)
            for part in rv.headers['Set-Cookie'].split(';'):
                if 'jwt_token=' in part:
                    jwt_token_strings.append(part.replace('jwt_token=', ''))
                    break

        for token in generating_tokens:
            rv = c.post(
                url_for('generate_token'),
                data=token,
                follow_redirects=True)
            assert b'Token stored' in rv.data

        rv = c.post(
            url_for('api_token'),
            data={'user_id': 1, 'revoked': 'all', 'valid': 'all'})
        assert b'indefinite token' in rv.data

        with app.test_request_context():
            app.preprocess_request()
            tokens = get_tokens(0, 'all', 'all')

        for endpoint in [
                url_for('revoke_token', id_=tokens[0]['id']),
                url_for('authorize_token', id_=tokens[0]['id']),
                url_for('delete_token', id_=tokens[0]['id']),
                url_for('delete_revoked_tokens'),
                url_for('delete_invalid_tokens'),
                url_for('revoke_all_tokens'),
                url_for('authorize_all_tokens'),
                url_for('delete', id_=1),
                url_for('user_delete', id_=1),
                url_for('link_delete', id_=1, origin_id=1),
                url_for('note_delete', id_=1),
                url_for('log_delete'),
                url_for('hierarchy_delete', id_=1),
                url_for('rights_holder_delete', id_=1),
                url_for('project_delete', id_=1),
                url_for('overlay_remove', id_=1, place_id=1),
                url_for('sex_delete', id_=1),
                url_for('file_delete', name='1.png'),
                url_for('file_iiif_delete', filename='1.tif'),
                url_for('delete_iiif_file', id_=1),
                url_for('delete_iiif_files'),
                url_for('delete_export', view='sql', filename='test.sql'),
                url_for('delete_orphaned_resized_images'),
                url_for(
                    'delete_single_type_duplicate',
                    entity_id=1,
                    type_id=1),
                url_for('delete_link_duplicates'),
                url_for('annotation_image_delete', id_=1),
                url_for('annotation_image_delete', id_=1, origin='orphan'),
                url_for('annotation_text_delete', id_=1),
                url_for('annotation_image_relink', origin_id=1, entity_id=1),
                url_for('annotation_text_relink', origin_id=1, entity_id=1),
                url_for(
                    'annotation_image_remove_entity',
                    annotation_id=1,
                    entity_id=1),
                url_for(
                    'annotation_text_remove_entity',
                    annotation_id=1,
                    entity_id=1),
                url_for('logo_set', id_=1),
                url_for('logo_remove'),
                url_for('set_profile_image', id_=1, origin_id=1),
                url_for('make_iiif_available', id_=1),
                url_for('convert_iiif_files'),
                url_for('note_set_private', id_=1),
                url_for(
                    'reference_system_remove_class',
                    system_id=1,
                    name='person'),
                url_for('remove_class', id_=1, name='person'),
                url_for('required_remove', id_=1),
                url_for('type_set_selectable', id_=1),
                url_for('type_unset_selectable', id_=1),
                url_for('export_execute', format_='sql'),
                url_for('arche_execute'),
                url_for('rdf_execute'),
                url_for('resize_images')]:
            assert c.get(endpoint).status_code == HTTPStatus.METHOD_NOT_ALLOWED

        with app.test_request_context():
            xss_html = link(
                'remove',
                '/delete/1',
                post=True,
                confirm='Remove Foo" onmouseover="alert(1)?')
            assert 'data-confirm=' in xss_html
            assert '&#34;' in xss_html
            assert 'onsubmit=' not in xss_html
            assert 'onmouseover="alert(1)"' not in xss_html

        prev_csrf = app.config.get('WTF_CSRF_ENABLED', True)
        prev_methods = app.config.get('WTF_CSRF_METHODS')
        app.config['WTF_CSRF_ENABLED'] = True
        app.config['WTF_CSRF_METHODS'] = ['POST', 'PUT', 'PATCH', 'DELETE']
        try:
            rv_csrf = c.post(url_for('revoke_all_tokens'))
            assert rv_csrf.status_code == HTTPStatus.BAD_REQUEST
            assert b'400 - Bad Request' in rv_csrf.data
            assert b'400.jpg' in rv_csrf.data
            assert b'CSRF' in rv_csrf.data

            rv_ajax = c.post(
                url_for('ajax_bookmark'),
                data={'entity_id': 1})
            assert rv_ajax.status_code == HTTPStatus.BAD_REQUEST
            assert rv_ajax.is_json
            assert 'error' in rv_ajax.get_json()

            rv_form = c.get(url_for('api_token'))
            match = re.search(
                r'name="csrf_token" value="([^"]+)"',
                rv_form.data.decode())
            assert match is not None
            rv_ok = c.post(
                url_for('revoke_all_tokens'),
                data={'csrf_token': match.group(1)})
            assert rv_ok.status_code == HTTPStatus.FOUND
        finally:
            app.config['WTF_CSRF_ENABLED'] = prev_csrf
            app.config['WTF_CSRF_METHODS'] = prev_methods

        rv = c.post(
            url_for('revoke_token', id_=tokens[0]['id']),
            follow_redirects=True)
        assert b'Token revoked' in rv.data

        rv = c.post(
            url_for('authorize_token', id_=tokens[0]['id']),
            follow_redirects=True)
        assert b'Token authorized' in rv.data

        rv = c.post(url_for('revoke_all_tokens'), follow_redirects=True)
        assert b'All tokens revoked' in rv.data

        rv = c.post(url_for('authorize_all_tokens'), follow_redirects=True)
        assert b'All tokens authorize' in rv.data

        rv = c.post(
            url_for('revoke_token', id_=tokens[0]['id']),
            follow_redirects=True)
        assert b'Token revoked' in rv.data

        with app.test_request_context():
            app.preprocess_request()
            g.settings['api_public'] = False
            c.get(url_for('logout'))
            for token_ in jwt_token_strings:
                decoded = decode_token(token_)
                rv = c.get(
                    url_for('api_04.class_mapping'),
                    headers={'Authorization': f'Bearer {token_}'})
                if decoded['sub'] in ['Alice', 'Inactive']:
                    assert b'Token has been revoked' in rv.data
                else:
                    assert b'results' in rv.data

            assert check_incoming_tokens({'typ': 'Unknown'}, decoded) is True
            c.post(
                url_for('login'),
                data={'username': 'Alice', 'password': 'test'})

        rv = c.post(url_for('delete_revoked_tokens'), follow_redirects=True)
        assert b'Tokens deleted' in rv.data

        rv = c.post(url_for('delete_invalid_tokens'), follow_redirects=True)
        assert b'Tokens deleted' in rv.data

        rv = c.post(
            url_for('delete_token', id_=tokens[-1]['id']),
            follow_redirects=True)
        assert b'Token deleted' in rv.data
