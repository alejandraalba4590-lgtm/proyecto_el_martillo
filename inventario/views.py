from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView

from .forms import ProductoForm, ClienteForm
from .models import Producto, Cliente

STOCK_MINIMO = 5

class ProductoListView(ListView):
    # Catálogo público: sin LoginRequiredMixin
    model = Producto
    context_object_name = 'productos'
    paginate_by = 6

    def get_queryset(self):
        queryset = super().get_queryset()
        query = self.request.GET.get('q', '').strip()
        if query:
            queryset = queryset.filter(
                Q(nombre__icontains=query) |
                Q(codigo_barras__icontains=query) |
                Q(categoria__nombre__icontains=query)
            )
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['query'] = self.request.GET.get('q', '').strip()
        return context

class ProductoCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = Producto
    form_class = ProductoForm
    success_url = reverse_lazy('producto_lista')
    success_message = "¡Producto %(nombre)s registrado correctamente!"

    def form_valid(self, form):
        response = super().form_valid(form)
        if self.object.stock <= STOCK_MINIMO:
            messages.warning(
                self.request,
                f"Atención: el stock de {self.object.nombre} está por agotarse ({self.object.stock})."
            )
        return response

class ProductoUpdateView(LoginRequiredMixin, UpdateView):
    model = Producto
    form_class = ProductoForm
    success_url = reverse_lazy('producto_lista')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.info(self.request, f"¡Precios/Stock de {self.object.nombre} actualizados!")
        if self.object.stock <= STOCK_MINIMO:
            messages.warning(
                self.request,
                f"Atención: el stock de {self.object.nombre} está por agotarse ({self.object.stock})."
            )
        return response

class ProductoDeleteView(LoginRequiredMixin, DeleteView):
    model = Producto
    success_url = reverse_lazy('producto_lista')

    def form_valid(self, form):
        nombre = self.object.nombre  
        response = super().form_valid(form)
        messages.warning(self.request, f"El producto {nombre} fue retirado del inventario.")
        return response

class ClienteListView(LoginRequiredMixin, ListView):
    model = Cliente
    context_object_name = 'clientes'

class ClienteCreateView(LoginRequiredMixin, CreateView):
    model = Cliente
    form_class = ClienteForm
    success_url = reverse_lazy('cliente_lista')

class ClienteUpdateView(LoginRequiredMixin, UpdateView):
    model = Cliente
    form_class = ClienteForm
    success_url = reverse_lazy('cliente_lista')

class ClienteDeleteView(LoginRequiredMixin, DeleteView):
    model = Cliente
    success_url = reverse_lazy('cliente_lista')