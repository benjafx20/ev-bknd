from rest_framework.routers import DefaultRouter

from taller.views import (
    ClienteViewSet,
    CategoriaServicioViewSet,
    VehiculoViewSet,
    OrdenTrabajoViewSet,
)

router = DefaultRouter()
router.register('clientes', ClienteViewSet, basename='clientes')
router.register('categorias', CategoriaServicioViewSet, basename='categorias')
router.register('vehiculos', VehiculoViewSet, basename='vehiculos')
router.register('ordenes', OrdenTrabajoViewSet, basename='ordenes')

urlpatterns = router.urls
