from pathlib import Path
import json
import sqlite3
from xml.sax.saxutils import escape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image, KeepTogether, Flowable
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.utils import ImageReader

ROOT = Path(__file__).resolve().parents[2]
TMP = ROOT / 'tmp/pdfs'
OUT = ROOT / 'output/pdf/Reporte_sistema_papeleria.pdf'
pdfmetrics.registerFont(TTFont('Arial', 'C:/Windows/Fonts/arial.ttf'))
pdfmetrics.registerFont(TTFont('Arial-Bold', 'C:/Windows/Fonts/arialbd.ttf'))
pdfmetrics.registerFontFamily('Arial',normal='Arial',bold='Arial-Bold',italic='Arial',boldItalic='Arial-Bold')
NAVY = colors.HexColor('#14304A')
TEAL = colors.HexColor('#147C83')
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name='Body',fontName='Arial',fontSize=10.2,leading=15,spaceAfter=9,textColor=colors.HexColor('#263B49')))
styles.add(ParagraphStyle(name='TitleReport',fontName='Arial-Bold',fontSize=34,leading=40,textColor=NAVY,spaceAfter=18))
styles.add(ParagraphStyle(name='Section',fontName='Arial-Bold',fontSize=22,leading=27,spaceAfter=17,textColor=NAVY))
styles.add(ParagraphStyle(name='Sub',fontName='Arial-Bold',fontSize=12.3,leading=17,spaceBefore=9,spaceAfter=8,textColor=TEAL))
styles.add(ParagraphStyle(name='CaptionReport',fontName='Arial',fontSize=8.7,leading=12,spaceAfter=12,textColor=colors.HexColor('#4E6575')))
styles.add(ParagraphStyle(name='CodeReport',fontName='Courier',fontSize=8.5,leading=13,spaceAfter=10,backColor=colors.HexColor('#EEF3F6'),borderPadding=8))
styles.add(ParagraphStyle(name='CellReport',fontName='Arial',fontSize=8.7,leading=12))
story=[]
def p(text,style='Body'):
    story.append(Paragraph(text,styles[style]))
def title(text): p(text,'Section')
def sub(text): p(text,'Sub')
def code(text): p(escape(text).replace('\n','<br/>').replace(' ','&nbsp;'),'CodeReport')
def table(headers,rows,widths=None):
    data=[[Paragraph('<b>'+escape(str(x))+'</b>',styles['CellReport']) for x in headers]]
    data += [[Paragraph(escape(str(x)),styles['CellReport']) for x in row] for row in rows]
    t=Table(data,colWidths=widths or [491/len(headers)]*len(headers),repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#DFEBF1')),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7),('LINEBELOW',(0,0),(-1,0),1,TEAL),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F5F8FA')])]))
    story.extend([t,Spacer(1,12)])
def page(): story.append(PageBreak())
def shot(name,caption,height=306):
    f=TMP/(name+'.png')
    w,h=ImageReader(str(f)).getSize()
    scale=min(491/w,height/h)
    story.append(Image(str(f),width=w*scale,height=h*scale,hAlign='CENTER'))
    story.append(Spacer(1,7))
    p(caption,'CaptionReport')
def note(text):
    t=Table([[Paragraph(text,styles['Body'])]],colWidths=[491])
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),colors.HexColor('#EAF4F3')),('BOX',(0,0),(-1,-1),0.5,TEAL),('LEFTPADDING',(0,0),(-1,-1),12),('TOPPADDING',(0,0),(-1,-1),10),('BOTTOMPADDING',(0,0),(-1,-1),4)]))
    story.extend([t,Spacer(1,12)])

class FlowDiagram(Flowable):
    def __init__(self,labels):
        Flowable.__init__(self); self.labels=labels; self.width=491; self.height=len(labels)*46-6
    def draw(self):
        c=self.canv
        for i,label in enumerate(self.labels):
            y=self.height-i*46-34
            c.setFillColor(colors.HexColor('#EDF4F7')); c.setStrokeColor(TEAL)
            c.roundRect(30,y,431,32,6,fill=1,stroke=1)
            c.setFont('Arial-Bold',9.5); c.setFillColor(NAVY); c.drawCentredString(245.5,y+12,label)
            if i<len(self.labels)-1:
                c.setStrokeColor(TEAL); c.line(245.5,y,245.5,y-13)
                c.line(245.5,y-13,242,y-9); c.line(245.5,y-13,249,y-9)

