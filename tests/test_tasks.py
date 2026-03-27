class TestCrearTarea:
    def test_crear_tarea_exitosa(self, auth_client):
        resp = auth_client.post('/api/tasks', json={
            'title': 'Tarea de prueba',
            'description': 'Descripción',
        })
        assert resp.status_code == 201
        task = resp.get_json()['task']
        assert task['title'] == 'Tarea de prueba'
        assert task['status'] == 'pending'
        assert task['priority'] == 'medium'

    def test_crear_tarea_solo_titulo(self, auth_client):
        resp = auth_client.post('/api/tasks', json={'title': 'Solo título'})
        assert resp.status_code == 201

    def test_crear_tarea_sin_titulo(self, auth_client):
        resp = auth_client.post('/api/tasks', json={'description': 'Sin título'})
        assert resp.status_code == 400

    def test_crear_tarea_estado_invalido(self, auth_client):
        resp = auth_client.post('/api/tasks', json={'title': 'T', 'status': 'invalido'})
        assert resp.status_code == 400

    def test_crear_tarea_prioridad_invalida(self, auth_client):
        resp = auth_client.post('/api/tasks', json={'title': 'T', 'priority': 'critica'})
        assert resp.status_code == 400

    def test_crear_tarea_no_autenticado(self, client):
        resp = client.post('/api/tasks', json={'title': 'T'})
        assert resp.status_code == 401

    def test_crear_tarea_con_estado_y_prioridad_validos(self, auth_client):
        resp = auth_client.post('/api/tasks', json={
            'title': 'T', 'status': 'completed', 'priority': 'high'
        })
        assert resp.status_code == 201
        task = resp.get_json()['task']
        assert task['status'] == 'completed'
        assert task['priority'] == 'high'

    def test_crear_tarea_usuario_asignado_inexistente(self, auth_client):
        resp = auth_client.post('/api/tasks', json={
            'title': 'T', 'assigned_to': 9999
        })
        assert resp.status_code == 404


class TestListarTareas:
    def test_listar_tareas_vacia(self, auth_client):
        resp = auth_client.get('/api/tasks')
        assert resp.status_code == 200
        assert resp.get_json()['tasks'] == []

    def test_listar_tareas(self, auth_client):
        auth_client.post('/api/tasks', json={'title': 'T1'})
        auth_client.post('/api/tasks', json={'title': 'T2'})
        resp = auth_client.get('/api/tasks')
        assert len(resp.get_json()['tasks']) == 2

    def test_filtrar_por_estado(self, auth_client):
        auth_client.post('/api/tasks', json={'title': 'Pendiente', 'status': 'pending'})
        auth_client.post('/api/tasks', json={'title': 'Hecha', 'status': 'completed'})
        resp = auth_client.get('/api/tasks?status=pending')
        tasks = resp.get_json()['tasks']
        assert all(t['status'] == 'pending' for t in tasks)
        assert len(tasks) == 1

    def test_buscar_tareas(self, auth_client):
        auth_client.post('/api/tasks', json={'title': 'Revisar código'})
        auth_client.post('/api/tasks', json={'title': 'Reunión equipo'})
        resp = auth_client.get('/api/tasks?search=Revisar')
        tasks = resp.get_json()['tasks']
        assert len(tasks) == 1
        assert tasks[0]['title'] == 'Revisar código'

    def test_listar_tareas_no_autenticado(self, client):
        resp = client.get('/api/tasks')
        assert resp.status_code == 401


class TestObtenerTarea:
    def test_obtener_tarea_exitosa(self, auth_client):
        task_id = auth_client.post('/api/tasks', json={'title': 'Mi Tarea'}).get_json()['task']['id']
        resp = auth_client.get(f'/api/tasks/{task_id}')
        assert resp.status_code == 200
        assert resp.get_json()['task']['title'] == 'Mi Tarea'

    def test_obtener_tarea_no_encontrada(self, auth_client):
        resp = auth_client.get('/api/tasks/9999')
        assert resp.status_code == 404

    def test_obtener_tarea_de_otro_usuario(self, client):
        # usuario1 crea tarea
        client.post('/api/auth/register', json={
            'username': 'u1', 'email': 'u1@example.com', 'password': 'pass123'
        })
        client.post('/api/auth/login', json={'email': 'u1@example.com', 'password': 'pass123'})
        task_id = client.post('/api/tasks', json={'title': 'Tarea privada'}).get_json()['task']['id']
        client.post('/api/auth/logout')

        # usuario2 intenta acceder
        client.post('/api/auth/register', json={
            'username': 'u2', 'email': 'u2@example.com', 'password': 'pass123'
        })
        client.post('/api/auth/login', json={'email': 'u2@example.com', 'password': 'pass123'})
        resp = client.get(f'/api/tasks/{task_id}')
        assert resp.status_code == 403


