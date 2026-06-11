## Aplicación de chat

[![License: CC0-1.0](https://licensebuttons.net/l/zero/1.0/80x15.png)](http://creativecommons.org/publicdomain/zero/1.0/)

Sitio web donde los usuarios pueden enviar mensajes dentro de salas de chat; las salas se organizan por temas. Una vez iniciada la sesión, los usuarios pueden crear nuevos temas y salas; los temas creados pueden protegerse con contraseña.

Desarrollado en Python, usando [Flask](https://flask.palletsprojects.com/en/1.1.x/) y SQLite (o PostgreSQL en producción).

Puedes probar el sitio registrándote o usando el usuario administrador:

usuario: `Admin` contraseña: `1234`.

## Características

- La información se guarda en una base de datos
- Registro e inicio de sesión
- Los usuarios pueden crear temas y salas
- Los usuarios pueden enviar y eliminar sus mensajes
- Los temas pueden ser privados y protegidos por contraseña
- Usuario administrador con permisos especiales
- Protección básica contra inyecciones SQL, XSS y CSRF

## Tareas no implementadas

- Editar mensajes, salas, información de usuario y temas
- Validaciones avanzadas de entrada (expresiones regulares)
- Mostrar más información en la lista de temas/salas
- Páginas separadas de usuario/administrador
- Limitar número de temas y salas por usuario

## Arranque y comandos

Después de situarte en la carpeta del proyecto, los pasos principales son crear el entorno virtual y cargar dependencias.

Si `pip install -r requirements.txt` falla, instala los módulos manualmente con `pip install <modulo>`.

Los módulos usados están en `requirements.txt`.

### Archivo de entorno

Para ejecutar la aplicación localmente crea un archivo `.env` en la carpeta del proyecto con al menos las siguientes variables:

- `DATABASE_URL=sqlite:///chat.db` (o `postgresql://user:password@localhost:PORT/database-name` si usas PostgreSQL)
- `SECRET_KEY='una_clave_segura'`

### Linux & macOS

```bash
python3 -m venv venv
. venv/bin/activate
pip install -r requirements.txt
flask run --host=127.0.0.1 --port=5000
```

### Windows

```powershell
py -3 -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
flask run --host=127.0.0.1 --port=5000
```

### PostgreSQL

Si utilizas PostgreSQL, crea la base de datos y carga la estructura con:

```bash
psql -U usuario -d nombre_db < schema.sql
```

Para eliminar tablas usa:

```bash
psql -U usuario -d nombre_db < drop.sql
```
* `py -3 -m venv venv` - Creates local python 3 virtual envirnoment folder named 'venv'.

