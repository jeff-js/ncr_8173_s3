class TestRegistro:
    def test_registro_exitoso(self, client):
        resp = client.post('/api/auth/register', json={
            'username': 'nuevo',
            'email': 'nuevo@example.com',
            'password': 'pass123',
        })
        assert resp.status_code == 201
        data = resp.get_json()
        assert data['user']['username'] == 'nuevo'
        assert data['user']['email'] == 'nuevo@example.com'
        assert 'password_hash' not in data['user']

    def test_registro_email_duplicado(self, client):
        client.post('/api/auth/register', json={
            'username': 'u1', 'email': 'dup@example.com', 'password': 'pass'
        })
        resp = client.post('/api/auth/register', json={
            'username': 'u2', 'email': 'dup@example.com', 'password': 'pass'
        })
        assert resp.status_code == 409

    def test_registro_username_duplicado(self, client):
        client.post('/api/auth/register', json={
            'username': 'dup', 'email': 'a@example.com', 'password': 'pass'
        })
        resp = client.post('/api/auth/register', json={
            'username': 'dup', 'email': 'b@example.com', 'password': 'pass'
        })
        assert resp.status_code == 409

    def test_registro_campos_faltantes(self, client):
        resp = client.post('/api/auth/register', json={'username': 'user'})
        assert resp.status_code == 400

    def test_registro_cuerpo_vacio(self, client):
        resp = client.post('/api/auth/register', json={})
        assert resp.status_code == 400


class TestLogin:
    def test_login_exitoso(self, client):
        client.post('/api/auth/register', json={
            'username': 'user', 'email': 'login@example.com', 'password': 'pass123'
        })
        resp = client.post('/api/auth/login', json={
            'email': 'login@example.com', 'password': 'pass123'
        })
        assert resp.status_code == 200
        assert resp.get_json()['user']['email'] == 'login@example.com'

    def test_login_contrasena_incorrecta(self, client):
        client.post('/api/auth/register', json={
            'username': 'user', 'email': 'u@example.com', 'password': 'correcta'
        })
        resp = client.post('/api/auth/login', json={
            'email': 'u@example.com', 'password': 'incorrecta'
        })
        assert resp.status_code == 401

    def test_login_usuario_inexistente(self, client):
        resp = client.post('/api/auth/login', json={
            'email': 'nadie@example.com', 'password': 'pass'
        })
        assert resp.status_code == 401

    def test_login_campos_faltantes(self, client):
        resp = client.post('/api/auth/login', json={'email': 'a@b.com'})
        assert resp.status_code == 400


class TestLogout:
    def test_logout_exitoso(self, auth_client):
        resp = auth_client.post('/api/auth/logout')
        assert resp.status_code == 200

    def test_logout_no_autenticado(self, client):
        resp = client.post('/api/auth/logout')
        assert resp.status_code == 401


class TestMe:
    def test_me_autenticado(self, auth_client):
        resp = auth_client.get('/api/auth/me')
        assert resp.status_code == 200
        assert resp.get_json()['user']['username'] == 'testuser'

    def test_me_no_autenticado(self, client):
        resp = client.get('/api/auth/me')
        assert resp.status_code == 401