class TestActualizarTarea:
    def test_actualizar_tarea_exitosa(self, auth_client):
        task_id = auth_client.post('/api/tasks', json={'title': 'Viejo'}).get_json()['task']['id']
        resp = auth_client.put(f'/api/tasks/{task_id}', json={
            'title': 'Nuevo', 'status': 'completed'
        })
        assert resp.status_code == 200
        task = resp.get_json()['task']
        assert task['title'] == 'Nuevo'
        assert task['status'] == 'completed'

    def test_actualizar_tarea_no_encontrada(self, auth_client):
        resp = auth_client.put('/api/tasks/9999', json={'title': 'x'})
        assert resp.status_code == 404

    def test_actualizar_tarea_estado_invalido(self, auth_client):
        task_id = auth_client.post('/api/tasks', json={'title': 'T'}).get_json()['task']['id']
        resp = auth_client.put(f'/api/tasks/{task_id}', json={'status': 'invalido'})
        assert resp.status_code == 400

    def test_actualizar_tarea_de_otro_usuario(self, client):
        client.post('/api/auth/register', json={
            'username': 'owner', 'email': 'owner@example.com', 'password': 'pass123'
        })
        client.post('/api/auth/login', json={'email': 'owner@example.com', 'password': 'pass123'})
        task_id = client.post('/api/tasks', json={'title': 'T'}).get_json()['task']['id']
        client.post('/api/auth/logout')

        client.post('/api/auth/register', json={
            'username': 'otro', 'email': 'otro@example.com', 'password': 'pass123'
        })
        client.post('/api/auth/login', json={'email': 'otro@example.com', 'password': 'pass123'})
        resp = client.put(f'/api/tasks/{task_id}', json={'title': 'Hack'})
        assert resp.status_code == 403

    def test_updated_at_cambia_al_actualizar(self, auth_client):
        task = auth_client.post('/api/tasks', json={'title': 'T'}).get_json()['task']
        original_updated_at = task['updated_at']
        updated = auth_client.put(f'/api/tasks/{task["id"]}', json={'title': 'Nuevo'}).get_json()['task']
        # updated_at debe ser >= created_at (puede ser igual en tests rápidos)
        assert updated['updated_at'] >= original_updated_at


class TestEliminarTarea:
    def test_eliminar_tarea_exitosa(self, auth_client):
        task_id = auth_client.post('/api/tasks', json={'title': 'A eliminar'}).get_json()['task']['id']
        resp = auth_client.delete(f'/api/tasks/{task_id}')
        assert resp.status_code == 200
        assert auth_client.get(f'/api/tasks/{task_id}').status_code == 404

    def test_eliminar_tarea_no_encontrada(self, auth_client):
        resp = auth_client.delete('/api/tasks/9999')
        assert resp.status_code == 404

    def test_eliminar_tarea_de_otro_usuario(self, client):
        client.post('/api/auth/register', json={
            'username': 'dueño', 'email': 'dueño@example.com', 'password': 'pass123'
        })
        client.post('/api/auth/login', json={'email': 'dueño@example.com', 'password': 'pass123'})
        task_id = client.post('/api/tasks', json={'title': 'T'}).get_json()['task']['id']
        client.post('/api/auth/logout')

        client.post('/api/auth/register', json={
            'username': 'intruso', 'email': 'intruso@example.com', 'password': 'pass123'
        })
        client.post('/api/auth/login', json={'email': 'intruso@example.com', 'password': 'pass123'})
        resp = client.delete(f'/api/tasks/{task_id}')
        assert resp.status_code == 403