# 1
story.append(Spacer(1,65))
p('SISTEMA DE PAPELERÍA','Sub')
p('Inventario<br/>y ventas','TitleReport')
p('Reporte de funcionamiento y documentación técnica','Sub')
p('Flujo de trabajo, arquitectura, modelo de datos, manual de uso y evidencias de ejecución.')
story.append(Spacer(1,25))
table(['Ficha del reporte','Detalle'],[
('Proyecto','papeleria_project'),('Fecha de elaboración','26 de noviembre de 2026'),('Tecnologías','Python, Django, Bootstrap, PostgreSQL y Docker'),('Versión examinada','Archivos locales disponibles al elaborar este reporte'),('Evidencia funcional','Capturas reales de ejecución local con una copia aislada de SQLite')],[140,351])
note('Las capturas documentan el código de la aplicación con datos de demostración. La configuración actual utiliza PostgreSQL en Docker. Para esta ejecución se sustituyó temporalmente la conexión por una copia de db.sqlite3, exclusivamente en el proceso de prueba.')
p('Documento preparado a partir del código fuente, las plantillas y comprobaciones ejecutadas. Las credenciales se omiten de los ejemplos.','CaptionReport')
page()
# 2
title('Contenido y alcance')
table(['Página','Contenido'],[(2,'Alcance y metodología'),(3,'Propósito, objetivos y funciones'),(4,'Arquitectura y recorrido de una petición'),(5,'Flujo operativo completo'),(6,'Modelo de datos y relaciones'),(7,'Diccionario de datos'),(8,'Evidencia del inventario y del alta'),(9,'Evidencia de edición y venta'),(10,'Resultado de la venta e historial'),(11,'Validación y eliminación'),(12,'Administración y acceso'),(13,'HTTP, formularios y respuestas'),(14,'Consultas y persistencia mediante ORM'),(15,'Mapa del código fuente'),(16,'Instalación y configuración Docker'),(17,'Verificaciones y resultados'),(18,'Limitaciones y mejoras'),(19,'Conclusiones, glosario y fuentes')],[55,436])
sub('Método de elaboración')
p('Se revisaron modelos, formularios, vistas, rutas, plantillas, configuración, migraciones y archivos Docker. Se recorrieron las pantallas con un navegador y se ejecutó un caso de alta, edición, venta, rechazo por stock y eliminación sobre una base de datos aislada.')
p('La base SQLite incluida contiene 5 categorías, 7 productos, 143 unidades y 6 ventas por 10 piezas y $385.00 al inicio de la demostración. Estos valores pertenecen al archivo local y no prueban el estado de PostgreSQL.')
p('Los archivos del proyecto son la fuente técnica principal. Los ejemplos monetarios conservan el símbolo $ usado por la interfaz, cuya moneda no está configurada explícitamente.')
page()
# 3
title('Propósito y funciones')
p('El sistema concentra el catálogo de artículos de una papelería y registra las salidas de inventario que producen sus ventas. Su objetivo es mantener visibles las existencias y conservar un historial de importes cobrados.')
sub('Objetivos específicos')
for text in ['Registrar productos con categoría, código de barras, precios y stock.', 'Actualizar y eliminar artículos mediante formularios.', 'Descontar automáticamente las unidades al registrar una venta.', 'Rechazar una venta cuando su cantidad supera las existencias disponibles.', 'Mostrar las ventas ordenadas por fecha y sumar piezas e ingresos.']:
    p('• '+text)
