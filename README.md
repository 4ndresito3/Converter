# Repositorio de consultas de datos para la ESPAC de forma avanzada para TFG

Este proyecto tiene como objetivo extraer los datos de las bbdd de todos los años de la ESPAC y permitir hacer consultas más complejas sobre los propios datos de lo que ofrece la propia página de la ESPAC. 

## Development
### Local
1. Se clona el repositorio 

```bash 
git clone https://github.com/4ndresito3/Converter.git
```

2. Se cambia a la rama necesaria para el desarrollo (develop o feature)

```bash 
git checkout develop
```

3. (Opcional) crear un directorio .venv para no ensuciar el S.O. con librerías de python y sus versiones

```bash 
### Crear el entorno virtual de python
python -m venv .venv

### Activarlo (depende del S.O.)
source .venv/bin/activate # Depende de la shell en linux
## En windows creo que sirve con ./.venv/bin/Activate.ps1

### Ya se podrían instalar librerías necesarias en un nuevo S.O.
# pip install <library>
### o instalar a traves del requirements.txt con
# pip install -r requirements.txt
```

## Estrategia con Git

### COMMITS
Se usara una estrategia de "tags": "mensaje" para los mensajes de los commits, donde las posibles tags son:
- Feat --- Usado para las features. Personalmente, lo uso para el inicio de la feature, pero se puede usar también al final o cómo se prefiera.
- Fix --- Usado para bugfixes.
- Refact --- Utilizado en refactorización de código, es decir, cuando se crea/modifica código pero no se crean funcionalidades ni se arreglan bugs.
- Docs --- Usado para la creación y/o edición de documentación.
- Chore --- Un poco un sink hole, ya que esta etiqueta se utiliza para describir tareas, aka, cambios en el código. Personalmente, la uso en desarrollo normal, después de las features.

### RAMAS 
Se tendrán las siguientes ramas para trabajar.
1. main --- Esta rama será la que contenga las versiones estables del proyecto.
2. hotfix --- Serán todas las ramas para fixes rápidos de la rama main.
3. release --- Esta rama será la rama intermedia antes de mandar a la rama main, únicamente para prueba (opcional)
4. develop --- Será la rama base para el desarrollo, donde convergerán todas las ramas de feature.
5. feature --- Serán todas las ramas que desarrollen una funcionalidad específica.

### DESCRIPCIÓN
1. La rama main se considera la rama estable, es decir, esa rama debería de estar libre de bugs en medida de lo posible.
2. Las ramas de hotfix son para arreglar bugs que se hayan puesto en la rama main que no pudieron ser probados previamente. Estas ramas se nombran de a modo hotfix/{{hotfix_description}}.
3. La rama release es como una pre-main en la que se suben las versiones "completas" para ser testeadas y posteriormente subidas a main.
4. La rama develop sirve como rama por defecto para desarrollo y es donde convergen todas las ramas de feature
5. Las ramas de feature son para desarrollar features concretas del estilo 'login' o 'seguridad'. Se nombran parecido a los hotfixes pero cambiando hotfix por feature, de la siguiente forma: feature/{{feature_description}}.

## Estrategia con Docker

Primeramente, deberemos estar dockerizando la aplicación desde el inicio, por lo que sería importante hacer seguimiento de las librerías instaladas con `pip freeze > requirements.txt` para poder instalarlas posteriormente en la imagen.

### IMAGENES
Queremos tener imágenes ligeras, por lo que habrá que optimizarlas. Hay varias estrategias, como coger las `versiones minimal, slim o alpine` de ciertas imágenes para reducir su peso, después se pueden usar `multi-stage` builds para obtener una imagen únicamente con el programa (si efectúa).
También queremos que sea fácil recrear las imágenes cuando cambiemos el código, por lo que se tendrá que optimizar para el creado de las imágenes aprovechando la caché de imágenes de docker al máximo. Esto se hace separando la instalación de las librerías del código p.e.
