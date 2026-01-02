from aiogram import Router, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove, CallbackQuery
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from config import ADMIN_IDS
import database as db
from utils import (
    validate_name, generate_test_code, parse_test_submission,
    parse_test_creation, parse_points, calculate_score, get_result_message
)

router = Router()

class UserStates(StatesGroup):
    waiting_name = State()
    registered = State()

class AdminStates(StatesGroup):
    waiting_test = State()
    waiting_points = State()
    editing_test = State()
    editing_points = State()

# ============ KEYBOARDS ============

def get_user_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📋 Mavjud testlar")],
            [KeyboardButton(text="📖 Qanday foydalanish")]
        ],
        resize_keyboard=True
    )

def get_admin_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="➕ Test yaratish"), KeyboardButton(text="📋 Testlarni ko'rish")],
            [KeyboardButton(text="📊 Statistika"), KeyboardButton(text="🔙 Chiqish")]
        ],
        resize_keyboard=True
    )

def get_test_actions_keyboard(test_id: str):
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✏️ Tahrirlash", callback_data=f"edit_{test_id}"),
            InlineKeyboardButton(text="🗑 O'chirish", callback_data=f"delete_{test_id}")
        ],
        [
            InlineKeyboardButton(text="⭐ Ballarni o'zgartirish", callback_data=f"points_{test_id}")
        ]
    ])

def get_confirm_delete_keyboard(test_id: str):
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Ha, o'chirish", callback_data=f"confirm_delete_{test_id}"),
            InlineKeyboardButton(text="❌ Bekor qilish", callback_data="cancel_delete")
        ]
    ])

# ============ USER HANDLERS ============

@router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext):
    user = await db.get_user(message.from_user.id)
    
    if user:
        await state.set_state(UserStates.registered)
        await message.answer(
            f"👋 Assalomu alaykum, {user['full_name']}!\n\n"
            f"🎯 Mr Qilichbek test tekshiruvchi botiga xush kelibsiz.\n\n"
            f"📝 Test topshirish uchun quyidagi formatda yozing:\n"
            f"<code>testkodi*a,b,c,d,a,b,c</code>\n\n"
            f"⚠️ Diqqat: Har bir testni faqat 1 marta topshirish mumkin!",
            reply_markup=get_user_keyboard(),
            parse_mode="HTML"
        )
    else:
        await state.set_state(UserStates.waiting_name)
        await message.answer(
            "👋 Assalomu alaykum!\n\n"
            "🎓 Mr Qilichbek ning test tekshiruvchi botiga xush kelibsiz.\n\n"
            "✍️ Iltimos, ism va familiyangizni kiriting:\n"
            "<i>Masalan: Ali Karimov</i>",
            reply_markup=ReplyKeyboardRemove(),
            parse_mode="HTML"
        )

@router.message(StateFilter(UserStates.waiting_name))
async def process_name(message: Message, state: FSMContext):
    full_name = message.text.strip()
    is_valid, gender = validate_name(full_name)
    
    if not is_valid:
        await message.answer(
            "❌ Ism familiya noto'g'ri kiritildi.\n\n"
            "📌 Qoidalar:\n"
            "• Ism va familiya 2 ta so'zdan iborat bo'lishi kerak\n"
            "• Familiya erkaklar uchun <b>\"v\"</b> bilan tugashi kerak\n"
            "• Familiya ayollar uchun <b>\"va\"</b> bilan tugashi kerak\n\n"
            "✍️ Iltimos qayta kiriting:",
            parse_mode="HTML"
        )
        return
    
    parts = full_name.split()
    formatted_name = f"{parts[0].capitalize()} {parts[1].capitalize()}"
    
    await db.create_user(message.from_user.id, formatted_name)
    await state.set_state(UserStates.registered)
    
    gender_emoji = "👨" if gender == "male" else "👩"
    await message.answer(
        f"✅ Ro'yxatdan o'tdingiz!\n\n"
        f"{gender_emoji} Hurmatli <b>{formatted_name}</b>,\n\n"
        f"🎯 Endi testlarni tekshirishingiz mumkin.\n\n"
        f"📝 Test topshirish uchun quyidagi formatda yozing:\n"
        f"<code>testkodi*a,b,c,d,a,b,c</code>\n\n"
        f"⚠️ Diqqat: Har bir testni faqat 1 marta topshirish mumkin!",
        reply_markup=get_user_keyboard(),
        parse_mode="HTML"
    )