table(['Módulo','Operaciones disponibles'],[('Inventario','Listar, agregar, editar y eliminar productos; aviso visual con stock menor a 5.'),('Ventas','Seleccionar un producto, indicar cantidad, calcular el importe y guardar la venta.'),('Historial','Consultar fecha, producto, unidades e importe; obtener sumas globales.'),('Administrador','Gestionar categorías y productos mediante el panel de Django.')],[110,381])
sub('Perfil de uso')
p('Un encargado de papelería puede operar el inventario y cobrar productos. Las categorías se mantienen desde el administrador. En el código actual, las pantallas operativas carecen de una comprobación de inicio de sesión o de permisos por función.')
note('Cada registro de Venta corresponde a un producto. El texto “tickets” del historial cuenta registros individuales. El código no agrupa varios productos en una misma compra ni registra pagos, cambios o comprobantes fiscales.')
page()
# 4
title('Arquitectura de la aplicación')
p('Django organiza este proyecto mediante modelos, vistas y plantillas. El navegador presenta la interfaz, las vistas coordinan las operaciones y el ORM convierte las consultas Python en instrucciones para la base de datos.')
story.append(FlowDiagram(['Navegador envía una petición HTTP', 'config/urls.py y urls.py local eligen la vista', 'views.py recibe request y decide la operación', 'forms.py valida y models.py accede a los datos', 'La base devuelve o guarda registros', 'La plantilla genera HTML y Django responde']))
story.append(Spacer(1,13))
table(['Componente','Responsabilidad'],[('Cliente','Envía GET o POST; muestra el HTML y los estilos Bootstrap.'),('Django','Resuelve rutas, valida formularios, aplica reglas y genera respuestas.'),('Base de datos','Guarda categorías, productos, ventas y tablas internas de Django.'),('Docker Compose','Declara un servicio web y uno PostgreSQL con almacenamiento persistente.')],[110,381])
p('La conexión configurada hoy usa el motor django.db.backends.postgresql y el host db, nombre del servicio dentro de la red de Compose. Las capturas de este reporte usaron la conexión SQLite temporal descrita en el alcance.','CaptionReport')
page()
# 5
title('Flujo operativo completo')
story.append(FlowDiagram(['Crear categorías desde /admin/', 'Registrar productos y existencias iniciales', 'Consultar inventario y corregir datos cuando corresponda', 'Elegir producto y cantidad para la venta', 'Validar formulario y comparar cantidad con stock', 'Calcular importe y restar unidades', 'Guardar producto y venta; volver al inventario', 'Consultar historial y totales consolidados']))
story.append(Spacer(1,14))
sub('Decisiones que cambian el recorrido')
p('Si el formulario contiene datos inválidos, vuelve a mostrarse con sus errores. Si la cantidad supera el stock, la vista agrega un error al campo cantidad y omite el guardado. Si el identificador de un producto no existe, editar y eliminar responden con 404.')
p('Al eliminar, una petición GET abre la confirmación. El borrado se ejecuta cuando se envía el formulario POST. Tras una operación válida, Django redirige al inventario y el navegador consulta de nuevo la lista.')
page()
# 6
title('Modelo de datos')
story.append(FlowDiagram(['Categoria: id, nombre, descripcion', 'Una categoría puede agrupar muchos productos', 'Producto: código, nombre, precios, stock y fecha', 'Un producto puede aparecer en muchas ventas', 'Venta: producto, cantidad, total y fecha']))
story.append(Spacer(1,15))
table(['Relación','Regla de eliminación'],[('Producto → Categoria','SET_NULL. Al borrar la categoría, los productos permanecen con la referencia vacía.'),('Venta → Producto','SET_NULL. Al borrar el producto, se conservan cantidad, importe y fecha de sus ventas.')],[145,346])
sub('Identificación y conservación del historial')
p('Django agrega una clave primaria id a cada modelo. Las relaciones se almacenan como categoria_id y producto_id. El formulario de productos exige categoría y el de ventas exige producto, aunque las relaciones admiten NULL en la base para conservar registros tras una eliminación.')
p('Venta guarda su total calculado. El nombre se consulta a través del producto relacionado. Cambiar el nombre del producto afecta lo mostrado en ventas anteriores; eliminarlo deja la celda del nombre vacía en la plantilla actual.')
page()
# 7
title('Diccionario de datos')
table(['Entidad / campo','Tipo y comportamiento'],[
('Categoria.id','BigAutoField, clave primaria automática.'),('Categoria.nombre','Texto de hasta 100 caracteres, único.'),('Categoria.descripcion','Texto largo opcional, admite NULL.'),('Producto.id','BigAutoField, clave primaria automática.'),('Producto.codigo_barras','Texto de hasta 50 caracteres, único y opcional.'),('Producto.nombre','Texto de hasta 200 caracteres.'),('Producto.categoria','Clave foránea a Categoria, admite NULL al eliminarla.'),('Producto.precio_compra','Decimal de 10 dígitos totales y 2 decimales.'),('Producto.precio_venta','Decimal de 10 dígitos totales y 2 decimales.'),('Producto.stock','Entero, valor inicial 0.'),('Producto.fecha_agregado','Fecha y hora automáticas al crear.'),('Venta.id','BigAutoField, clave primaria automática.'),('Venta.producto','Clave foránea a Producto, admite NULL al eliminarlo.'),('Venta.cantidad','Entero, valor inicial 1.'),('Venta.total','Decimal de 10 dígitos totales y 2 decimales, valor inicial 0.'),('Venta.fecha_venta','Fecha y hora automáticas al crear.')],[175,316])
p('La base utiliza nombres como inventario_producto y ventas_venta. Las migraciones 0001_initial definen estas estructuras. Los valores predeterminados establecen el valor inicial y no imponen un mínimo a cantidades o precios.','CaptionReport')
page()
# 8
title('Inventario y alta de productos')
shot('01_inventario','Figura 1. Inventario inicial de la copia SQLite. Cada fila presenta código, nombre, categoría, precio, stock y acciones.',235)
shot('02_alta','Figura 2. Alta preparada desde el formulario real. El producto de demostración comienza con 12 piezas, costo de $20.00 y precio de $35.00.',235)
p('El botón de envío produce POST /inventario/agregar/. ProductoForm valida los campos y form.save() crea el registro. La respuesta redirige al inventario. El formulario también verifica el formato decimal y la unicidad del código de barras.')
page()
# 9
title('Edición y preparación de la venta')
shot('03_edicion','Figura 3. Edición del mismo producto. El precio cambia a $40.00 mediante ProductoForm con instance=producto.',235)
shot('04_venta','Figura 4. Registro de venta con el producto recién creado y una cantidad de 3 unidades.',235)
p('El identificador de la URL permite recuperar el producto al editar. La venta usa su precio actualizado. Al confirmar, la vista debe obtener $40.00 × 3 = $120.00 y dejar 12 - 3 = 9 piezas.')
page()
# 10
title('Resultado e historial de ventas')
shot('05_stock','Figura 5. Inventario después de guardar la venta. El producto de demostración aparece con 9 unidades disponibles.',235)
shot('06_historial','Figura 6. Historial después de la venta de $120.00. La copia pasa de $385.00 a $505.00, de 10 a 13 piezas y de 6 a 7 ventas.',235)
p('La vista suma el total y la cantidad de todas las filas. El total guardado en cada venta permanece aunque más tarde cambie el precio de venta del catálogo. La fecha visible utiliza el formato día/mes/año y hora/minuto.')
page()
# 11
title('Validación y eliminación')
shot('07_error','Figura 7. Intento de vender 999 unidades cuando quedan 9. La vista muestra el mensaje de stock insuficiente.',235)
shot('08_eliminar','Figura 8. Confirmación previa a eliminar el producto de demostración. El borrado requiere enviar el formulario POST.',235)
p('El intento superior al stock conserva las existencias y la cantidad de ventas. Después de capturar la confirmación se ejecutó el borrado en la copia y se comprobó que el producto dejó de aparecer en el inventario.')
page()
# 12
title('Administración y acceso')
shot('09_admin','Figura 9. Acceso real al administrador de Django. La captura documenta la pantalla de inicio de sesión; no se efectuó una sesión administrativa.',320)
sub('Qué permite el administrador')
p('inventario/admin.py registra Categoria y Producto. Con una cuenta autorizada es posible crear categorías y mantener productos desde /admin/. ventas/admin.py conserva únicamente la estructura inicial y no registra Venta.')
sub('Creación de una cuenta administrativa')
code('docker compose exec web python manage.py createsuperuser')
p('El comando solicita un usuario y una contraseña. Conviene que el encargado cree sus propios datos de acceso. La documentación entregada omite los valores sensibles presentes en los archivos de origen.')
note('Las vistas de inventario y ventas no incluyen decoradores o comprobaciones de autorización. La presencia de AuthenticationMiddleware identifica al usuario cuando hay sesión, pero por sí sola no exige iniciar sesión para usar esas vistas.')
page()
# 13
title('HTTP y recorrido de formularios')
p('HTTP es el intercambio de mensajes entre navegador y servidor. GET solicita una página. Los formularios de esta aplicación envían POST con los datos escritos. Django convierte el mensaje en request y coloca los datos del formulario en request.POST.')
code('GET /inventario/ HTTP/1.1\nHost: 127.0.0.1:8000')
p('El servidor consulta productos, rellena lista.html y responde con HTML y estado 200. Los estilos Bootstrap se descargan desde cdn.jsdelivr.net.')
code('POST /ventas/registrar/ HTTP/1.1\nContent-Type: application/x-www-form-urlencoded\n\nproducto=8&cantidad=3&csrfmiddlewaretoken=...')
p('Este ejemplo usa un identificador ilustrativo. El navegador envía el ID del producto y la cantidad. VentaForm verifica y transforma los datos. El token CSRF acompaña el envío y el middleware lo comprueba.')
table(['Respuesta','Uso en la aplicación'],[('200','Página mostrada; también se usa al mostrar errores del formulario.'),('302','Redirección tras guardar o eliminar. El navegador sigue con GET al inventario.'),('403','Rechazo de una petición, por ejemplo por fallo de CSRF.'),('404','Ruta o identificador de producto inexistente.'),('500','Error inesperado del servidor.')],[80,411])
p('La secuencia observada en una venta válida fue POST /ventas/registrar/ → 302 → GET /inventario/ → 200. Un intento con stock insuficiente terminó con una respuesta 200 que incluía el mensaje de error.')
page()
# 14
title('Acceso a la base mediante ORM')
p('El ORM de Django relaciona modelos Python con tablas y construye SQL parametrizado. Un QuerySet representa una consulta y obtiene sus resultados cuando el código necesita evaluarlos, por ejemplo al recorrer productos en una plantilla.')
table(['Código Python','Efecto en los datos'],[('Producto.objects.all()','Consulta los productos mediante SELECT.'),('get_object_or_404(Producto, id=...)','Busca por clave primaria y devuelve 404 si no encuentra la fila.'),('form.save() al agregar','Crea un producto mediante INSERT.'),('form.save() con instance','Actualiza el producto indicado mediante UPDATE.'),('producto.delete()','Elimina la fila y aplica las reglas de las relaciones.'),('ventas.aggregate(Sum(...))','Calcula sumas de columnas desde la base de datos.')],[225,266])
sub('Secuencia real de la venta')
code('venta = form.save(commit=False)\nproducto = venta.producto\nif producto.stock >= venta.cantidad:\n    venta.total = producto.precio_venta * venta.cantidad\n    producto.stock -= venta.cantidad\n    producto.save()\n    venta.save()')
p('commit=False prepara la venta en memoria. Las dos llamadas save() persisten los cambios. La implementación actual usa dos guardados independientes. Una transacción y una estrategia de actualización segura del stock permitirían conservar consistencia ante fallos o ventas concurrentes.')
page()
# 15
title('Mapa del código fuente')
table(['Archivo o carpeta','Responsabilidad'],[('manage.py','Recibe comandos como runserver, migrate y test.'),('config/settings.py','Aplicaciones, middleware, plantillas, PostgreSQL, idioma y zona horaria.'),('config/urls.py','Enruta /admin/, /inventario/ y /ventas/.'),('config/wsgi.py y asgi.py','Puntos de entrada para servidores compatibles.'),('inventario/models.py','Categoria y Producto, campos y representación textual.'),('inventario/forms.py','ProductoForm con los campos editables del catálogo.'),('inventario/views.py','Lista, alta, edición y eliminación.'),('inventario/urls.py','Conecta las operaciones con sus vistas.'),('inventario/templates/','Base visual, lista y formularios.'),('ventas/models.py y forms.py','Venta y formulario de producto/cantidad.'),('ventas/views.py y urls.py','Registro, stock, historial y rutas.'),('ventas/templates/','Formulario de venta e historial con totales.'),('apps.py, admin.py y __init__.py','Configuración de módulos, registros del administrador y paquetes.'),('migrations/ y tests.py','Historial del esquema y archivos preparados para pruebas.'),('Dockerfile y docker-compose.yml','Construcción de Python y servicios web/db.'),('requirements.txt y README.md','Dependencias declaradas y guía de instalación.')],[190,301])
p('base.html centraliza la barra de navegación y Bootstrap. Las demás pantallas usan extends y reemplazan los bloques title y content. {{ variable }} imprime datos y {% for %}, {% if %} y {% url %} generan contenido dinámico.','CaptionReport')
page()
# 16
title('Instalación y configuración actual')
p('El despliegue previsto utiliza Docker Compose. Requiere Docker y Compose disponibles, puertos 8000 y 5432 libres, y acceso a las imágenes y dependencias durante la construcción.')
code('docker compose up --build')
table(['Servicio o archivo','Comportamiento declarado'],[('Dockerfile','Parte de python:3.11-slim; instala libpq-dev y gcc, copia requirements.txt, instala dependencias y copia el proyecto a /app.'),('db','Usa postgres:15, publica 5432 y guarda datos en el volumen postgres_data.'),('web','Construye la imagen local, monta el proyecto en /app y publica 8000.'),('Comando de web','Ejecuta makemigrations, migrate y runserver 0.0.0.0:8000.'),('requirements.txt','Declara Django>=5.0, psycopg2-binary>=2.9 y gunicorn>=21.2.')],[120,371])
code('http://127.0.0.1:8000/inventario/\nhttp://127.0.0.1:8000/ventas/historial/\nhttp://127.0.0.1:8000/admin/')
p('El host db de settings.py se resuelve en la red de Compose. Ejecutar manage.py directamente fuera de esa red requiere una conexión PostgreSQL accesible y los ajustes correspondientes. El archivo db.sqlite3 existe como dato local, pero settings.py selecciona PostgreSQL.')
note('El despliegue Docker no se ejecutó en esta revisión. depends_on expresa el orden de inicio y no verifica que PostgreSQL ya acepte conexiones. El comando usa el servidor de desarrollo; gunicorn está declarado como dependencia y no se invoca en Compose.')
page()
# 17
title('Verificaciones y resultados')
table(['Comprobación','Resultado observado'],[('Revisión de Django','check terminó sin incidencias en el entorno SQLite aislado.'),('Estado de modelos','makemigrations --check --dry-run no detectó cambios pendientes.'),('Pruebas existentes','El comando test encontró 0 casos automatizados.'),('Pantallas de inventario y ventas','Respondieron correctamente durante el recorrido del navegador.'),('Alta y edición','Se creó el producto y se actualizó su precio de $35.00 a $40.00.'),('Venta válida','Se descontaron 3 de 12 piezas y se guardó el importe $120.00.'),('Historial','La copia mostró 7 ventas, 13 piezas y $505.00.'),('Stock insuficiente','El formulario rechazó 999 piezas frente a 9 disponibles.'),('Eliminación','El producto de demostración dejó de aparecer tras confirmar.'),('Administrador','Se verificó la pantalla de acceso; gestión autenticada pendiente.'),('PostgreSQL y Docker','Sin contenedores activos al consultar. Ejecución sin validar.')],[145,346])
sub('Cómo reproducir el caso de demostración')
p('Crear un producto con código único, stock 12, costo 20 y precio 35. Editar el precio a 40. Registrar una venta de 3 unidades. Comprobar stock 9 e importe 120. Intentar vender 999 y verificar el error. Abrir la confirmación de eliminación y, en un entorno de prueba, confirmar el borrado.')
p('Las capturas corresponden a páginas generadas por las plantillas reales. El recorrido se ejecutó sobre la copia aislada. Las comprobaciones de aplicación no sustituyen pruebas de concurrencia ni validan el despliegue PostgreSQL.')
page()
# 18
title('Limitaciones y mejoras propuestas')
table(['Situación del código','Mejora vinculada'],[('Cantidad acepta cero o negativos','Exigir cantidad mayor o igual a 1 en formulario/modelo y protegerlo mediante restricciones de base.'),('Stock y precios admiten negativos','Definir límites coherentes y validarlos también en la base.'),('Guardados separados en una venta','Usar una transacción y una actualización del stock que gestione concurrencia.'),('Pantallas operativas abiertas','Exigir autenticación y permisos según las operaciones autorizadas.'),('Secretos en archivos y DEBUG activo','Usar variables de entorno y una configuración específica de despliegue.'),('Historial depende del producto actual','Conservar nombre/código y precio unitario de la operación si se requiere trazabilidad.'),('Dos funciones historial_ventas','Conservar una definición con agregados y retirar la duplicación.'),('Listados completos sin paginación','Añadir filtros/paginación y optimizar relaciones al crecer los datos.'),('README describe SQLite','Actualizar las instrucciones para reflejar PostgreSQL y Compose.'),('Arranque de PostgreSQL sin healthcheck','Comprobar disponibilidad antes de ejecutar las migraciones.'),('Dependencias con mínimos abiertos','Fijar versiones reproducibles y validar compatibilidad.'),('Cero pruebas automatizadas','Cubrir ventas válidas, mínimos, fallos y operaciones simultáneas.')],[205,286])
p('Estas propuestas describen trabajo futuro. La documentación y las capturas reflejan el comportamiento encontrado en el código revisado.','CaptionReport')
page()
# 19
title('Conclusiones y referencias')
p('El proyecto implementa un recorrido funcional desde el registro de productos hasta la consulta de ventas. La demostración verificó el alta, edición, cálculo del importe, descuento de existencias, rechazo de stock insuficiente y eliminación mediante sus pantallas.')
p('La separación entre rutas, vistas, formularios, modelos y plantillas facilita seguir cada operación y mantener el código. Para el uso con PostgreSQL, sigue pendiente ejecutar y verificar el despliegue declarado en Docker. Las validaciones mínimas, la autorización y la consistencia ante concurrencia requieren desarrollo adicional.')
sub('Glosario para la exposición')
table(['Término','Significado'],[('HTTP / GET / POST','Comunicación navegador-servidor; solicitud de páginas y envío de formularios.'),('Vista','Función que recibe request y produce una respuesta.'),('Modelo / ORM','Definición de datos y herramientas para consultarlos desde Python.'),('Plantilla','Archivo HTML que Django completa con datos.'),('Migración','Archivo que describe cambios en las tablas.'),('CSRF','Protección contra el envío de operaciones desde sitios ajenos.'),('Transacción','Grupo de operaciones que se confirman o revierten juntas.'),('Contenedor / volumen','Entorno de ejecución aislado y almacenamiento persistente de Docker.')],[135,356])
sub('Fuentes y evidencia')
p('Fuente primaria: carpeta local papeleria_project. Archivos revisados: config/, inventario/, ventas/, manage.py, README.md, requirements.txt, Dockerfile y docker-compose.yml. Evidencia visual: nueve capturas de navegador obtenidas durante el recorrido descrito. Fecha de revisión: 26 de noviembre de 2026.')
p('No se trasladaron al reporte las contraseñas ni la clave secreta del proyecto. La numeración de figuras identifica evidencia de ejecución y el contenido técnico se obtuvo del código disponible.','CaptionReport')

def footer(c,doc):
    c.setStrokeColor(colors.HexColor('#C9D9E2')); c.line(52,805,543,805)
    c.setFont('Arial',8); c.setFillColor(NAVY)
    c.drawString(52,817,'PAPELERÍA / DOCUMENTACIÓN DEL SISTEMA')
    c.setFont('Arial',8); c.drawString(52,28,'Reporte técnico y funcional · 26 noviembre 2026')
    c.drawRightString(543,28,str(doc.page))
doc=SimpleDocTemplate(str(OUT),pagesize=(595.28,841.89),rightMargin=52,leftMargin=52,topMargin=58,bottomMargin=47,title='Sistema de papelería - Reporte técnico y funcional',author='Documentación del proyecto papeleria_project')
doc.build(story,onFirstPage=footer,onLaterPages=footer)
print(OUT)
