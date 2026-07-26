"""
بوت المحاسبة — الملف الرئيسي (المنطق والمعالجات).

البنية العامة:
  • القوائم والتنقّل تعمل عبر الأزرار (CallbackQueryHandler → on_callback).
  • إدخال النصوص (مبلغ، اسم ...) يعمل عبر "تدفّق" محفوظ في
    context.user_data["flow"] = {"action": ..., "step": ..., "data": {...}}
    ويُعالَج في on_text.

لإضافة ميزة جديدة: أضف زراً في keyboards.py، ثم عالج الـ callback_data
في on_callback، وإن احتجت إدخالاً نصياً أضف خطواته في on_text.
"""

import logging

from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

import db
import keyboards as kb
import texts as t
from config import BOT_TOKEN, CURRENCY

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
log = logging.getLogger("accounting-bot")


# ==================================================================
#  أدوات مساعدة
# ==================================================================
def fmt(n) -> str:
    """تنسيق الأرقام: 100.0 → 100 و 25.5 → 25.5"""
    n = round(float(n), 2)
    return str(int(n)) if n == int(n) else str(n)


def esc(s) -> str:
    """إزالة رموز Markdown من نصوص المستخدم حتى لا تُفسد التنسيق."""
    if s is None:
        return ""
    for ch in ("_", "*", "`", "[", "]"):
        s = str(s).replace(ch, "")
    return s


def set_flow(context, action, step, **data):
    context.user_data["flow"] = {"action": action, "step": step, "data": data}


def clear_flow(context):
    context.user_data.pop("flow", None)


async def reply(update: Update, text, markup=None):
    """رد برسالة جديدة (يُستخدم أثناء تدفّق إدخال النصوص)."""
    await update.message.reply_text(
        text, reply_markup=markup, parse_mode=ParseMode.MARKDOWN
    )


async def edit(query, text, markup=None):
    """تعديل الرسالة الحالية (يُستخدم عند التنقّل بالأزرار)."""
    await query.edit_message_text(
        text, reply_markup=markup, parse_mode=ParseMode.MARKDOWN
    )


# ==================================================================
#  الأوامر
# ==================================================================
async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    db.ensure_user(user.id, user.full_name)
    clear_flow(context)
    await update.message.reply_text(
        t.WELCOME, reply_markup=kb.main_menu(), parse_mode=ParseMode.MARKDOWN
    )


async def cmd_cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    clear_flow(context)
    await update.message.reply_text(t.CANCELLED, reply_markup=kb.main_menu())


# ==================================================================
#  موجّه الأزرار (Callback Queries)
# ==================================================================
async def on_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    uid = query.from_user.id
    db.ensure_user(uid, query.from_user.full_name)
    data = query.data
    parts = data.split(":")
    head = parts[0]

    # --- القائمة الرئيسية ---
    if data == "menu":
        clear_flow(context)
        return await edit(query, t.MAIN_MENU_TITLE, kb.main_menu())

    # --- إضافة دخل / مصروف: نبدأ باختيار التصنيف ---
    if head == "tx":
        type_ = parts[1]  # income / expense
        cats = db.get_categories(uid, type_)
        set_flow(context, "tx", "category", type=type_)
        return await edit(query, t.CHOOSE_CATEGORY, kb.categories_choice(cats, "pickcat"))

    if head == "pickcat":
        cat_id = int(parts[1]) or None
        flow = context.user_data.get("flow")
        if not flow or flow["action"] != "tx":
            return await edit(query, t.MAIN_MENU_TITLE, kb.main_menu())
        flow["data"]["category_id"] = cat_id
        flow["step"] = "amount"
        return await edit(query, t.ASK_AMOUNT)

    # --- الرصيد ---
    if data == "balance":
        income, expense = db.get_totals(uid, "all")
        msg = t.BALANCE.format(
            income=fmt(income), expense=fmt(expense),
            balance=fmt(income - expense), cur=CURRENCY,
        )
        return await edit(query, msg, kb.back_button("menu"))

    # --- التقارير ---
    if data == "reports":
        return await edit(query, "📈 اختر التقرير:", kb.reports_menu())

    if head == "rep":
        return await handle_report(query, uid, parts)

    # --- التصنيفات ---
    if data == "cats":
        clear_flow(context)
        return await edit(query, t.CATEGORIES_TITLE, kb.cats_menu())

    if head == "cats":
        return await handle_categories(query, context, uid, parts)

    # --- المسوّقون ---
    if data == "mkt":
        clear_flow(context)
        return await edit(query, t.MARKETERS_TITLE, kb.marketers_menu())

    if head == "mkt":
        return await handle_marketers(query, context, uid, parts)

    # --- المخزن ---
    if data == "inv":
        clear_flow(context)
        return await edit(query, t.INVENTORY_TITLE, kb.inventory_menu())

    if head == "inv":
        return await handle_inventory(query, context, uid, parts)


