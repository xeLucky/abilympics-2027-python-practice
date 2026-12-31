"""Reference solution and entry point."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from _solution_support.fields import Field, integer, required
from _solution_support.runner import run


class Orders:
    key = "orders"
    title = "행사 기념품 주문·재고 관리"
    table = "customer_orders"
    fields = (
        Field("상품", lookup="SELECT JSON_ARRAY(id, CONCAT(name, ' · 재고 ', stock)) FROM products ORDER BY id", fixed=True),
        Field("주문자"),
        Field("주문 수량"),
    )
    headings = ("번호", "상품", "주문자", "주문 수량", "합계 (원)", "현재 재고")
    columns = ("product_id", "customer", "quantity")
    search_label = "주문자 또는 상품명"
    search_columns = ("o.customer", "p.name")
    filter_column = ""
    filter_options = ()
    row_sql = (
        "SELECT JSON_ARRAY(o.id, p.name, o.customer, o.quantity,"
        " o.quantity * o.unit_price, p.stock, o.product_id)"
        " FROM customer_orders AS o JOIN products AS p ON p.id = o.product_id"
    )
    order = "o.id DESC"
    value_positions = (6, 2, 3)
    display_positions = (0, 1, 2, 3, 4, 5)

    @staticmethod
    def validate(values):
        product, customer, quantity = (value.strip() for value in values)
        return (integer(product, "상품 번호", 1, 2147483647),
                required(customer, "주문자", 60), integer(quantity, "주문 수량", 1, 9999))


if __name__ == "__main__":
    run(Orders(), Path(__file__), seeds=(
        ('products', (('id', int), ('name', str), ('unit_price', int), ('stock', int))),
    ))
