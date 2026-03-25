# Sistema de Gestión de Tareas
### Plásticos Sustentables — Uniminuto

Proyecto académico desarrollado para la asignatura **NRC-8173 - Pruebas de Software y Aseguramiento de la Calidad**. Implementa un sistema REST para gestionar tareas de empleados, incluyendo autenticación, autorización y un conjunto completo de pruebas automatizadas.

## Grupo 7

- [Gustavo Adolfo Uribe Montoya](gustavo.uribe-m@uniminuto.edu.co)
- [Leandro Lopez Vasquez ](leandro.lopez@uniminuto.edu.co)
- [Nicolas Esteban Rojas Cuervo](nicolas.rojas-cu@uniminuto.edu.co)
- [Karol Nicol Osorio Sanchez](karol.osorio-s@uniminuto.edu.co)
- [Jefferson Aguilar Suarez](jefferson.aguilar-m@uniminuto.edu.co)

---

## Tabla de Contenidos

1. [Descripción del Sistema](#descripción-del-sistema)
2. [Tecnologías Utilizadas](#tecnologías-utilizadas)
3. [Instalación y Configuración](#instalación-y-configuración)
4. [Ejecución](#ejecución)
5. [API — Endpoints](#api--endpoints)
6. [Pruebas de Software](#pruebas-de-software)
7. [Resultados de Cobertura](#resultados-de-cobertura)
8. [Casos de Prueba](#casos-de-prueba)
9. [Análisis de Resultados](#análisis-de-resultados)

---

## Descripción del Sistema

La empresa **Plásticos Sustentables** requirió un sistema de gestión de tareas para optimizar su producción y evitar retrasos. El sistema permite:

- Registro e inicio de sesión de usuarios (empleados)
- Creación, edición y eliminación de tareas
- Asignación de tareas a usuarios específicos
- Filtrado y búsqueda de tareas por estado o palabra clave
- Visualización de tareas completadas y pendientes
- Gestión de perfil: editar datos y cambiar contraseña

---

## Tecnologías Utilizadas

| Componente | Tecnología |
|---|---|
| Lenguaje | Python 3.11 |
| Framework web | Flask 3.0 |
| ORM / Base de datos | Flask-SQLAlchemy + SQLite |
| Autenticación | Flask-Login (sesiones) |
| Hashing de contraseñas | Werkzeug |
| Pruebas | pytest 8.1 |
| Cobertura | pytest-cov |
| Control de versiones | Git |

---

## Instalación y Configuración

**Requisitos previos:** Python 3.9 o superior, Git.

```bash
# 1. Crear entorno virtual
python -m venv venv

# 2. Activar entorno virtual
source venv/bin/activate        # macOS / Linux
venv\Scripts\activate           # Windows

# 3. Instalar dependencias
pip install -r requirements.txt
```

---

## Ejecución

```bash
# Levantar el servidor de desarrollo
python run.py
```

El servidor queda disponible en `http://localhost:5000`.

La base de datos SQLite (`instance/tasks.db`) se crea automáticamente al iniciar.

---

## API — Endpoints

Todas las rutas requieren autenticación (sesión activa) excepto `/register` y `/login`.

### Autenticación — `/api/auth`

| Método | Ruta | Descripción |
|--------|------|-------------|
| `POST` | `/register` | Registrar nuevo usuario |
| `POST` | `/login` | Iniciar sesión |
| `POST` | `/logout` | Cerrar sesión |
| `GET` | `/me` | Datos del usuario autenticado |

**Ejemplo — Registro:**
```json
POST /api/auth/register
{
  "username": "juanperez",
  "email": "juan@empresa.com",
  "password": "segura123"
}
```

### Tareas — `/api/tasks`

| Método | Ruta | Descripción |
|--------|------|-------------|
| `GET` | `/` | Listar tareas (parámetros: `status`, `search`, `assigned_to`) |
| `POST` | `/` | Crear tarea |
| `GET` | `/<id>` | Obtener tarea por ID |
| `PUT` | `/<id>` | Actualizar tarea |
| `DELETE` | `/<id>` | Eliminar tarea |

**Parámetros de filtro:**
- `?status=pending` — tareas pendientes
- `?status=completed` — tareas completadas
- `?search=texto` — búsqueda por título

**Valores válidos:**
- `status`: `pending`, `completed`
- `priority`: `low`, `medium`, `high`

**Ejemplo — Crear tarea:**
```json
POST /api/tasks
{
  "title": "Revisar línea de producción",
  "description": "Verificar línea 3",
  "status": "pending",
  "priority": "high",
  "assigned_to": 2
}
```

### Usuarios — `/api/users`

| Método | Ruta | Descripción |
|--------|------|-------------|
| `GET` | `/` | Listar todos los usuarios |
| `GET` | `/profile` | Ver perfil propio |
| `PUT` | `/profile` | Actualizar username o email |
| `PUT` | `/password` | Cambiar contraseña |

---

## Pruebas de Software

El proyecto aplica los principios del marco **PSACIS** e implementa tres niveles de pruebas:

### Tipos de Pruebas Implementadas

#### 1. Pruebas Unitarias
Verifican el comportamiento de componentes individuales de forma aislada. Se enfocan en validaciones de entrada/salida de cada endpoint sin depender de estado externo.

**Ejemplos:**
- Validación de campos requeridos al registrar usuario
- Validación de valores permitidos para `status` y `priority`
- Verificación de que `password_hash` no se expone en respuestas

#### 2. Pruebas de Integración
Verifican la interacción entre el API, la lógica de negocio y la base de datos en memoria (SQLite `:memory:`). Cada prueba trabaja con una base de datos limpia gracias al fixture `app` en `conftest.py`.

**Ejemplos:**
- Flujo completo de registro + login
- Crear tarea y verificar que aparece en el listado
- Filtrar tareas por estado después de crearlas con distintos estados

#### 3. Pruebas de Aceptación
Verifican flujos completos de usuario que representan requisitos del negocio.

**Ejemplo destacado — `test_login_con_nueva_contrasena`:**
```
1. Registrar usuario con contraseña original
2. Iniciar sesión
3. Cambiar contraseña
4. Cerrar sesión
5. Verificar que login con contraseña vieja falla (401)
6. Verificar que login con contraseña nueva funciona (200)
```

### Cómo Ejecutar las Pruebas

```bash
# Activar entorno virtual
source venv/bin/activate

# Ejecutar todos los tests con reporte de cobertura
pytest

# Ejecutar con detalle de cada test
pytest -v

# Ejecutar un módulo específico
pytest tests/test_auth.py
pytest tests/test_tasks.py
pytest tests/test_users.py

# Ejecutar un caso de prueba específico
pytest tests/test_auth.py::TestLogin::test_login_exitoso -v

# Generar reporte de cobertura en HTML
pytest --cov=app --cov-report=html
# El reporte queda en htmlcov/index.html
```

---

## Resultados de Cobertura

Ejecutado con Python 3.11.15, pytest 8.1.1, pytest-cov 5.0.0.

```
Name              Stmts   Miss  Cover   Missing
-----------------------------------------------
app/__init__.py      26      0   100%
app/auth.py          38      0   100%
app/models.py        33      1    97%   38
app/tasks.py         77      4    95%   30, 84, 90, 93
app/users.py         45      1    98%   38
-----------------------------------------------
TOTAL               219      6    97%
```

**Resultado:** 52 pruebas ejecutadas — **52 pasaron, 0 fallaron** — Cobertura total: **97%**

---

## Casos de Prueba

### Módulo: Autenticación (`test_auth.py`) — 13 pruebas

| ID | Clase | Caso de Prueba | Tipo | Resultado Esperado | Estado |
|----|-------|---------------|------|--------------------|--------|
| A01 | TestRegistro | test_registro_exitoso | Positivo | HTTP 201, usuario en respuesta sin `password_hash` | PASSED |
| A02 | TestRegistro | test_registro_email_duplicado | Negativo | HTTP 409 Conflict | PASSED |
| A03 | TestRegistro | test_registro_username_duplicado | Negativo | HTTP 409 Conflict | PASSED |
| A04 | TestRegistro | test_registro_campos_faltantes | Negativo | HTTP 400 Bad Request | PASSED |
| A05 | TestRegistro | test_registro_cuerpo_vacio | Negativo | HTTP 400 Bad Request | PASSED |
| A06 | TestLogin | test_login_exitoso | Positivo | HTTP 200, datos del usuario | PASSED |
| A07 | TestLogin | test_login_contrasena_incorrecta | Negativo | HTTP 401 Unauthorized | PASSED |
| A08 | TestLogin | test_login_usuario_inexistente | Negativo | HTTP 401 Unauthorized | PASSED |
| A09 | TestLogin | test_login_campos_faltantes | Negativo | HTTP 400 Bad Request | PASSED |
| A10 | TestLogout | test_logout_exitoso | Positivo | HTTP 200 | PASSED |
| A11 | TestLogout | test_logout_no_autenticado | Negativo | HTTP 401 Unauthorized | PASSED |
| A12 | TestMe | test_me_autenticado | Positivo | HTTP 200, datos del usuario | PASSED |
| A13 | TestMe | test_me_no_autenticado | Negativo | HTTP 401 Unauthorized | PASSED |

### Módulo: Tareas (`test_tasks.py`) — 24 pruebas

| ID | Clase | Caso de Prueba | Tipo | Resultado Esperado | Estado |
|----|-------|---------------|------|--------------------|--------|
| T01 | TestCrearTarea | test_crear_tarea_exitosa | Positivo | HTTP 201, campos correctos | PASSED |
| T02 | TestCrearTarea | test_crear_tarea_solo_titulo | Positivo | HTTP 201 | PASSED |
| T03 | TestCrearTarea | test_crear_tarea_sin_titulo | Negativo | HTTP 400 | PASSED |
| T04 | TestCrearTarea | test_crear_tarea_estado_invalido | Negativo | HTTP 400 | PASSED |
| T05 | TestCrearTarea | test_crear_tarea_prioridad_invalida | Negativo | HTTP 400 | PASSED |
| T06 | TestCrearTarea | test_crear_tarea_no_autenticado | Seguridad | HTTP 401 | PASSED |
| T07 | TestCrearTarea | test_crear_tarea_con_estado_y_prioridad_validos | Positivo | HTTP 201 | PASSED |
| T08 | TestCrearTarea | test_crear_tarea_usuario_asignado_inexistente | Negativo | HTTP 404 | PASSED |
| T09 | TestListarTareas | test_listar_tareas_vacia | Positivo | HTTP 200, array vacío | PASSED |
| T10 | TestListarTareas | test_listar_tareas | Positivo | HTTP 200, 2 tareas | PASSED |
| T11 | TestListarTareas | test_filtrar_por_estado | Integración | HTTP 200, solo `pending` | PASSED |
| T12 | TestListarTareas | test_buscar_tareas | Integración | HTTP 200, 1 resultado | PASSED |
| T13 | TestListarTareas | test_listar_tareas_no_autenticado | Seguridad | HTTP 401 | PASSED |
| T14 | TestObtenerTarea | test_obtener_tarea_exitosa | Positivo | HTTP 200 | PASSED |
| T15 | TestObtenerTarea | test_obtener_tarea_no_encontrada | Negativo | HTTP 404 | PASSED |
| T16 | TestObtenerTarea | test_obtener_tarea_de_otro_usuario | Seguridad | HTTP 403 Forbidden | PASSED |
| T17 | TestActualizarTarea | test_actualizar_tarea_exitosa | Positivo | HTTP 200, campos actualizados | PASSED |
| T18 | TestActualizarTarea | test_actualizar_tarea_no_encontrada | Negativo | HTTP 404 | PASSED |
| T19 | TestActualizarTarea | test_actualizar_tarea_estado_invalido | Negativo | HTTP 400 | PASSED |
| T20 | TestActualizarTarea | test_actualizar_tarea_de_otro_usuario | Seguridad | HTTP 403 Forbidden | PASSED |
| T21 | TestActualizarTarea | test_updated_at_cambia_al_actualizar | Integración | `updated_at` >= `created_at` | PASSED |
| T22 | TestEliminarTarea | test_eliminar_tarea_exitosa | Positivo | HTTP 200, luego 404 | PASSED |
| T23 | TestEliminarTarea | test_eliminar_tarea_no_encontrada | Negativo | HTTP 404 | PASSED |
| T24 | TestEliminarTarea | test_eliminar_tarea_de_otro_usuario | Seguridad | HTTP 403 Forbidden | PASSED |

### Módulo: Usuarios (`test_users.py`) — 15 pruebas

| ID | Clase | Caso de Prueba | Tipo | Resultado Esperado | Estado |
|----|-------|---------------|------|--------------------|--------|
| U01 | TestObtenerPerfil | test_obtener_perfil | Positivo | HTTP 200, sin `password_hash` | PASSED |
| U02 | TestObtenerPerfil | test_obtener_perfil_no_autenticado | Seguridad | HTTP 401 | PASSED |
| U03 | TestActualizarPerfil | test_actualizar_username | Positivo | HTTP 200, username actualizado | PASSED |
| U04 | TestActualizarPerfil | test_actualizar_email | Positivo | HTTP 200, email actualizado | PASSED |
| U05 | TestActualizarPerfil | test_actualizar_username_duplicado | Negativo | HTTP 409 | PASSED |
| U06 | TestActualizarPerfil | test_actualizar_perfil_sin_datos | Negativo | HTTP 400 | PASSED |
| U07 | TestActualizarPerfil | test_actualizar_perfil_no_autenticado | Seguridad | HTTP 401 | PASSED |
| U08 | TestCambiarContrasena | test_cambiar_contrasena_exitosa | Positivo | HTTP 200 | PASSED |
| U09 | TestCambiarContrasena | test_cambiar_contrasena_actual_incorrecta | Negativo | HTTP 401 | PASSED |
| U10 | TestCambiarContrasena | test_nueva_contrasena_muy_corta | Negativo | HTTP 400 (mínimo 6 chars) | PASSED |
| U11 | TestCambiarContrasena | test_cambiar_contrasena_campos_faltantes | Negativo | HTTP 400 | PASSED |
| U12 | TestCambiarContrasena | test_cambiar_contrasena_no_autenticado | Seguridad | HTTP 401 | PASSED |
| U13 | TestCambiarContrasena | test_login_con_nueva_contrasena | **Aceptación** | Login viejo falla (401), nuevo funciona (200) | PASSED |
| U14 | TestListarUsuarios | test_listar_usuarios | Positivo | HTTP 200, array con ≥1 usuario | PASSED |
| U15 | TestListarUsuarios | test_listar_usuarios_no_autenticado | Seguridad | HTTP 401 | PASSED |

---

## Análisis de Resultados

### Resumen General

| Métrica | Valor |
|---------|-------|
| Total de pruebas | 52 |
| Pruebas pasadas | 52 |
| Pruebas falladas | 0 |
| Cobertura de código | 97% |
| Líneas cubiertas | 213 / 219 |

### Distribución por Tipo de Prueba

| Tipo | Cantidad | Descripción |
|------|----------|-------------|
| Pruebas positivas | 22 | Flujos esperados con datos válidos |
| Pruebas negativas | 19 | Validación de entradas incorrectas |
| Pruebas de seguridad | 10 | Acceso no autorizado y control de acceso |
| Pruebas de integración | 4 | Interacción entre capas |
| Pruebas de aceptación | 1 | Flujo completo de usuario |

### Principios de Pruebas Aplicados

1. **Las pruebas demuestran la presencia de defectos, no su ausencia** — Se diseñaron casos negativos para cada endpoint para detectar el comportamiento ante entradas inválidas.

2. **Pruebas exhaustivas son imposibles** — Se priorizaron las combinaciones de mayor riesgo (autenticación, autorización entre usuarios, validación de datos).

3. **Pruebas tempranas** — Las pruebas se desarrollaron en paralelo con el código (enfoque test-first para los casos de seguridad).

4. **Agrupamiento de defectos** — La mayor concentración de validaciones está en los módulos de autenticación y tareas, donde el riesgo de negocio es más alto.

5. **Independencia de las pruebas** — Cada prueba usa una base de datos SQLite en memoria que se destruye al terminar, garantizando aislamiento total.

### Cobertura No Alcanzada (3%)

Las 6 líneas no cubiertas corresponden a ramas defensivas de bajo riesgo:
- `app/models.py:38` — Rama de `to_dict()` para `assigned_to = None`
- `app/tasks.py:30, 84, 90, 93` — Manejo de body vacío y ramas de filtro con assigned_to combinado

Estas líneas no representan riesgo funcional para los requisitos del sistema.

### Errores Identificados y Corregidos

Durante el desarrollo se identificaron y corrigieron los siguientes problemas:

| # | Problema | Corrección |
|---|----------|------------|
| 1 | Flask-Login redirigía a `/login` (HTML) en lugar de devolver JSON al acceder sin sesión | Se implementó `unauthorized_handler` personalizado que devuelve `{"error": "Autenticación requerida"}` con HTTP 401 |
| 2 | `updated_at` no se actualizaba al modificar una tarea vía Python | Se agrega `task.updated_at = datetime.utcnow()` explícitamente en el endpoint `PUT /tasks/<id>` |
| 3 | `User.query.get()` deprecado en SQLAlchemy 2.x | Migrado a `db.session.get(User, id)` y `db.get_or_404(Model, id)` |

---

## Estructura del Proyecto

```
/
├── app/
│   ├── __init__.py       # Factory de la aplicación Flask
│   ├── models.py         # Modelos User y Task (SQLAlchemy)
│   ├── auth.py           # Blueprint de autenticación
│   ├── tasks.py          # Blueprint de tareas (CRUD)
│   └── users.py          # Blueprint de usuarios (perfil)
├── tests/
│   ├── conftest.py       # Fixtures de pytest (app en memoria, clientes)
│   ├── test_auth.py      # 13 pruebas de autenticación
│   ├── test_tasks.py     # 24 pruebas de tareas
│   └── test_users.py     # 15 pruebas de usuarios
├── requirements.txt
├── pytest.ini
└── run.py
```

---

