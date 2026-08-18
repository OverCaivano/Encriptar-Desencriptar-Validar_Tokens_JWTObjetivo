# Respuestas -- Parte 6: Preguntas teóricas sobre JWT

## 1. ¿Qué diferencia hay entre decodificar y verificar un JWT?

**Decodificar** un JWT significa leer el contenido que está almacenado
dentro del token, como el `id`, el `email`, el `role` y la fecha de
expiración (`exp`). Decodificar el token no demuestra que sea auténtico
ni que haya sido creado por nuestro servidor.

**Verificar** un JWT significa comprobar que el token es válido y que su
firma coincide con la clave secreta utilizada por el servidor. Además,
durante la verificación se comprueba que el token no esté vencido. Por
eso, un token puede ser decodificable pero no necesariamente confiable.

En este proyecto, `decodeToken()` se utiliza para leer la información
del token, mientras que `verifyToken()` se utiliza para comprobar que el
token sea válido y confiable.

------------------------------------------------------------------------

## 2. ¿Por qué no conviene guardar la contraseña dentro del token?

No conviene guardar la contraseña dentro de un JWT porque el contenido
del token puede ser **decodificado y leído** por quien tenga acceso al
token. Aunque la firma impide modificar el contenido sin que la
modificación sea detectada, la firma **no cifra** los datos.

Si una contraseña estuviera dentro del token, existiría el riesgo de
exponer una información extremadamente sensible. Por eso, un JWT debe
contener únicamente los datos necesarios para identificar y autorizar al
usuario, por ejemplo:

-   `id`
-   `email`
-   `role`

La contraseña debe almacenarse de forma segura mediante un mecanismo de
hashing y nunca debe incluirse dentro del JWT.

------------------------------------------------------------------------

## 3. ¿Qué pasa si alguien modifica una parte del token?

Si alguien modifica una parte del JWT, la firma original deja de
coincidir con el contenido del token.

Cuando el servidor intenta verificar el token utilizando la clave
secreta correcta, detecta que la firma no es válida y rechaza el token.

Por ejemplo, si alguien modifica el `role` de `USER` a `ADMIN`, no puede
generar una firma válida para ese nuevo contenido sin conocer la clave
secreta. Por eso, en este proyecto un token modificado es rechazado por
`verifyToken()` y la ruta protegida devuelve un error de token inválido.

------------------------------------------------------------------------

## 4. ¿Para qué sirve la clave secreta?

La **clave secreta** se utiliza para firmar los JWT cuando son generados
y para comprobar su firma cuando son verificados.

En este proyecto se utiliza una clave secreta compartida entre la
generación y la validación del token. Con el algoritmo HS256, el
servidor utiliza esa clave para crear la firma del JWT.

Gracias a esta clave, el servidor puede comprobar que el token fue
firmado correctamente y que su contenido no fue alterado.

La clave secreta debe mantenerse privada y no debe incluirse en el
código fuente público ni compartirse con los usuarios.

------------------------------------------------------------------------

## 5. ¿Qué significa que un token esté expirado?

Un token está **expirado** cuando se ha superado la fecha y hora
indicada en su campo `exp` (`expiration time`).

En este trabajo, los tokens se generan con una duración de **1 hora**
(`expiresIn: "1h"`).

Una vez superado ese tiempo, el token deja de ser válido aunque su firma
sea correcta. Al verificarlo, el servidor debe rechazarlo porque ya no
puede utilizarse para autenticar al usuario.

La expiración es importante porque limita el tiempo durante el cual un
token robado o comprometido puede ser utilizado.

------------------------------------------------------------------------

## Conclusión

Los JWT permiten transportar información sobre un usuario de forma
firmada. En este proyecto:

-   `generateToken()` genera y firma el token.
-   `verifyToken()` comprueba su firma y su validez.
-   `decodeToken()` permite leer la información contenida en el token.
-   La expiración limita el tiempo de validez del token.
-   La clave secreta protege la integridad y autenticidad de la firma.
-   La contraseña no se almacena dentro del JWT.
-   Si el token es modificado, su firma deja de ser válida y el servidor
    lo rechaza.