@router.message(F.text == "📋 Mavjud testlar")
async def show_available_tests(message: Message, state: FSMContext):
    current_state = await state.get_state()
    if current_state != UserStates.registered.state and message.from_user.id not in ADMIN_IDS:
        await message.answer("Iltimos avval /start buyrug'ini bosing.")
        return
    
    tests = await db.get_all_tests()
    
    if not tests:
        await message.answer(
            "📭 Hozircha testlar mavjud emas.\n\n"
            "⏳ Tez orada yangi testlar qo'shiladi!"
        )
        return
    
    response = "📋 <b>Mavjud testlar:</b>\n\n"
    for i, test in enumerate(tests, 1):
        test_points = test.get('test_points')
        has_points = test_points and len(test_points) > 0
        status = "✅" if has_points else "⏳"
        response += (
            f"{i}. {status} <b>{test['test_name']}</b>\n"
            f"   📌 Kod: <code>{test['test_code']}</code>\n"
            f"   📊 Savollar: {len(test['correct_answers'])} ta\n\n"
        )
    
    response += (
        "━━━━━━━━━━━━━━━━━━━━\n"
        "📝 <b>Test topshirish uchun:</b>\n"
        "<code>testkodi*a,b,c,d,...</code>"
    )
    
    await message.answer(response, parse_mode="HTML")

@router.message(F.text == "📖 Qanday foydalanish")
async def show_help(message: Message):
    await message.answer(
        "📖 <b>Botdan foydalanish yo'riqnomasi</b>\n\n"
        "1️⃣ <b>Mavjud testlarni ko'rish:</b>\n"
        "   «📋 Mavjud testlar» tugmasini bosing\n\n"
        "2️⃣ <b>Test topshirish:</b>\n"
        "   Test kodi va javoblarni quyidagi formatda yozing:\n"
        "   <code>testkodi*a,b,c,d,a,b,c</code>\n\n"
        "3️⃣ <b>Javoblar formati:</b>\n"
        "   • Harflar: a, b, c, d\n"
        "   • Raqamlar: 1, 2, 3\n"
        "   • Kasr: 1/2, 1.5\n"
        "   • Bilmayman: -\n\n"
        "⚠️ <b>Muhim:</b>\n"
        "• Har bir testni faqat 1 marta topshirish mumkin\n"
        "• Javoblar soniga e'tibor bering",
        parse_mode="HTML"
    )

# ============ ADMIN HANDLERS ============

@router.message(Command("admin"))
async def cmd_admin(message: Message, state: FSMContext):
    if message.from_user.id not in ADMIN_IDS:
        await message.answer("🚫 Siz admin emassiz.")
        return
    
    await state.clear()
    await message.answer(
        "👨‍💼 <b>Admin paneliga xush kelibsiz!</b>\n\n"
        "Quyidagi amallarni bajarishingiz mumkin:",
        reply_markup=get_admin_keyboard(),
        parse_mode="HTML"
    )

@router.message(F.text == "🔙 Chiqish")
async def admin_exit(message: Message, state: FSMContext):
    if message.from_user.id not in ADMIN_IDS:
        return
    await state.set_state(UserStates.registered)
    await message.answer(
        "✅ Admin paneldan chiqdingiz.",
        reply_markup=get_user_keyboard()
    )

@router.message(F.text == "➕ Test yaratish")
async def admin_create_test(message: Message, state: FSMContext):
    if message.from_user.id not in ADMIN_IDS:
        return
    
    await state.set_state(AdminStates.waiting_test)
    await message.answer(
        "📝 <b>Yangi test yaratish</b>\n\n"
        "Test nomini va to'g'ri javoblarni kiriting:\n"
        "<code>Test nomi+a,b,c,d,a,c,b</code>\n\n"
        "📌 Masalan:\n"
        "<code>Matematika 1-variant+a,b,c,d,a,b,c,d,a,b</code>",
        reply_markup=ReplyKeyboardRemove(),
        parse_mode="HTML"
    )

