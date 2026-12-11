# NutriCore

NutriCore es una aplicación de escritorio desarrollada en Python para gestionar el seguimiento nutricional de usuarios. Permite registrar perfiles, administrar alimentos, llevar el consumo diario, establecer objetivos nutricionales y generar reportes individuales y generales.

## Contenido

- [Roles y acceso al sistema](#roles-y-acceso-al-sistema)
- [Flujo general](#flujo-general)
- [Cómo agregar usuarios](#cómo-agregar-usuarios)
- [Uso de las funcionalidades](#uso-de-las-funcionalidades)
- [Reportes](#reportes)
- [Arquitectura del proyecto](#arquitectura-del-proyecto)
- [Bibliotecas utilizadas](#bibliotecas-utilizadas)
- [Ejecutar el proyecto](#ejecutar-el-proyecto)
- [Almacenamiento de datos](#almacenamiento-de-datos)

## Roles y acceso al sistema

### Administrador

La cuenta principal se crea automáticamente con las siguientes credenciales:

- Usuario o cédula: `admin`
- Contraseña: `admin`

El administrador puede consultar el resumen general, registrar, modificar y eliminar usuarios regulares, administrar el catálogo de alimentos y abrir los reportes individuales de cada usuario.

### Usuario regular

Cada usuario registrado entra con su número de cédula como usuario y como contraseña inicial. En el primer ingreso, el sistema solicita obligatoriamente crear una contraseña nueva.

Después del cambio, el usuario debe iniciar sesión con su cédula y la contraseña personal.

## Flujo general

1. La aplicación carga los archivos de datos existentes o crea los datos iniciales.
2. El usuario inicia sesión.
3. Si es administrador, accede al **Panel de Administración**.
4. Si es usuario regular, accede a la ventana principal de seguimiento.
5. El usuario registra o consulta su perfil, alimentos, consumo diario y objetivos.
6. El sistema calcula la tasa metabólica basal, el gasto energético y las metas de nutrientes.
7. Los datos pueden consultarse mediante reportes individuales.
8. Los cambios se guardan automáticamente en archivos binarios dentro de `datos/`.

## Cómo agregar usuarios

El registro de usuarios debe realizarse desde una sesión de administrador.

1. Ingrese con `admin` y contraseña `admin`.
2. En el **Panel de Administración**, presione **Registrar usuario**.
3. Complete el formulario:
   - Cédula.
   - Nombre completo.
   - Edad.
   - Sexo.
   - Peso en kilogramos.
   - Altura en centímetros.
   - Nivel de actividad.
   - Objetivo nutricional.
4. Presione **Guardar**.
5. Confirme el mensaje de registro exitoso.

La contraseña inicial se asigna automáticamente con el valor de la cédula. Cuando el usuario entre por primera vez, deberá ingresarla y luego establecer una contraseña personal diferente.

### Modificar o eliminar usuarios

- Seleccione una cuenta en la tabla del panel administrativo.
- Presione **Modificar usuario** para actualizar sus datos.
- Presione **Eliminar usuario** para eliminarla después de confirmar la acción.
- El administrador principal `admin` no puede eliminarse.
- Tampoco puede eliminarse el usuario que tiene la sesión activa.

## Uso de las funcionalidades

### Perfil del usuario

El perfil contiene datos necesarios para calcular el metabolismo y establecer metas:

- Cédula y nombre.
- Edad y sexo.
- Peso y altura.
- Nivel de actividad física.
- Objetivo nutricional.

El sistema utiliza esta información para calcular:

- Tasa metabólica basal.
- Gasto energético total.
- Meta diaria de calorías.
- Meta diaria de proteínas, carbohidratos y grasas.

### Catálogo de alimentos

Permite administrar alimentos naturales y procesados.

Para un alimento natural se registra:

- Código y nombre.
- Porción de referencia.
- Calorías y macronutrientes.
- Grupo alimenticio.
- Origen vegetal, animal o mineral.

Para un alimento procesado se registra:

- Código y nombre.
- Marca.
- Porción de referencia.
- Calorías y macronutrientes.
- Sodio.
- Azúcares añadidos.
- Sellos de advertencia.

El catálogo permite registrar, buscar, modificar y eliminar alimentos.

### Consumo diario

Desde **Consumo diario** el usuario puede:

1. Seleccionar la fecha.
2. Actualizar el peso registrado para ese día.
3. Elegir el momento de comida: desayuno, almuerzo, cena o merienda.
4. Seleccionar un alimento del catálogo.
5. Indicar la cantidad consumida en gramos.
6. Agregar el alimento al registro diario.

La aplicación calcula proporcionalmente las calorías, proteínas, carbohidratos y grasas. También permite modificar gramos, quitar alimentos o eliminar la jornada completa.

### Objetivos nutricionales

El usuario puede consultar y aplicar uno de estos objetivos:

- Pérdida de peso.
- Ganancia de masa.
- Mantenimiento.

Al aplicar un objetivo, el sistema recalcula las metas diarias. Además, puede evaluar una fecha registrada y mostrar si se cumplieron las metas o si existen observaciones como déficit, exceso calórico o bajo aporte proteico.

### Cambio de sesión

Desde **Archivo → Cerrar sesión / Cambiar usuario** o **Cambiar cuenta**, el usuario puede salir de la sesión activa y volver a la pantalla de inicio. La aplicación admite volver a iniciar sesión con otra cuenta sin finalizar el proceso completo.

## Reportes

Los reportes individuales se generan desde el menú **Reportes**.

### 1. Alimentos altos en calorías

Lista los alimentos cuyo aporte calórico base supera o iguala un umbral definido.

Permite filtrar por:

- Todos los alimentos.
- Alimentos naturales.
- Alimentos procesados.

Muestra código, nombre, tipo, porción, calorías y proteínas.

### 2. Días con incumplimiento nutricional

Muestra los registros diarios con cualquiera de estas situaciones:

- Proteína por debajo del mínimo configurado.
- Incumplimiento de la meta nutricional.

Incluye fecha, nutrientes del día y observaciones detectadas.

### 3. Consumo por momento de comida

Agrupa todo el historial y suma los nutrientes por:

- Desayuno.
- Almuerzo.
- Cena.
- Merienda.

Presenta calorías, proteínas, carbohidratos y grasas acumulados.

### 4. Promedio y acumulado por período

Calcula, dentro de un rango de fechas:

- Cantidad de días registrados.
- Promedio calórico diario.
- Calorías acumuladas.
- Proteínas, carbohidratos y grasas acumulados.

### 5. Comparativa meta contra ingesta real

Compara, fecha por fecha, la meta calórica con el consumo real.

Muestra:

- Fecha.
- Meta.
- Ingesta real.
- Porcentaje de cumplimiento.
- Estado cumplido o incumplido.
- Observaciones.

### 6. Ranking de alimentos

Ordena los alimentos más aportantes según el nutriente seleccionado:

- Calorías.
- Proteínas.
- Carbohidratos.
- Grasas.

Permite establecer el máximo de alimentos que se muestran.

### Reporte administrativo general

El panel administrativo presenta un resumen global con:

- Cantidad total de cuentas.
- Usuarios regulares y administradores.
- Distribución por sexo.
- Edad promedio.
- Distribución por objetivo nutricional.
- Total de alimentos naturales y procesados.
- Jornadas registradas.
- Promedio calórico global.
- Resumen por usuario con días registrados, días cumplidos, promedio calórico y último peso.

## Arquitectura del proyecto

El sistema aplica el patrón Modelo-Vista-Controlador (MVC):

- `modelo/`: entidades, cálculos nutricionales, persistencia y lógica de reportes.
- `vista/`: clases que presentan la información y enlazan los formularios.
- `ventanas/`: interfaces `.ui` y clases Python generadas para PyQt6.
- `controlador/`: coordina las acciones del usuario con el modelo.
- `datos/`: archivos persistidos de usuarios, alimentos y configuración.
- `imagenes/`: recursos gráficos utilizados por las ventanas.

## Bibliotecas utilizadas

- **Python 3.14:** lenguaje principal de la aplicación.
- **PyQt6:** creación de ventanas, diálogos, tablas y controles gráficos.
- **pathlib:** manejo de rutas absolutas dentro del proyecto.
- **pickle:** almacenamiento binario de personas, alimentos y configuración.
- **datetime:** representación y filtrado de fechas.
- **functools.reduce:** acumulación funcional de consumos y totales.
- **hashlib:** procesamiento de las contraseñas del usuario.
- **ABC y typing:** definición de contratos y tipado de clases y métodos.

Las librerías externas principales son **PyQt6** y el entorno de ejecución de **Python**.

## Ejecutar el proyecto

Ubique una terminal en la raíz del proyecto y ejecute:

```bash
python main.py
```

También puede iniciar el archivo [main.py](main.py) desde su entorno de Python.

Al ejecutar el sistema por primera vez, se crea automáticamente:

- La cuenta `admin`.
- Un catálogo inicial de alimentos.
- La carpeta `datos/` y sus archivos `.pkl`.

## Almacenamiento de datos

El sistema almacena la información en:

- `datos/personas.pkl`: usuarios y sus historiales.
- `datos/alimentos.pkl`: catálogo de alimentos.
- `datos/configuracion.pkl`: configuración general.

Los datos se guardan automáticamente al registrar, modificar o eliminar usuarios y alimentos, y al cambiar contraseñas o consumo diario.
