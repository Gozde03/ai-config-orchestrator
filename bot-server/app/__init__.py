from fastapi import FastAPI
from .api import router
from .middleware import register_middleware
from .errors import register_exception_handlers

def create_app() -> FastAPI:
    """
    Uygulama fabrikası: Tüm bileşenleri (routes, middleware, errors) 
    tek bir merkezden ayağa kaldırır.
    """
    app = FastAPI(title="Bot Service")

    # Senin yazdığın register fonksiyonlarını çağırıyoruz
    register_middleware(app)
    register_exception_handlers(app)

    # Route'ları bağla
    app.include_router(router)
    
    return app