@router.message(StateFilter(AdminStates.waiting_test))
async def process_test_creation(message: Message, state: FSMContext):
    if message.from_user.id not in ADMIN_IDS:
        return
    
    result = parse_test_creation(message.text)
    if not result:
        await message.answer(
            "❌ Noto'g'ri format.\n\n"
            "📌 To'g'ri format:\n"
            "<code>Test nomi+a,b,c,d,a,c,b</code>",
            parse_mode="HTML"
        )
        return
    
    test_name, correct_answers = result
    test_code = generate_test_code()
    
    created_test = await db.create_test(test_code, test_name, correct_answers)
    
    # Save test_id for points
    await state.set_state(AdminStates.waiting_points)
    await state.update_data(test_id=created_test['id'], test_name=test_name, test_code=test_code, answers_count=len(correct_answers))
    
    await message.answer(
        f"✅ <b>Test yaratildi!</b>\n\n"
        f"📋 Test nomi: <b>{test_name}</b>\n"
        f"🔑 Test kodi: <code>{test_code}</code>\n"
        f"📊 Savollar soni: {len(correct_answers)} ta\n\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"⭐ Endi har bir savol uchun ballni kiriting:\n"
        f"<code>10,10,10,10,10,...</code>\n\n"
        f"📌 {len(correct_answers)} ta ball kiriting (vergul bilan ajratib)",
        parse_mode="HTML"
    )

@router.message(StateFilter(AdminStates.waiting_points))
async def process_points(message: Message, state: FSMContext):
    if message.from_user.id not in ADMIN_IDS:
        return
    
    points = parse_points(message.text)
    if not points:
        await message.answer(
            "❌ Noto'g'ri format.\n\n"
            "📌 To'g'ri format:\n"
            "<code>10,10,10,10,10</code>",
            parse_mode="HTML"
        )
        return
    
    data = await state.get_data()
    
    # Check points count matches answers count
    if len(points) != data.get('answers_count', 0):
        await message.answer(
            f"❌ Ballar soni noto'g'ri!\n\n"
            f"📊 Savollar soni: {data.get('answers_count', 0)} ta\n"
            f"📝 Kiritilgan ballar: {len(points)} ta\n\n"
            f"Iltimos {data.get('answers_count', 0)} ta ball kiriting.",
            parse_mode="HTML"
        )
        return
    
    await db.add_test_points(data['test_id'], points)
    await state.clear()
    
    total_points = sum(points)
    await message.answer(
        f"🎉 <b>Test tayyor!</b>\n\n"
        f"📋 Test nomi: <b>{data['test_name']}</b>\n"
        f"🔑 Test kodi: <code>{data['test_code']}</code>\n"
        f"💯 Maksimal ball: {total_points}\n\n"
        f"✅ Foydalanuvchilar endi bu testni topshirishlari mumkin.",
        reply_markup=get_admin_keyboard(),
        parse_mode="HTML"
    )

@router.message(F.text == "📋 Testlarni ko'rish")
async def admin_view_tests(message: Message):
    if message.from_user.id not in ADMIN_IDS:
        return
    
    tests = await db.get_all_tests()
    
    if not tests:
        await message.answer("📭 Hali testlar yaratilmagan.")
        return
    
    for test in tests:
        test_points = test.get('test_points')
        
        # Check if test_points exists and has data
        if test_points and isinstance(test_points, list) and len(test_points) > 0:
            points_data = test_points[0].get('points')
            if points_data:
                total = sum(points_data)
                points_info = f"💯 Maksimal ball: {total}\n"
            else:
                points_info = "⚠️ Ballar hali belgilanmagan\n"
        else:
            points_info = "⚠️ Ballar hali belgilanmagan\n"
        
        await message.answer(
            f"📋 <b>{test['test_name']}</b>\n\n"
            f"🔑 Kod: <code>{test['test_code']}</code>\n"
            f"📊 Savollar: {len(test['correct_answers'])} ta\n"
            f"{points_info}"
            f"📅 Yaratilgan: {test['created_at'][:10]}",
            reply_markup=get_test_actions_keyboard(test['id']),
            parse_mode="HTML"
        )

@router.callback_query(F.data.startswith("delete_"))
async def confirm_delete_test(callback: CallbackQuery):
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("Siz admin emassiz!", show_alert=True)
        return
    
    test_id = callback.data.replace("delete_", "")
    test = await db.get_test_by_id(test_id)
    
    if not test:
        await callback.answer("Test topilmadi!", show_alert=True)
        return
    
    await callback.message.edit_text(
        f"🗑 <b>Testni o'chirish</b>\n\n"
        f"📋 Test: <b>{test['test_name']}</b>\n\n"
        f"⚠️ Rostdan ham bu testni o'chirmoqchimisiz?\n"
        f"Bu amalni qaytarib bo'lmaydi!",
        reply_markup=get_confirm_delete_keyboard(test_id),
        parse_mode="HTML"
    )

@router.callback_query(F.data.startswith("confirm_delete_"))
async def delete_test(callback: CallbackQuery):
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("Siz admin emassiz!", show_alert=True)
        return
    
    test_id = callback.data.replace("confirm_delete_", "")
    await db.delete_test(test_id)
    
    await callback.message.edit_text("✅ Test muvaffaqiyatli o'chirildi!")
    await callback.answer()

