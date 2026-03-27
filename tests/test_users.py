class TestObtenerPerfil:
    def test_obtener_perfil(self, auth_client):
        resp = auth_client.get('/api/users/profile')
        assert resp.status_code == 200
        assert resp.get_json()['user']['username'] == 'testuser'

    def test_obtener_perfil_no_autenticado(self, client):
        resp = client.get('/api/users/profile')
        assert resp.status_code == 401


class TestActualizarPerfil:
    def test_actualizar_username(self, auth_client):
        resp = auth_client.put('/api/users/profile', json={'username': 'nuevonombre'})
        assert resp.status_code == 200
        assert resp.get_json()['user']['username'] == 'nuevonombre'

    def test_actualizar_email(self, auth_client):
        resp = auth_client.put('/api/users/profile', json={'email': 'nuevo@example.com'})
        assert resp.status_code == 200
        assert resp.get_json()['user']['email'] == 'nuevo@example.com'

    def test_actualizar_username_duplicado(self, client):
        client.post('/api/auth/register', json={
            'username': 'existente', 'email': 'ex@example.com', 'password': 'pass'
        })
        client.post('/api/auth/register', json={
            'username': 'otro', 'email': 'otro@example.com', 'password': 'pass'
        })
        client.post('/api/auth/login', json={'email': 'otro@example.com', 'password': 'pass'})
        resp = client.put('/api/users/profile', json={'username': 'existente'})
        assert resp.status_code == 409

    def test_actualizar_perfil_sin_datos(self, auth_client):
        resp = auth_client.put('/api/users/profile', json={})
        assert resp.status_code == 400

    def test_actualizar_perfil_no_autenticado(self, client):
        resp = client.put('/api/users/profile', json={'username': 'x'})
        assert resp.status_code == 401


class TestCambiarContrasena:
    def test_cambiar_contrasena_exitosa(self, auth_client):
        resp = auth_client.put('/api/users/password', json={
            'current_password': 'password123',
            'new_password': 'nuevapass456',
        })
        assert resp.status_code == 200

    def test_cambiar_contrasena_actual_incorrecta(self, auth_client):
        resp = auth_client.put('/api/users/password', json={
            'current_password': 'incorrecta',
            'new_password': 'nuevapass456',
        })
        assert resp.status_code == 401

    def test_nueva_contrasena_muy_corta(self, auth_client):
        resp = auth_client.put('/api/users/password', json={
            'current_password': 'password123',
            'new_password': '123',
        })
        assert resp.status_code == 400

    def test_cambiar_contrasena_campos_faltantes(self, auth_client):
        resp = auth_client.put('/api/users/password', json={
            'current_password': 'password123',
        })
        assert resp.status_code == 400

    def test_cambiar_contrasena_no_autenticado(self, client):
        resp = client.put('/api/users/password', json={
            'current_password': 'pass', 'new_password': 'newpass'
        })
        assert resp.status_code == 401

    def test_login_con_nueva_contrasena(self, client):
        """Prueba de aceptación: después de cambiar contraseña, el login funciona con la nueva."""
        client.post('/api/auth/register', json={
            'username': 'cambiopass', 'email': 'cambio@example.com', 'password': 'original123'
        })
        client.post('/api/auth/login', json={'email': 'cambio@example.com', 'password': 'original123'})
        client.put('/api/users/password', json={
            'current_password': 'original123', 'new_password': 'nueva456'
        })
        client.post('/api/auth/logout')

        # login con contraseña vieja debe fallar
        resp_old = client.post('/api/auth/login', json={
            'email': 'cambio@example.com', 'password': 'original123'
        })
        assert resp_old.status_code == 401

        # login con contraseña nueva debe funcionar
        resp_new = client.post('/api/auth/login', json={
            'email': 'cambio@example.com', 'password': 'nueva456'
        })
        assert resp_new.status_code == 200


class TestListarUsuarios:
    def test_listar_usuarios(self, auth_client):
        resp = auth_client.get('/api/users')
        assert resp.status_code == 200
        assert len(resp.get_json()['users']) >= 1

    def test_listar_usuarios_no_autenticado(self, client):
        resp = client.get('/api/users')
        assert resp.status_code == 401
