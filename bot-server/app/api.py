from fastapi import APIRouter, Request
from .models import MessageRequest, MessageResponse
from .logic import process_configuration_update_jk # Ana logic fonksiyonu

router = APIRouter()

@router.post("/message", response_model=MessageResponse)
def message(payload: MessageRequest, request: Request):
    # Middleware tarafından oluşturulan request_id'yi alıyoruz
    request_id = getattr(request.state, "request_id", "unknown")
    
    # Orijinal 700 satırlık kodundaki ana akışı burada başlatıyoruz
    # Sonek kuralına (_jk) dikkat!
    return process_configuration_update_jk(payload.input, request_id)