# ==================================================================
#  التقارير
# ==================================================================
PERIOD_NAMES = {"today": t.PERIOD_TODAY, "month": t.PERIOD_MONTH, "all": t.PERIOD_ALL}


async def handle_report(query, uid, parts):
    # rep:cat:income | rep:cat:expense  → تقرير حسب التصنيف
    if parts[1] == "cat":
        type_ = parts[2]
        rows = db.get_totals_by_category(uid, type_, "all")
        title = t.REPORT_BY_CAT_HEADER.format(period=t.PERIOD_ALL)
        if not rows:
            body = t.REPORT_EMPTY
        else:
            body = "\n".join(
                t.REPORT_CAT_LINE.format(name=esc(r["name"]), total=fmt(r["total"]), cur=CURRENCY)
                for r in rows
            )
        return await edit(query, title + "\n" + body, kb.back_button("reports"))

    # rep:today | rep:month | rep:all
    period = parts[1]
    income, expense = db.get_totals(uid, period)
    header = t.REPORT_HEADER.format(period=PERIOD_NAMES.get(period, ""))
    if income == 0 and expense == 0:
        body = t.REPORT_EMPTY
    else:
        body = "\n".join([
            t.REPORT_LINE_INCOME.format(income=fmt(income), cur=CURRENCY),
            t.REPORT_LINE_EXPENSE.format(expense=fmt(expense), cur=CURRENCY),
            t.REPORT_LINE_NET.format(net=fmt(income - expense), cur=CURRENCY),
        ])
    return await edit(query, header + "\n" + body, kb.back_button("reports"))


# ==================================================================
#  التصنيفات
# ==================================================================
async def handle_categories(query, context, uid, parts):
    sub = parts[1]

    if sub == "list":  # cats:list:income|expense
        type_ = parts[2]
        cats = db.get_categories(uid, type_)
        items = "\n".join(f"• {esc(c['name'])}" for c in cats) or t.CAT_NONE
        tmpl = t.CAT_LIST_INCOME if type_ == "income" else t.CAT_LIST_EXPENSE
        return await edit(query, tmpl.format(items=items), kb.cats_list(cats, type_))

    if sub == "add":  # cats:add → اختيار النوع
        return await edit(query, "اختر نوع التصنيف الجديد:", kb.cats_add_type())

    if sub == "addtype":  # cats:addtype:income|expense → طلب الاسم
        type_ = parts[2]
        set_flow(context, "cat_add", "name", type=type_)
        return await edit(query, t.CAT_ASK_NAME)

    if sub == "del":  # cats:del:<id>
        cat_id = int(parts[2])
        db.delete_category(uid, cat_id)
        return await edit(query, t.CAT_DELETED, kb.back_button("cats"))


