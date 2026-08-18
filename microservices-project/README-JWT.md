# Microservicios - Autenticación JWT, validación y tests

Proyecto de microservicios con FastAPI, SQLAlchemy y JWT.

## Servicios

- Auth Service: `http://localhost:8002`
- User Service: `http://localhost:8000`
- Order Service: `http://localhost:8001`

## Trabajo práctico: Encriptar, desencriptar y validar tokens JWT

En esta versión se incorpora un `JwtService` responsable de:

- **Generar** tokens JWT firmados con `HS256`.
- Incluir `id`, `email`, `role` y `exp` en el payload.
- Establecer una expiración de **1 hora**.
- **Verificar** firma y expiración.
- **Decodificar** el payload sin verificar la firma, para poder inspeccionar su contenido.
- Exponer la ruta protegida `GET /api/auth/profile`.

> Un JWT no se "desencripta" para confiar en él. Decodificar permite leer el payload; verificar comprueba que el token fue firmado con la clave correcta y que no está vencido.

### Ejemplo de payload

```json
{
  "id": 1,
  "email": "test@mail.com",
  "role": "USER",
  "exp": 1770000000
}
```

La propiedad `exp` es generada automáticamente como una fecha/hora Unix por PyJWT.

## Flujo de autenticación

1. `POST /create-user` en Auth Service crea un usuario en memoria.
2. `POST /login` valida las credenciales y devuelve un JWT de 1 hora con `id`, `email`, `role` y `exp`.
3. `GET /api/auth/profile` valida el Bearer token y devuelve los datos autenticados.
4. User Service y Order Service continúan protegiendo sus endpoints con `Authorization: Bearer <token>`.
5. Order Service propaga el mismo token al consultar User Service.

El almacenamiento de usuarios del Auth Service es intencionalmente en memoria, tal como permite la consigna. Se pierde al reiniciar el contenedor.

## JwtService

Archivo:

```text
auth-service/jwt_service.py
```

Métodos equivalentes a la consigna:

| Consigna | Python |
|---|---|
| `generateToken(user)` | `generate_token(user)` |
| `verifyToken(token)` | `verify_token(token)` |
| `decodeToken(token)` | `decode_token(token)` |

### `generate_token`

Recibe un usuario con:

```json
{
  "id": 1,
  "email": "test@mail.com",
  "role": "USER"
}
```

y genera un JWT firmado con `HS256`, con expiración de 1 hora.

### `verify_token`

Comprueba:

- firma correcta;
- algoritmo `HS256`;
- token no vencido;
- existencia de `id`, `email`, `role` y `exp`.

Los tokens modificados, vencidos o firmados con otra clave son rechazados.

### `decode_token`

Lee el payload sin validar la firma ni la expiración. Si el token no tiene una estructura JWT válida, devuelve `None`.

**Importante:** el resultado de `decode_token` no debe utilizarse como información autenticada. Para una ruta protegida siempre se utiliza `verify_token`.

## Ruta protegida `/api/auth/profile`

### Solicitud

`GET http://localhost:8002/api/auth/profile`

Header:

```text
Authorization: Bearer <access_token>
```

### Respuesta esperada

```json
{
  "id": 1,
  "email": "test@mail.com",
  "role": "USER"
}
```

Sin token:

```text
401 - Token requerido
```

Con token inválido o modificado:

```text
401 - Token inválido
```

Con token vencido:

```text
401 - Token expirado
```

## Tests unitarios

Desde la carpeta `auth-service`:

```powershell
py -m pip install -r .\requirements.txt
py -m pytest
```

Resultado comprobado para esta versión:

```text
33 passed
```

Los tests incluyen los 17 tests del trabajo anterior y nuevas pruebas para:

- generación del token;
- email dentro del token;
- id dentro del token;
- role dentro del token;
- expiración de 1 hora;
- verificación de token válido;
- rechazo de token modificado;
- rechazo de token vencido;
- rechazo de token firmado con otra clave;
- decodificación y lectura de información;
- `decode_token` devuelve `None` para un JWT inválido;
- diferencia práctica entre decodificar y verificar;
- endpoint protegido `/api/auth/profile`;
- rechazo de solicitudes sin Bearer token;
- rechazo de tokens inválidos en `/api/auth/profile`.

## Buenas prácticas incorporadas

La implementación mantiene la separación de responsabilidades:

- **Encapsulamiento:** `JwtService` concentra las operaciones JWT.
- **Abstracción:** `PasswordHasher`, `JwtService`, `TokenValidator` y los servicios desacoplan la lógica.
- **Separación de responsabilidades:** endpoints, servicios y repositorios permanecen separados.
- **SOLID:** las responsabilidades están separadas y las dependencias pueden inyectarse.
- **Builder:** `JwtBuilder` se conserva para compatibilidad con los tests del trabajo anterior.
- **Tipado:** modelos Pydantic, tipos de retorno y anotaciones de Python.
- **Seguridad:** las rutas protegidas verifican el token antes de utilizar sus claims.
- **Contraseñas:** Auth Service utiliza PBKDF2-HMAC-SHA256 con salt aleatorio.
- **Response models:** las respuestas de usuarios no exponen la contraseña.

No se fuerza MVC clásico porque, al tratarse de microservicios con FastAPI, la separación `API -> Service -> Repository` resulta más natural para este proyecto.

## Ejecutar con Docker

Desde la carpeta raíz:

```powershell
docker compose up --build
```

Para comprobar el estado:

```powershell
docker compose ps
```

Para detener los servicios:

```powershell
docker compose down
```

Compose utiliza `JWT_SECRET_KEY` con un valor de desarrollo por defecto. En un entorno real debe utilizarse una clave secreta gestionada de forma segura.

## Prueba rápida con Postman

### 1. Crear usuario

`POST http://localhost:8002/create-user`

Body -> raw -> JSON:

```json
{
  "name": "Juan",
  "email": "juan@example.com",
  "password": "1234"
}
```

### 2. Login

`POST http://localhost:8002/login`

Body:

```json
{
  "email": "juan@example.com",
  "password": "1234"
}
```

Copiar `access_token`.

### 3. Consultar perfil

`GET http://localhost:8002/api/auth/profile`

Authorization -> **Bearer Token** -> pegar el token.

Debe responder:

```json
{
  "id": 1,
  "email": "juan@example.com",
  "role": "USER"
}
```

### 4. User Service con token

`GET http://localhost:8000/users`

Debe responder `200` si el token es válido.

### 5. Token inválido

Cambiar una parte del token y repetir la solicitud.

Debe devolver `401`.

### 6. Order Service con token

`GET http://localhost:8001/orders`

Debe responder `200` con un token válido.

### 7. Crear pedido

`POST http://localhost:8001/orders`

Con Bearer Token y body:

```json
{
  "user_id": 1,
  "product": "Notebook",
  "quantity": 2
}
```

Order Service consulta User Service y propaga el JWT.

## Preguntas teóricas

### 1. ¿Cuál es la diferencia entre decodificar y verificar un JWT?

**Decodificar** significa leer el header y el payload del JWT. No demuestra que el token sea auténtico.

**Verificar** significa comprobar la firma utilizando la clave secreta y además validar restricciones como la expiración. Por eso las rutas protegidas deben verificar, no solamente decodificar.

### 2. ¿Por qué no guardar la contraseña dentro del token?

Porque el payload de un JWT firmado con `HS256` no está cifrado: puede ser leído por quien posea el token. La contraseña es un secreto y nunca debe viajar dentro del JWT.

### 3. ¿Qué pasa si alguien modifica una parte del token?

La firma deja de coincidir con el contenido. Al ejecutar `verify_token`, PyJWT detecta que la firma no es válida y el token es rechazado.

### 4. ¿Para qué sirve la secret key?

Es la clave secreta utilizada para firmar y verificar el JWT con `HS256`. Solo los servicios que deben emitir o validar tokens deben conocerla.

### 5. ¿Qué significa que un token esté expirado?

Significa que la fecha/hora indicada por `exp` ya pasó. Aunque la firma sea correcta, el token deja de ser válido y `verify_token` lo rechaza.

## Estructura

```text
microservices-project/
├── README-JWT.md
├── docker-compose.yml
├── auth-service/
│   ├── main.py
│   ├── jwt_service.py
│   ├── jwt_handler.py
│   ├── security.py
│   ├── schemas/
│   ├── services/
│   └── tests/
│       ├── test_auth_service.py
│       ├── test_jwt_handler.py
│       ├── test_main.py
│       ├── test_password_hasher.py
│       ├── test_jwt_service.py
│       └── test_profile.py
├── user-service/
└── order-service/
```