@router.callback_query(F.data == "cancel_delete")
async def cancel_delete(callback: CallbackQuery):
    await callback.message.edit_text("❌ O'chirish bekor qilindi.")
    await callback.answer()

@router.callback_query(F.data.startswith("edit_"))
async def edit_test(callback: CallbackQuery, state: FSMContext):
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("Siz admin emassiz!", show_alert=True)
        return
    
    test_id = callback.data.replace("edit_", "")
    test = await db.get_test_by_id(test_id)
    
    if not test:
        await callback.answer("Test topilmadi!", show_alert=True)
        return
    
    await state.set_state(AdminStates.editing_test)
    await state.update_data(editing_test_id=test_id)
    
    await callback.message.answer(
        f"✏️ <b>Testni tahrirlash</b>\n\n"
        f"📋 Joriy nom: <b>{test['test_name']}</b>\n"
        f"📊 Joriy javoblar: <code>{','.join(test['correct_answers'])}</code>\n\n"
        f"Yangi nom va javoblarni kiriting:\n"
        f"<code>Yangi nom+a,b,c,d,a,b,c</code>",
        parse_mode="HTML"
    )
    await callback.answer()

@router.message(StateFilter(AdminStates.editing_test))
async def process_edit_test(message: Message, state: FSMContext):
    if message.from_user.id not in ADMIN_IDS:
        return
    
    result = parse_test_creation(message.text)
    if not result:
        await message.answer(
            "❌ Noto'g'ri format.\n\n"
            "📌 To'g'ri format:\n"
            "<code>Test nomi+a,b,c,d,a,c,b</code>",
            parse_mode="HTML"
        )
        return
    
    test_name, correct_answers = result
    data = await state.get_data()
    
    await db.update_test(data['editing_test_id'], test_name, correct_answers)
    await state.clear()
    
    await message.answer(
        f"✅ <b>Test muvaffaqiyatli tahrirlandi!</b>\n\n"
        f"📋 Yangi nom: <b>{test_name}</b>\n"
        f"📊 Savollar soni: {len(correct_answers)} ta",
        reply_markup=get_admin_keyboard(),
        parse_mode="HTML"
    )

@router.callback_query(F.data.startswith("points_"))
async def edit_points(callback: CallbackQuery, state: FSMContext):
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("Siz admin emassiz!", show_alert=True)
        return
    
    test_id = callback.data.replace("points_", "")
    test = await db.get_test_by_id(test_id)
    
    if not test:
        await callback.answer("Test topilmadi!", show_alert=True)
        return
    
    await state.set_state(AdminStates.editing_points)
    await state.update_data(editing_test_id=test_id, test_name=test['test_name'], answers_count=len(test['correct_answers']))
    
    current_points = await db.get_test_points(test_id)
    points_str = ""
    if current_points:
        points_str = f"📊 Joriy ballar: <code>{','.join(map(str, current_points['points']))}</code>\n\n"
    
    await callback.message.answer(
        f"⭐ <b>Ballarni o'zgartirish</b>\n\n"
        f"📋 Test: <b>{test['test_name']}</b>\n"
        f"📊 Savollar soni: {len(test['correct_answers'])} ta\n"
        f"{points_str}"
        f"Yangi ballarni kiriting:\n"
        f"<code>10,10,10,10,10</code>",
        parse_mode="HTML"
    )
    await callback.answer()

@router.message(StateFilter(AdminStates.editing_points))
async def process_edit_points(message: Message, state: FSMContext):
    if message.from_user.id not in ADMIN_IDS:
        return
    
    points = parse_points(message.text)
    if not points:
        await message.answer(
            "❌ Noto'g'ri format.\n\n"
            "📌 To'g'ri format:\n"
            "<code>10,10,10,10,10</code>",
            parse_mode="HTML"
        )
        return
    
    data = await state.get_data()
    
    # Check points count
    if len(points) != data.get('answers_count', 0):
        await message.answer(
            f"❌ Ballar soni noto'g'ri!\n\n"
            f"📊 Savollar soni: {data.get('answers_count', 0)} ta\n"
            f"📝 Kiritilgan ballar: {len(points)} ta",
            parse_mode="HTML"
        )
        return
    
    await db.add_test_points(data['editing_test_id'], points)
    await state.clear()
    
    total_points = sum(points)
    await message.answer(
        f"✅ <b>Ballar muvaffaqiyatli o'zgartirildi!</b>\n\n"
        f"📋 Test: <b>{data['test_name']}</b>\n"
        f"💯 Yangi maksimal ball: {total_points}",
        reply_markup=get_admin_keyboard(),
        parse_mode="HTML"
    )