# ==================================================================
#  المسوّقون
# ==================================================================
async def handle_marketers(query, context, uid, parts):
    sub = parts[1]

    if sub == "list":
        marketers = db.get_marketers(uid)
        if not marketers:
            return await edit(query, t.MARKETER_NONE, kb.back_button("mkt"))
        lines = [t.MARKETER_LIST_TITLE]
        for m in marketers:
            sales = db.get_marketer_sales(uid, m["id"])
            due = sales * (m["commission"] / 100.0)
            lines.append(t.MARKETER_LINE.format(
                name=esc(m["name"]), commission=fmt(m["commission"]),
                sales=fmt(sales), due=fmt(due), cur=CURRENCY,
            ))
        return await edit(query, "\n".join(lines), kb.marketers_list_actions(marketers))

    if sub == "add":
        set_flow(context, "mkt_add", "name")
        return await edit(query, t.MARKETER_ASK_NAME)

    if sub == "sale":
        marketers = db.get_marketers(uid)
        if not marketers:
            return await edit(query, t.MARKETER_NONE, kb.back_button("mkt"))
        set_flow(context, "mkt_sale", "pick")
        return await edit(query, t.MARKETER_CHOOSE_FOR_SALE, kb.marketers_pick(marketers, "mkt:pick"))

    if sub == "pick":  # mkt:pick:<id> → اختيار المسوّق للمبيعة
        marketer_id = int(parts[2])
        flow = context.user_data.get("flow")
        if not flow or flow["action"] != "mkt_sale":
            return await edit(query, t.MARKETERS_TITLE, kb.marketers_menu())
        flow["data"]["marketer_id"] = marketer_id
        flow["step"] = "amount"
        return await edit(query, t.ASK_AMOUNT)

    if sub == "del":  # mkt:del:<id>
        db.delete_marketer(uid, int(parts[2]))
        return await edit(query, t.MARKETER_DELETED, kb.back_button("mkt"))


# ==================================================================
#  المخزن
# ==================================================================
async def handle_inventory(query, context, uid, parts):
    sub = parts[1]

    if sub == "list":
        products = db.get_products(uid)
        if not products:
            return await edit(query, t.PRODUCT_NONE, kb.back_button("inv"))
        lines = [t.INVENTORY_LIST_TITLE]
        for p in products:
            lines.append(t.PRODUCT_LINE.format(
                name=esc(p["name"]), qty=p["quantity"],
                cost=fmt(p["cost"]), price=fmt(p["price"]), cur=CURRENCY,
            ))
        return await edit(query, "\n".join(lines), kb.products_list_actions(products))

    if sub == "add":
        set_flow(context, "prod_add", "name")
        return await edit(query, t.PRODUCT_ASK_NAME)

    if sub == "sell":
        products = db.get_products(uid)
        if not products:
            return await edit(query, t.PRODUCT_NONE, kb.back_button("inv"))
        set_flow(context, "prod_sell", "pick")
        return await edit(query, t.PRODUCT_CHOOSE_FOR_SALE, kb.products_pick(products, "inv:pick"))

    if sub == "pick":  # inv:pick:<id>
        product_id = int(parts[2])
        product = db.get_product(uid, product_id)
        if not product:
            return await edit(query, t.PRODUCT_NONE, kb.back_button("inv"))
        flow = context.user_data.get("flow")
        if not flow or flow["action"] != "prod_sell":
            return await edit(query, t.INVENTORY_TITLE, kb.inventory_menu())
        flow["data"]["product_id"] = product_id
        flow["step"] = "qty"
        return await edit(query, t.PRODUCT_ASK_SELL_QTY.format(
            name=esc(product["name"]), qty=product["quantity"]))

    if sub == "low":  # المنتجات الناقصة (≤ 5)
        products = [p for p in db.get_products(uid) if p["quantity"] <= 5]
        if not products:
            return await edit(query, "✅ لا توجد منتجات ناقصة.", kb.back_button("inv"))
        items = "\n".join(f"• {esc(p['name'])} — {p['quantity']}" for p in products)
        return await edit(query, t.PRODUCT_LOW_STOCK.format(items=items), kb.back_button("inv"))

    if sub == "del":  # inv:del:<id>
        db.delete_product(uid, int(parts[2]))
        return await edit(query, t.PRODUCT_DELETED, kb.back_button("inv"))


