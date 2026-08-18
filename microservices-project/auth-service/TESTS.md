# Tests unitarios de autenticación con JWT

Esta versión conserva las pruebas del trabajo práctico anterior y agrega las pruebas del trabajo práctico de generación, decodificación y validación de JWT.

## Ejecutar

Desde `auth-service`:

```powershell
py -m pip install -r .\requirements.txt
py -m pytest
```

Resultado comprobado:

```text
33 passed
```

## Cobertura de JWT

Se comprueba:

- generación del token;
- claims `id`, `email`, `role` y `exp`;
- expiración de una hora;
- verificación de token válido;
- rechazo de token modificado;
- rechazo de token expirado;
- rechazo de token firmado con otra clave;
- decodificación del payload;
- lectura de id, email, role y expiración;
- retorno `None` al decodificar un token inválido;
- diferencia entre decodificar y verificar.

También se comprueba:

- `GET /api/auth/profile` con token válido;
- rechazo sin token;
- rechazo con token inválido;
- login generando los claims requeridos.

## Nota sobre seguridad

`decode_token` no verifica la firma ni la expiración. Su resultado sirve para inspeccionar el contenido del JWT, no para autenticar al usuario.

Las rutas protegidas utilizan `verify_token`.
