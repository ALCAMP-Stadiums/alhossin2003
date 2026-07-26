"""
كل الأزرار (Inline Keyboards) في مكان واحد.

اصطلاح بيانات الأزرار (callback_data) يستخدم النقطتين ":" للفصل، مثال:
  "tx:income"      → إضافة دخل
  "cat:del:12"     → حذف التصنيف رقم 12
هكذا يسهل التوجيه في bot.py.
"""

from telegram import InlineKeyboardButton, InlineKeyboardMarkup


def main_menu():
    kb = [
        [
            InlineKeyboardButton("🟢 إضافة دخل", callback_data="tx:income"),
            InlineKeyboardButton("🔴 إضافة مصروف", callback_data="tx:expense"),
        ],
        [
            InlineKeyboardButton("💰 الرصيد", callback_data="balance"),
            InlineKeyboardButton("📈 التقارير", callback_data="reports"),
        ],
        [
            InlineKeyboardButton("🏷️ التصنيفات", callback_data="cats"),
            InlineKeyboardButton("🧑‍💼 المسوّقون", callback_data="mkt"),
        ],
        [
            InlineKeyboardButton("📦 المخزن", callback_data="inv"),
        ],
    ]
    return InlineKeyboardMarkup(kb)


def back_button(target="menu"):
    """زر رجوع وحيد. target هو الوجهة (افتراضياً القائمة الرئيسية)."""
    return InlineKeyboardMarkup(
        [[InlineKeyboardButton("⬅️ رجوع", callback_data=target)]]
    )


def categories_choice(categories, prefix):
    """
    أزرار لاختيار تصنيف عند تسجيل عملية.
    prefix مثل "pickcat" ويصبح callback_data = "pickcat:<id>".
    """
    rows = [
        [InlineKeyboardButton(cat["name"], callback_data=f"{prefix}:{cat['id']}")]
        for cat in categories
    ]
    rows.append([InlineKeyboardButton("بدون تصنيف", callback_data=f"{prefix}:0")])
    rows.append([InlineKeyboardButton("❌ إلغاء", callback_data="menu")])
    return InlineKeyboardMarkup(rows)


def cats_menu():
    kb = [
        [
            InlineKeyboardButton("🟢 تصنيفات الدخل", callback_data="cats:list:income"),
            InlineKeyboardButton("🔴 تصنيفات المصروف", callback_data="cats:list:expense"),
        ],
        [InlineKeyboardButton("➕ إضافة تصنيف", callback_data="cats:add")],
        [InlineKeyboardButton("⬅️ رجوع", callback_data="menu")],
    ]
    return InlineKeyboardMarkup(kb)


def cats_add_type():
    kb = [
        [
            InlineKeyboardButton("🟢 تصنيف دخل", callback_data="cats:addtype:income"),
            InlineKeyboardButton("🔴 تصنيف مصروف", callback_data="cats:addtype:expense"),
        ],
        [InlineKeyboardButton("⬅️ رجوع", callback_data="cats")],
    ]
    return InlineKeyboardMarkup(kb)


def cats_list(categories, type_):
    """قائمة التصنيفات مع زر حذف لكل واحد."""
    rows = [
        [
            InlineKeyboardButton(f"🗑️ {cat['name']}", callback_data=f"cats:del:{cat['id']}"),
        ]
        for cat in categories
    ]
    rows.append([InlineKeyboardButton("➕ إضافة", callback_data="cats:add")])
    rows.append([InlineKeyboardButton("⬅️ رجوع", callback_data="cats")])
    return InlineKeyboardMarkup(rows)


def reports_menu():
    kb = [
        [
            InlineKeyboardButton("📅 اليوم", callback_data="rep:today"),
            InlineKeyboardButton("🗓️ الشهر", callback_data="rep:month"),
            InlineKeyboardButton("♾️ الكل", callback_data="rep:all"),
        ],
        [
            InlineKeyboardButton("📊 حسب التصنيف (مصروف)", callback_data="rep:cat:expense"),
        ],
        [
            InlineKeyboardButton("📊 حسب التصنيف (دخل)", callback_data="rep:cat:income"),
        ],
        [InlineKeyboardButton("⬅️ رجوع", callback_data="menu")],
    ]
    return InlineKeyboardMarkup(kb)


def marketers_menu():
    kb = [
        [InlineKeyboardButton("📋 عرض المسوّقين", callback_data="mkt:list")],
        [InlineKeyboardButton("➕ إضافة مسوّق", callback_data="mkt:add")],
        [InlineKeyboardButton("🛒 تسجيل مبيعة لمسوّق", callback_data="mkt:sale")],
        [InlineKeyboardButton("⬅️ رجوع", callback_data="menu")],
    ]
    return InlineKeyboardMarkup(kb)


def marketers_pick(marketers, prefix):
    """اختيار مسوّق. callback_data = "<prefix>:<id>"."""
    rows = [
        [InlineKeyboardButton(m["name"], callback_data=f"{prefix}:{m['id']}")]
        for m in marketers
    ]
    rows.append([InlineKeyboardButton("❌ إلغاء", callback_data="mkt")])
    return InlineKeyboardMarkup(rows)


def marketers_list_actions(marketers):
    """قائمة المسوّقين مع زر حذف لكل واحد."""
    rows = [
        [InlineKeyboardButton(f"🗑️ حذف {m['name']}", callback_data=f"mkt:del:{m['id']}")]
        for m in marketers
    ]
    rows.append([InlineKeyboardButton("⬅️ رجوع", callback_data="mkt")])
    return InlineKeyboardMarkup(rows)


def inventory_menu():
    kb = [
        [InlineKeyboardButton("📋 عرض المنتجات", callback_data="inv:list")],
        [InlineKeyboardButton("➕ إضافة منتج", callback_data="inv:add")],
        [InlineKeyboardButton("🛒 بيع منتج", callback_data="inv:sell")],
        [InlineKeyboardButton("⚠️ المنتجات الناقصة", callback_data="inv:low")],
        [InlineKeyboardButton("⬅️ رجوع", callback_data="menu")],
    ]
    return InlineKeyboardMarkup(kb)


def products_pick(products, prefix):
    """اختيار منتج. callback_data = "<prefix>:<id>"."""
    rows = [
        [InlineKeyboardButton(f"{p['name']} ({p['quantity']})", callback_data=f"{prefix}:{p['id']}")]
        for p in products
    ]
    rows.append([InlineKeyboardButton("❌ إلغاء", callback_data="inv")])
    return InlineKeyboardMarkup(rows)


def products_list_actions(products):
    """قائمة المنتجات مع زر حذف لكل واحد."""
    rows = [
        [InlineKeyboardButton(f"🗑️ حذف {p['name']}", callback_data=f"inv:del:{p['id']}")]
        for p in products
    ]
    rows.append([InlineKeyboardButton("⬅️ رجوع", callback_data="inv")])
    return InlineKeyboardMarkup(rows)