# ==================================================================
#  موجّه النصوص (خطوات إدخال البيانات)
# ==================================================================
async def on_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    flow = context.user_data.get("flow")
    if not flow:
        return await update.message.reply_text(t.UNKNOWN, reply_markup=kb.main_menu())

    action = flow["action"]
    uid = update.effective_user.id
    text = update.message.text.strip()

    handlers = {
        "tx": flow_tx,
        "cat_add": flow_cat_add,
        "mkt_add": flow_mkt_add,
        "mkt_sale": flow_mkt_sale,
        "prod_add": flow_prod_add,
        "prod_sell": flow_prod_sell,
    }
    handler = handlers.get(action)
    if handler:
        return await handler(update, context, uid, flow, text)
    clear_flow(context)
    return await update.message.reply_text(t.UNKNOWN, reply_markup=kb.main_menu())


def parse_amount(text):
    """تحويل النص إلى رقم موجب، أو None إن كان غير صالح."""
    try:
        val = float(text.replace(",", "."))
        return val if val > 0 else None
    except ValueError:
        return None


# --- تدفّق: دخل/مصروف ---
async def flow_tx(update, context, uid, flow, text):
    step = flow["step"]
    if step == "amount":
        amount = parse_amount(text)
        if amount is None:
            return await reply(update, t.BAD_AMOUNT)
        flow["data"]["amount"] = amount
        flow["step"] = "note"
        return await reply(update, t.ASK_NOTE)

    if step == "note":
        note = None if text == "-" else text
        d = flow["data"]
        db.add_transaction(uid, d["type"], d["amount"], d.get("category_id"), note)
        cat_name = db.get_category_name(uid, d.get("category_id"))
        tmpl = t.INCOME_ADDED if d["type"] == "income" else t.EXPENSE_ADDED
        clear_flow(context)
        return await reply(update, tmpl.format(
            amount=fmt(d["amount"]), cur=CURRENCY,
            cat=esc(cat_name), note=esc(note) or "—",
        ), kb.main_menu())


# --- تدفّق: إضافة تصنيف ---
async def flow_cat_add(update, context, uid, flow, text):
    name = esc(text)
    if not name:
        return await reply(update, t.CAT_ASK_NAME)
    db.add_category(uid, name, flow["data"]["type"])
    clear_flow(context)
    return await reply(update, t.CAT_ADDED.format(name=name), kb.cats_menu())


# --- تدفّق: إضافة مسوّق ---
async def flow_mkt_add(update, context, uid, flow, text):
    step = flow["step"]
    d = flow["data"]
    if step == "name":
        if not text:
            return await reply(update, t.MARKETER_ASK_NAME)
        d["name"] = text
        flow["step"] = "phone"
        return await reply(update, t.MARKETER_ASK_PHONE)
    if step == "phone":
        d["phone"] = None if text == "-" else text
        flow["step"] = "commission"
        return await reply(update, t.MARKETER_ASK_COMMISSION)
    if step == "commission":
        try:
            commission = float(text.replace(",", ".")) if text != "-" else 0
        except ValueError:
            return await reply(update, t.MARKETER_ASK_COMMISSION)
        db.add_marketer(uid, d["name"], d.get("phone"), commission)
        clear_flow(context)
        return await reply(update, t.MARKETER_ADDED.format(
            name=esc(d["name"]), commission=fmt(commission)), kb.marketers_menu())