@router.message(F.text == "📊 Statistika")
async def admin_statistics(message: Message):
    if message.from_user.id not in ADMIN_IDS:
        return
    
    stats = await db.get_statistics()
    
    if not stats:
        await message.answer("📭 Hali natijalar yo'q.")
        return
    
    response = "📊 <b>Statistika</b>\n\n"
    for row in stats:
        submitted_at = row['submitted_at'][:16].replace('T', ' ')
        full_name = row['users']['full_name'] if row.get('users') else "Noma'lum"
        test_name = row['tests']['test_name'] if row.get('tests') else "Noma'lum"
        
        score = row['score']
        if score >= 800:
            emoji = "🏆"
        elif score >= 750:
            emoji = "🥈"
        else:
            emoji = "📝"
        
        response += (
            f"{emoji} <b>{full_name}</b>\n"
            f"   📋 {test_name}\n"
            f"   💯 Ball: {score}\n"
            f"   📅 {submitted_at}\n\n"
        )
    
    await message.answer(response, parse_mode="HTML")

# ============ TEST SUBMISSION ============

@router.message(StateFilter(UserStates.registered))
async def process_test_submission(message: Message):
    if message.text in ["➕ Test yaratish", "📊 Statistika", 
                        "📋 Testlarni ko'rish", "📋 Mavjud testlar", "📖 Qanday foydalanish",
                        "🔙 Chiqish"]:
        return
    
    result = parse_test_submission(message.text)
    if not result:
        await message.answer(
            "❌ Noto'g'ri format.\n\n"
            "📌 To'g'ri format:\n"
            "<code>testkodi*a,b,c,d,a,b,c</code>\n\n"
            "💡 «📋 Mavjud testlar» tugmasini bosib, test kodlarini ko'ring.",
            parse_mode="HTML"
        )
        return
    
    test_code, user_answers = result
    
    test = await db.get_test_by_code(test_code)
    if not test:
        await message.answer(
            f"❌ <code>{test_code}</code> kodli test topilmadi.\n\n"
            f"💡 «📋 Mavjud testlar» tugmasini bosib, to'g'ri kodni toping.",
            parse_mode="HTML"
        )
        return
    
    if len(user_answers) != len(test['correct_answers']):
        await message.answer(
            f"❌ Javoblar soni noto'g'ri!\n\n"
            f"📊 Kutilgan: <b>{len(test['correct_answers'])}</b> ta javob\n"
            f"📝 Kiritilgan: <b>{len(user_answers)}</b> ta javob\n\n"
            f"Iltimos javoblar sonini tekshiring.",
            parse_mode="HTML"
        )
        return
    
    if await db.has_submitted(message.from_user.id, test['id']):
        await message.answer(
            "⚠️ Siz ushbu testni avval topshirgansiz.\n\n"
            "📌 Har bir test faqat 1 marta tekshiriladi."
        )
        return
    
    points_row = await db.get_test_points(test['id'])
    if not points_row:
        await message.answer(
            "⏳ Bu test uchun ballar hali belgilanmagan.\n\n"
            "Iltimos keyinroq urinib ko'ring."
        )
        return
    
    points = points_row['points']
    score = calculate_score(user_answers, test['correct_answers'], points)
    
    await db.save_result(message.from_user.id, test['id'], score)
    
    user = await db.get_user(message.from_user.id)
    feedback = get_result_message(score, user['full_name'])
    
    max_score = sum(points)
    percentage = round(score / max_score * 100) if max_score > 0 else 0
    
    if score >= 800:
        result_emoji = "🏆"
    elif score >= 750:
        result_emoji = "🥈"
    elif score >= 700:
        result_emoji = "🥉"
    else:
        result_emoji = "📝"
    
    await message.answer(
        f"{result_emoji} <b>Natija</b>\n\n"
        f"📋 Test: <b>{test['test_name']}</b>\n"
        f"💯 Ball: <b>{score}</b> / {max_score} ({percentage}%)\n\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"{feedback}",
        parse_mode="HTML"
    )

@router.message()
async def handle_unregistered(message: Message, state: FSMContext):
    current_state = await state.get_state()
    if current_state is None:
        await message.answer(
            "👋 Assalomu alaykum!\n\n"
            "Botdan foydalanish uchun /start buyrug'ini bosing."
        )
