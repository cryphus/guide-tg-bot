# services/activation.py
import base64
from typing import Optional, Dict, Any
from models import User, Product, UserProduct

def _b64_decode_str(val: str) -> str:
    """Декод base64 с поддержкой urlsafe и автопаддингом (=)."""
    s = val.strip()
    # добавить недостающий паддинг
    s += "=" * (-len(s) % 4)
    try:
        data = base64.urlsafe_b64decode(s)  # корректно обрабатывает '-' и '_'
    except Exception:
        data = base64.b64decode(s)
    return data.decode("utf-8").strip()

class ActivationService:
    @staticmethod
    def decode_base64(val: str) -> str:
        return _b64_decode_str(val)

    @classmethod
    def activate_from_b64(cls, tg_id: int, b64_code: str,
                          username: Optional[str] = None,
                          first_name: Optional[str] = None,
                          last_name: Optional[str] = None,
                          make_active_always: bool = True) -> Dict[str, Any]:
        """
        1) декод base64 -> product_code
        2) upsert пользователя
        3) ensure продукта (если нет — СОЗДАЁМ, title = code)
        4) добавить связь user<->product (idempotent)
        5) сделать активным (по флагу или если первый)
        """
        try:
            code = cls.decode_base64(b64_code)
        except Exception:
            return {"ok": False, "error": "Некорректный base64-код."}

        # 2) upsert user
        user = User.get(tg_id) or User(tg_id=tg_id)
        user.username  = username or user.username
        user.first_name = first_name or user.first_name
        user.last_name  = last_name  or user.last_name
        user.save()

        # 3) ensure product — теперь АВТОСОЗДАНИЕ при отсутствии
        product = Product.ensure(code=code, title=code)

        # 4) привязка к пользователю (идемпотентно)
        UserProduct.add(user_id=tg_id, product_id=product.id)

        # 5) активный
        made_active = False
        if make_active_always or user.active_product_id is None:
            made_active = user.set_active_product(product.id)

        total = UserProduct.count_for_user(tg_id)
        return {
            "ok": True,
            "product_id": product.id,
            "product_code": product.code,
            "product_title": product.title,
            "made_active": bool(made_active),
            "total_user_products": total
        }
