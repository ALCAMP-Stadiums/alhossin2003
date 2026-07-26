"""
كل النصوص العربية التي يعرضها البوت.
عدّل أي رسالة من هنا دون الحاجة للدخول في منطق البوت.
{} تعني قيمة ستُملأ برمجياً (مبلغ، اسم، عدد ...).
"""

# --- عام ---
WELCOME = (
    "👋 أهلاً بك في *بوت المحاسبة*\n\n"
    "من هنا تدير دخلك ومصروفاتك، تصنيفاتك، مسوّقيك، ومخزنك.\n"
    "اختر من الأزرار في الأسفل 👇"
)
MAIN_MENU_TITLE = "🏠 القائمة الرئيسية — اختر ما تريد:"
CANCELLED = "تم الإلغاء. ↩️"
UNKNOWN = "لم أفهم رسالتك. استخدم الأزرار أو اكتب /start."
ASK_AMOUNT = "💵 أدخل المبلغ (أرقام فقط):"
BAD_AMOUNT = "⚠️ المبلغ غير صحيح. أدخل رقماً موجباً، مثال: 150 أو 25.5"
ASK_NOTE = "📝 أدخل وصفاً/ملاحظة (أو أرسل - لتخطّيها):"
CHOOSE_CATEGORY = "🏷️ اختر التصنيف:"
DONE = "✅ تم الحفظ بنجاح."

# --- الدخل والمصروف ---
INCOME_ADDED = "✅ تم تسجيل *دخل* بمبلغ {amount} {cur}\nالتصنيف: {cat}\nالملاحظة: {note}"
EXPENSE_ADDED = "✅ تم تسجيل *مصروف* بمبلغ {amount} {cur}\nالتصنيف: {cat}\nالملاحظة: {note}"

# --- الرصيد والتقارير ---
BALANCE = (
    "📊 *ملخّص الحساب*\n\n"
    "🟢 إجمالي الدخل:   {income} {cur}\n"
    "🔴 إجمالي المصروف: {expense} {cur}\n"
    "———————————————\n"
    "💰 *الرصيد الحالي: {balance} {cur}*"
)
REPORT_HEADER = "📈 *تقرير {period}*\n"
REPORT_LINE_INCOME = "🟢 دخل:   {income} {cur}"
REPORT_LINE_EXPENSE = "🔴 مصروف: {expense} {cur}"
REPORT_LINE_NET = "💰 الصافي: {net} {cur}"
REPORT_EMPTY = "لا توجد عمليات في هذه الفترة."
REPORT_BY_CAT_HEADER = "📊 *التقرير حسب التصنيف* ({period}):\n"
REPORT_CAT_LINE = "• {name}: {total} {cur}"

# --- التصنيفات ---
CATEGORIES_TITLE = "🏷️ *التصنيفات*\nاختر النوع لعرض تصنيفاته أو إضافة تصنيف جديد:"
CAT_LIST_INCOME = "🟢 *تصنيفات الدخل:*\n{items}"
CAT_LIST_EXPENSE = "🔴 *تصنيفات المصروف:*\n{items}"
CAT_ASK_NAME = "✏️ أدخل اسم التصنيف الجديد:"
CAT_ADDED = "✅ تمت إضافة التصنيف: {name}"
CAT_DELETED = "🗑️ تم حذف التصنيف."
CAT_NONE = "— لا توجد تصنيفات بعد —"

# --- المسوّقون ---
MARKETERS_TITLE = "🧑‍💼 *المسوّقون*\nأدر مسوّقيك وسجّل مبيعاتهم:"
MARKETER_ASK_NAME = "✏️ أدخل اسم المسوّق:"
MARKETER_ASK_PHONE = "📞 أدخل رقم هاتف المسوّق (أو - لتخطّيها):"
MARKETER_ASK_COMMISSION = "📊 أدخل نسبة العمولة % (رقم، مثال 10 — أو 0):"
MARKETER_ADDED = "✅ تمت إضافة المسوّق *{name}* (عمولة {commission}%)."
MARKETER_NONE = "— لا يوجد مسوّقون بعد —"
MARKETER_LIST_TITLE = "🧑‍💼 *قائمة المسوّقين:*"
MARKETER_LINE = "• *{name}* — عمولة {commission}% — مبيعات: {sales} {cur} — عمولة مستحقّة: {due} {cur}"
MARKETER_CHOOSE_FOR_SALE = "اختر المسوّق الذي قام بالبيع:"
MARKETER_SALE_ADDED = (
    "✅ تم تسجيل مبيعة للمسوّق *{name}*\n"
    "المبلغ: {amount} {cur}\n"
    "العمولة ({commission}%): {due} {cur}"
)
MARKETER_DELETED = "🗑️ تم حذف المسوّق."

# --- المخزن ---
INVENTORY_TITLE = "📦 *المخزن*\nأدر منتجاتك وكمياتها:"
PRODUCT_ASK_NAME = "✏️ أدخل اسم المنتج:"
PRODUCT_ASK_QTY = "🔢 أدخل الكمية المتوفّرة (عدد صحيح):"
PRODUCT_ASK_COST = "💲 أدخل سعر التكلفة للوحدة:"
PRODUCT_ASK_PRICE = "🏷️ أدخل سعر البيع للوحدة:"
PRODUCT_ADDED = "✅ تمت إضافة المنتج *{name}* (الكمية: {qty})."
PRODUCT_NONE = "— لا توجد منتجات بعد —"
INVENTORY_LIST_TITLE = "📦 *قائمة المنتجات:*"
PRODUCT_LINE = "• *{name}* — الكمية: {qty} — تكلفة: {cost} {cur} — بيع: {price} {cur}"
PRODUCT_LOW_STOCK = "⚠️ *منتجات قاربت على النفاد (≤ 5):*\n{items}"
PRODUCT_CHOOSE_FOR_SALE = "اختر المنتج المُباع:"
PRODUCT_ASK_SELL_QTY = "🔢 أدخل الكمية المُباعة من *{name}* (المتوفّر: {qty}):"
PRODUCT_NOT_ENOUGH = "⚠️ الكمية المطلوبة أكبر من المتوفّر ({qty})."
PRODUCT_SALE_DONE = (
    "✅ تم بيع {sold} × *{name}*\n"
    "الإجمالي: {total} {cur} (أُضيف للدخل)\n"
    "الربح التقديري: {profit} {cur}\n"
    "المتبقّي في المخزن: {remaining}"
)
PRODUCT_DELETED = "🗑️ تم حذف المنتج."

# --- أسماء الفترات (تُستخدم في التقارير) ---
PERIOD_TODAY = "اليوم"
PERIOD_MONTH = "هذا الشهر"
PERIOD_ALL = "كل الفترات"