# --- تدفّق: مبيعة مسوّق ---
async def flow_mkt_sale(update, context, uid, flow, text):
    step = flow["step"]
    if step == "amount":
        amount = parse_amount(text)
        if amount is None:
            return await reply(update, t.BAD_AMOUNT)
        flow["data"]["amount"] = amount
        flow["step"] = "note"
        return await reply(update, t.ASK_NOTE)
    if step == "note":
        note = None if text == "-" else text
        d = flow["data"]
        marketer = db.get_marketer(uid, d["marketer_id"])
        if not marketer:
            clear_flow(context)
            return await reply(update, t.MARKETER_NONE, kb.marketers_menu())
        # تُسجَّل المبيعة كدخل مرتبط بالمسوّق.
        db.add_transaction(uid, "income", d["amount"], None,
                           note or f"مبيعة مسوّق: {marketer['name']}", marketer["id"])
        due = d["amount"] * (marketer["commission"] / 100.0)
        clear_flow(context)
        return await reply(update, t.MARKETER_SALE_ADDED.format(
            name=esc(marketer["name"]), amount=fmt(d["amount"]),
            commission=fmt(marketer["commission"]), due=fmt(due), cur=CURRENCY,
        ), kb.marketers_menu())


# --- تدفّق: إضافة منتج ---
async def flow_prod_add(update, context, uid, flow, text):
    step = flow["step"]
    d = flow["data"]
    if step == "name":
        if not text:
            return await reply(update, t.PRODUCT_ASK_NAME)
        d["name"] = text
        flow["step"] = "qty"
        return await reply(update, t.PRODUCT_ASK_QTY)
    if step == "qty":
        try:
            qty = int(text)
            if qty < 0:
                raise ValueError
        except ValueError:
            return await reply(update, t.PRODUCT_ASK_QTY)
        d["qty"] = qty
        flow["step"] = "cost"
        return await reply(update, t.PRODUCT_ASK_COST)
    if step == "cost":
        cost = parse_amount(text) if text != "0" else 0
        if cost is None:
            return await reply(update, t.PRODUCT_ASK_COST)
        d["cost"] = cost
        flow["step"] = "price"
        return await reply(update, t.PRODUCT_ASK_PRICE)
    if step == "price":
        price = parse_amount(text) if text != "0" else 0
        if price is None:
            return await reply(update, t.PRODUCT_ASK_PRICE)
        db.add_product(uid, d["name"], d["qty"], d["cost"], price)
        clear_flow(context)
        return await reply(update, t.PRODUCT_ADDED.format(
            name=esc(d["name"]), qty=d["qty"]), kb.inventory_menu())


# --- تدفّق: بيع منتج ---
async def flow_prod_sell(update, context, uid, flow, text):
    if flow["step"] != "qty":
        return
    product = db.get_product(uid, flow["data"]["product_id"])
    if not product:
        clear_flow(context)
        return await reply(update, t.PRODUCT_NONE, kb.inventory_menu())
    try:
        sold = int(text)
        if sold <= 0:
            raise ValueError
    except ValueError:
        return await reply(update, t.PRODUCT_ASK_SELL_QTY.format(
            name=esc(product["name"]), qty=product["quantity"]))
    if sold > product["quantity"]:
        return await reply(update, t.PRODUCT_NOT_ENOUGH.format(qty=product["quantity"]))

    total = sold * product["price"]
    profit = sold * (product["price"] - product["cost"])
    remaining = product["quantity"] - sold
    db.update_product_quantity(uid, product["id"], remaining)
    db.add_transaction(uid, "income", total, None, f"بيع {sold} × {product['name']}")
    clear_flow(context)
    return await reply(update, t.PRODUCT_SALE_DONE.format(
        sold=sold, name=esc(product["name"]), total=fmt(total),
        profit=fmt(profit), remaining=remaining, cur=CURRENCY,
    ), kb.inventory_menu())


# ==================================================================
#  التشغيل
# ==================================================================
def main():
    if not BOT_TOKEN:
        raise SystemExit(
            "⚠️ لم يتم ضبط توكن البوت. ضع التوكن في متغيّر البيئة BOT_TOKEN "
            "أو في ملف config.py قبل التشغيل."
        )
    db.init_db()
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("cancel", cmd_cancel))
    app.add_handler(CallbackQueryHandler(on_callback))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_text))

    log.info("✅ البوت يعمل الآن... (اضغط Ctrl+C للإيقاف)")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
