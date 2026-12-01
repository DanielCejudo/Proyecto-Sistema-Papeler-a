from django.shortcuts import render, redirect
from .forms import VentaForm
from .models import Venta
from django.db.models import Sum
from django.contrib.auth.decorators import login_required

@login_required
def registrar_venta(request):
    if request.method == 'POST':
        form = VentaForm(request.POST)
        
        if form.is_valid():
            # 1. Pausamos el guardado para hacer cálculos
            venta = form.save(commit=False)
            
            # 2. Obtenemos el producto exacto que el cliente quiere llevarse
            producto = venta.producto
            
            # 3. Revisamos si tenemos suficientes en la bodega
            if producto.stock >= venta.cantidad:
                # Calculamos el precio total (precio de venta * cantidad)
                venta.total = producto.precio_venta * venta.cantidad
                
                # Restamos los artículos del inventario
                producto.stock -= venta.cantidad
                
                # Guardamos los cambios en la base de datos
                producto.save() # Guarda el nuevo stock
                venta.save()    # Guarda el ticket de venta
                
                # Regresamos a la lista de productos
                return redirect('lista_productos')
            else:
                # Si no hay suficientes, marcamos un error en el formulario
                form.add_error('cantidad', f'Error: Solo tienes {producto.stock} en stock.')
                
    else:
        form = VentaForm()
        
    return render(request, 'ventas/registrar.html', {'form': form})

@login_required
def historial_ventas(request):
    # Traemos todas las ventas, ordenadas de la más reciente a la más antigua
    ventas = Venta.objects.all().order_by('-fecha_venta')
    return render(request, 'ventas/historial.html', {'ventas': ventas})

@login_required
def historial_ventas(request):
    ventas = Venta.objects.all().order_by('-fecha_venta')
    
    # Realiza la suma directa a nivel de base de datos
    totales = ventas.aggregate(
        total_ingresos=Sum('total'),
        total_unidades=Sum('cantidad')
    )
    
    context = {
        'ventas': ventas,
        # Si no hay ventas registradas aún, Sum devuelve None; usamos "or 0" para evitar errores
        'total_ingresos': totales['total_ingresos'] or 0,
        'total_unidades': totales['total_unidades'] or 0,
    }
    return render(request, 'ventas/historial.html', context)