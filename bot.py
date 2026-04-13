# -*- coding: utf-8 -*-
# استيراد المكتبات الضرورية
import asyncio
import re
import httpx
from bs4 import BeautifulSoup
import time
import json
import os
import traceback
from urllib.parse import urljoin
from datetime import datetime, timedelta
# مكتبة جديدة مضافة
from telegram.ext import Application, CommandHandler, ContextTypes
from telegram import Update

# --- الإعدادات (املأ بياناتك هنا) ---
# ضع رمز بوت تيليجرام الخاص بك هنا. يمكنك الحصول عليه من BotFather
# مثال: YOUR_BOT_TOKEN = "1234567890:ABC-DEF1234ghIkl-zyx57W2v1u123ew11"
YOUR_BOT_TOKEN = "8115203717:AAGxK5UGa8MRcCcQACCxNxAjpUATbN8SP7E" # <--- هذا السطر يحتاج للتغيير

# ==================== إضافة جديدة: معرفات مشرفين متعددة ====================
# أضف معرفات مستخدم تيليجرام الخاصة بك وبقية المشرفين إلى القائمة أدناه
ADMIN_CHAT_IDS = ["1630822492"] # مثال: ["YOUR_ADMIN_USER_ID_1", "YOUR_ADMIN_USER_ID_2"]
# =================================================================

# معرفات الدردشة القديمة المحفوظة للتشغيل الأول
INITIAL_CHAT_IDS = ["3866612971"] 

LOGIN_URL = "https://ivas.tempnum.qzz.io/login"
BASE_URL = "https://ivas.tempnum.qzz.io"
SMS_API_ENDPOINT = "https://ivas.tempnum.qzz.io/portal/sms/received/getsms"

USERNAME = "kumailahmed1947@gmail.com"
PASSWORD = "@Kumail1947"

# تقليل الفاصل الزمني إلى ثانيتين للحفاظ على استجابة البوت وتقليل الحمل على الخادم
POLLING_INTERVAL_SECONDS = 2 
# تم تغيير اسم ملف الحالة
STATE_FILE = "processed_sms_ids.json" 
CHAT_IDS_FILE = "chat_ids.json" # ملف جديد لحفظ معرفات الدردشة

# قائمة الدول
COUNTRY_FLAGS = {
    "أفغانستان": "🇦🇫", "ألبانيا": "🇦🇱", "الجزائر": "🇩🇿", "أندورا": "🇦🇩", "أنغولا": "🇦🇴",
    "الأرجنتين": "🇦🇷", "أرمينيا": "🇦🇲", "أستراليا": "🇦🇺", "النمسا": "🇦🇹", "أذربيجان": "🇦🇿",
    "البحرين": "🇧🇭", "بنغلاديش": "🇧🇩", "بيلاروسيا": "🇧🇾", "بلجيكا": "🇧🇪", "بنين": "🇧🇯",
    "بوتان": "🇧🇹", "بوليفيا": "🇧🇴", "البرازيل": "🇧🇷", "بلغاريا": "🇧🇬", "بوركينا فاسو": "🇧🇫",
    "كمبوديا": "🇰🇭", "الكاميرون": "🇨🇲", "كندا": "🇨🇦", "تشاد": "🇹🇩", "تشيلي": "🇨🇱",
    "الصين": "🇨🇳", "كولومبيا": "🇨🇴", "الكونغو": "🇨🇬", "كرواتيا": "🇭🇷", "كوبا": "🇨🇺",
    "قبرص": "🇨🇾", "جمهورية التشيك": "🇨🇿", "الدنمارك": "🇩🇰", "مصر": "🇪🇬", "إستونيا": "🇪🇪",
    "إثيوبيا": "🇪🇹", "فنلندا": "🇫🇮", "فرنسا": "🇫🇷", "الغابون": "🇬🇦", "غامبيا": "🇬🇲",
    "جورجيا": "🇬🇪", "ألمانيا": "🇩🇪", "غانا": "🇬🇭", "اليونان": "🇬🇷", "غواتيمالا": "🇬🇹",
    "غينيا": "🇬🇳", "هايتي": "🇭🇹", "هندوراس": "🇭🇳", "هونغ كونغ": "🇭🇰", "المجر": "🇭🇺",
    "آيسلندا": "🇮🇸", "الهند": "🇮🇳", "إندونيسيا": "🇮🇩", "إيران": "🇮🇷", "العراق": "🇮🇶",
    "أيرلندا": "🇮🇪", "إسرائيل": "🇮🇱", "إيطاليا": "🇮🇹", "ساحل العاج": "🇨🇮", "ساحل العاج": "🇨🇮", "جامايكا": "🇯🇲",
    "اليابان": "🇯🇵", "الأردن": "🇯🇴", "كازاخستان": "🇰🇿", "كينيا": "🇰🇪", "الكويت": "🇰🇼",
    "قيرغيزستان": "🇰🇬", "لاوس": "🇱🇦", "لاتفيا": "🇱🇻", "لبنان": "🇱🇧", "ليبيريا": "🇱🇷",
    "ليبيا": "🇱🇾", "ليتوانيا": "🇱🇹", "لوكسمبورغ": "🇱🇺", "مدغشقر": "🇲🇬", "ماليزيا": "🇲🇾",
    "مالي": "🇲🇱", "مالطا": "🇲🇹", "المكسيك": "🇲🇽", "مولدوفا": "🇲🇩", "موناكو": "🇲🇨",
    "منغوليا": "🇲🇳", "الجبل الأسود": "🇲🇪", "المغرب": "🇲🇦", "موزمبيق": "🇲🇿", "ميانمار": "🇲🇲",
    "ناميبيا": "🇳🇦", "نيبال": "🇳🇵", "هولندا": "🇳🇱", "نيوزيلندا": "🇳🇿", "نيكاراغوا": "🇳🇮",
    "النيجر": "🇳🇪", "نيجيريا": "🇳🇬", "كوريا الشمالية": "🇰🇵", "مقدونيا الشمالية": "🇲🇰", "النرويج": "🇳🇴",
    "عمان": "🇴🇲", "باكستان": "🇵🇰", "بنما": "🇵🇦", "باراغواي": "🇵🇾", "بيرو": "🇵🇪",
    "الفلبين": "🇵🇭", "بولندا": "🇵🇱", "البرتغال": "🇵🇹", "قطر": "🇶🇦", "رومانيا": "🇷🇴",
    "روسيا": "🇷🇺", "رواندا": "🇷🇼", "المملكة العربية السعودية": "🇸🇦", "السنغال": "🇸🇳", "صربيا": "🇷🇸",
    "سيراليون": "🇸🇱", "سنغافورة": "🇸🇬", "سلوفاكيا": "🇸🇰", "سلوفينيا": "🇸🇮", "الصومال": "🇸🇴",
    "جنوب أفريقيا": "🇿🇦", "كوريا الجنوبية": "🇰🇷", "إسبانيا": "🇪🇸", "سريلانكا": "🇱🇰", "السودان": "🇸🇩",
    "السويد": "🇸🇪", "سويسرا": "🇨🇭", "سوريا": "🇸🇾", "تايوان": "🇹🇼", "طاجيكستان": "🇹🇯",
    "تنزانيا": "🇹🇿", "تايلاند": "🇹🇭", "توغو": "🇹🇬", "تونس": "🇹🇳", "تركيا": "🇹🇷",
    "تركمانستان": "🇹🇲", "أوغندا": "🇺🇬", "أوكرانيا": "🇺🇦", "الإمارات العربية المتحدة": "🇦🇪", "المملكة المتحدة": "🇬🇧",
    "الولايات المتحدة": "🇺🇸", "أوروغواي": "🇺🇾", "أوزبكستان": "🇺🇿", "فنزويلا": "🇻🇪", "فيتنام": "🇻🇳",
    "اليمن": "🇾🇪", "زامبيا": "🇿🇲", "زيمبابوي": "🇿🇼", "دولة غير معروفة": "🏴‍☠️"
}

# كلمات مفتاحية للخدمات (لتحديد الخدمة من نص الرسالة)
SERVICE_KEYWORDS = {
    "فيسبوك": ["facebook"],
    "جوجل": ["google", "gmail"],
    "واتساب": ["whatsapp"],
    "تيليجرام": ["telegram"],
    "انستغرام": ["instagram"],
    "أمازون": ["amazon"],
    "نتفليكس": ["netflix"],
    "لينكد إن": ["linkedin"],
    "مايكروسوفت": ["microsoft", "outlook", "live.com"],
    "آبل": ["apple", "icloud"],
    "تويتر": ["twitter"],
    "سناب شات": ["snapchat"],
    "تيك توك": ["tiktok"],
    "ديسكورد": ["discord"],
    "سيجنال": ["signal"],
    "فايبر": ["viber"],
    "ايمو": ["imo"],
    "باي بال": ["paypal"],
    "بينانس": ["binance"],
    "أوبر": ["uber"],
    "بولت": ["bolt"],
    "إير بي إن بي": ["airbnb"],
    "ياهو": ["yahoo"],
    "ستيم": ["steam"],
    "بليزارد": ["blizzard"],
    "فود باندا": ["foodpanda"],
    "باثاو": ["pathao"],
    # كلمات مفتاحية لخدمات مضافة حديثاً
    "ماسنجر": ["messenger", "meta"],
    "جيميل": ["gmail", "google"],
    "يوتيوب": ["youtube", "google"],
    "إكس": ["x", "twitter"],
    "إيباي": ["ebay"],
    "علي إكسبريس": ["aliexpress"],
    "علي بابا": ["alibaba"],
    "فليبكارت": ["flipkart"],
    "أوتلوك": ["outlook", "microsoft"],
    "سكايب": ["skype", "microsoft"],
    "سبوتيفاي": ["spotify"],
    "آي كلاود": ["icloud", "apple"],
    "سترايب": ["stripe"],
    "تطبيق كاش": ["cash app", "square cash"],
    "فينمو": ["venmo"],
    "زيل": ["zelle"],
    "وايز": ["wise", "transferwise"],
    "كوين بيس": ["coinbase"],
    "كيو كوين": ["kucoin"],
    "باي بت": ["bybit"],
    "أو كي إكس": ["okx"],
    "هوبي": ["huobi"],
    "كراكن": ["kraken"],
    "ميتا ماسك": ["metamask"],
    "إيبيك جيمز": ["epic games", "epicgames"],
    "بلاي ستيشن": ["playstation", "psn"],
    "إكس بوكس": ["xbox", "microsoft"],
    "تويتش": ["twitch"],
    "ريديت": ["reddit"],
    "بروتون ميل": ["protonmail", "proton"],
    "زوهو": ["zoho"],
    "كورا": ["quora"],
    "ستاك أوفرفلو": ["stackoverflow"],
    "لينكد إن": ["linkedin"],
    "إنديد": ["indeed"],
    "أب وورك": ["upwork"],
    "فايفر": ["fiverr"],
    "جلاس دور": ["glassdoor"],
    "إير بي إن بي": ["airbnb"],
    "بوكينج دوت كوم": ["booking.com", "booking"],
    "كريم": ["careem"],
    "سويجي": ["swiggy"],
    "زوماتو": ["zomato"],
    "ماكدونالدز": ["mcdonalds", "mcdonald's"],
    "كنتاكي": ["kfc"],
    "نايكي": ["nike"],
    "أديداس": ["adidas"],
    "شين": ["shein"],
    "أونلي فانز": ["onlyfans"],
    "تيندر": ["tinder"],
    "بامبل": ["bumble"],
    "جريندر": ["grindr"],
    "لاين": ["line"],
    "وي شات": ["wechat"],
    "في كي": ["vk", "vkontakte"],
    "غير معروف": ["unknown"] # احتياطي، على الأرجح لن يكون له كلمات مفتاحية محددة
}

# رموز تعبيرية للخدمات (للعرض في رسائل تيليجرام)
SERVICE_EMOJIS = {
    "تيليجرام": "📩", "واتساب": "🟢", "فيسبوك": "📘", "انستغرام": "📸", "ماسنجر": "💬",
    "جوجل": "🔍", "جيميل": "✉️", "يوتيوب": "▶️", "تويتر": "🐦", "إكس": "❌",
    "تيك توك": "🎵", "سناب شات": "👻", "أمازون": "🛒", "إيباي": "📦", "علي إكسبريس": "📦",
    "علي بابا": "🏭", "فليبكارت": "📦", "مايكروسوفت": "🪟", "أوتلوك": "📧", "سكايب": "📞",
    "نتفليكس": "🎬", "سبوتيفاي": "🎶", "آبل": "🍏", "آي كلاود": "☁️", "باي بال": "💰",
    "سترايب": "💳", "تطبيق كاش": "💵", "فينمو": "💸", "زيل": "🏦", "وايز": "🌐",
    "بينانس": "🪙", "كوين بيس": "🪙", "كيو كوين": "🪙", "باي بت": "📈", "أو كي إكس": "🟠",
    "هوبي": "🔥", "كراكن": "🐙", "ميتا ماسك": "🦊", "ديسكورد": "🗨️", "ستيم": "🎮",
    "إيبيك جيمز": "🕹️", "بلاي ستيشن": "🎮", "إكس بوكس": "🎮", "تويتش": "📺", "ريديت": "👽",
    "ياهو": "🟣", "بروتون ميل": "🔐", "زوهو": "📬", "كورا": "❓", "ستاك أوفرفلو": "🧑‍💻",
    "لينكد إن": "💼", "إنديد": "📋", "أب وورك": "🧑‍💻", "فايفر": "💻", "جلاس دور": "🔎",
    "إير بي إن بي": "🏠", "بوكينج دوت كوم": "🛏️", "أوبر": "🚗", "ليفت": "🚕", "بولت": "🚖",
    "كريم": "🚗", "سويجي": "🍔", "زوماتو": "🍽️", "فود باندا": "🍱",
    "ماكدونالدز": "🍟", "كنتاكي": "🍗", "نايكي": "👟", "أديداس": "👟", "شين": "👗",
    "أونلي فانز": "🔞", "تيندر": "🔥", "بامبل": "🐝", "جريندر": "😈", "سيجنال": "🔐",
    "فايبر": "📞", "لاين": "💬", "وي شات": "💬", "في كي": "🌐", "غير معروف": "❓"
}

# --- دوال إدارة معرفات الدردشة ---
def load_chat_ids():
    if not os.path.exists(CHAT_IDS_FILE):
        with open(CHAT_IDS_FILE, 'w') as f:
            json.dump(INITIAL_CHAT_IDS, f)
        return INITIAL_CHAT_IDS
    try:
        with open(CHAT_IDS_FILE, 'r') as f:
            return json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        return INITIAL_CHAT_IDS

def save_chat_ids(chat_ids):
    with open(CHAT_IDS_FILE, 'w') as f:
        json.dump(chat_ids, f, indent=4)

# --- معالجات أوامر تيليجرام الجديدة ---
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    if str(user_id) in ADMIN_CHAT_IDS:
        await update.message.reply_text(
            "مرحباً أيها المشرف!\n"
            "يمكنك استخدام الأوامر التالية:\n"
            "/add_chat <معرف_الدردشة> - إضافة معرف دردشة جديد\n"
            "/remove_chat <معرف_الدردشة> - حذف معرف دردشة\n"
            "/list_chats - عرض جميع معرفات الدردشة"
        )
    else:
        await update.message.reply_text("عذراً، أنت غير مخول باستخدام هذا البوت.")

async def add_chat_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    if str(user_id) not in ADMIN_CHAT_IDS:
        await update.message.reply_text("عذراً، المشرفون فقط يمكنهم استخدام هذا الأمر.")
        return
    try:
        new_chat_id = context.args[0]
        chat_ids = load_chat_ids()
        if new_chat_id not in chat_ids:
            chat_ids.append(new_chat_id)
            save_chat_ids(chat_ids)
            await update.message.reply_text(f"✅ تمت إضافة معرف الدردشة {new_chat_id} بنجاح.")
        else:
            await update.message.reply_text(f"⚠️ معرف الدردشة هذا ({new_chat_id}) موجود بالفعل في القائمة.")
    except (IndexError, ValueError):
        await update.message.reply_text("❌ صيغة غير صالحة. استخدم: /add_chat <معرف_الدردشة>")

async def remove_chat_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    if str(user_id) not in ADMIN_CHAT_IDS:
        await update.message.reply_text("عذراً، المشرفون فقط يمكنهم استخدام هذا الأمر.")
        return
    try:
        chat_id_to_remove = context.args[0]
        chat_ids = load_chat_ids()
        if chat_id_to_remove in chat_ids:
            chat_ids.remove(chat_id_to_remove)
            save_chat_ids(chat_ids)
            await update.message.reply_text(f"✅ تمت إزالة معرف الدردشة {chat_id_to_remove} بنجاح.")
        else:
            await update.message.reply_text(f"🤔 معرف الدردشة هذا ({chat_id_to_remove}) غير موجود في القائمة.")
    except (IndexError, ValueError):
        await update.message.reply_text("❌ صيغة غير صالحة. استخدم: /remove_chat <معرف_الدردشة>")

async def list_chats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    if str(user_id) not in ADMIN_CHAT_IDS:
        await update.message.reply_text("عذراً، المشرفون فقط يمكنهم استخدام هذا الأمر.")
        return
    
    chat_ids = load_chat_ids()
    if chat_ids:
        message = "📜 معرفات الدردشة المسجلة حالياً هي:\n"
        for cid in chat_ids:
            message += f"- `{escape_markdown(str(cid))}`\n"
        try:
            await update.message.reply_text(message, parse_mode='MarkdownV2')
        except Exception as e:
            plain_message = "📜 معرفات الدردشة المسجلة حالياً هي:\n" + "\n".join(map(str, chat_ids))
            await update.message.reply_text(plain_message)
    else:
        await update.message.reply_text("لا توجد معرفات دردشة مسجلة.")

# --- الدوال الأساسية ---
def escape_markdown(text):
    escape_chars = r'\_*[]()~`>#+-=|{}.!'
    return re.sub(f'([{re.escape(escape_chars)}])', r'\\\1', str(text))

def load_processed_ids():
    if not os.path.exists(STATE_FILE): return set()
    try:
        with open(STATE_FILE, 'r') as f: return set(json.load(f))
    except (json.JSONDecodeError, FileNotFoundError): return set()

def save_processed_id(sms_id):
    processed_ids = load_processed_ids()
    processed_ids.add(sms_id)
    with open(STATE_FILE, 'w') as f: json.dump(list(processed_ids), f)

async def fetch_sms_from_api(client: httpx.AsyncClient, headers: dict, csrf_token: str):
    all_messages = []
    try:
        today = datetime.utcnow() # استخدام التوقيت العالمي
        start_date = today - timedelta(days=1) # بيانات آخر 24 ساعة
        from_date_str, to_date_str = start_date.strftime('%m/%d/%Y'), today.strftime('%m/%d/%Y')
        first_payload = {'from': from_date_str, 'to': to_date_str, '_token': csrf_token}
        summary_response = await client.post(SMS_API_ENDPOINT, headers=headers, data=first_payload)
        summary_response.raise_for_status()
        summary_soup = BeautifulSoup(summary_response.text, 'html.parser')
        group_divs = summary_soup.find_all('div', {'class': 'pointer'})
        if not group_divs: return []
        
        group_ids = [re.search(r"getDetials\('(.+?)'\)", div.get('onclick', '')).group(1) for div in group_divs if re.search(r"getDetials\('(.+?)'\)", div.get('onclick', ''))]
        numbers_url = urljoin(BASE_URL, "portal/sms/received/getsms/number")
        sms_url = urljoin(BASE_URL, "portal/sms/received/getsms/number/sms")

        for group_id in group_ids:
            numbers_payload = {'start': from_date_str, 'end': to_date_str, 'range': group_id, '_token': csrf_token}
            numbers_response = await client.post(numbers_url, headers=headers, data=numbers_payload)
            numbers_soup = BeautifulSoup(numbers_response.text, 'html.parser')
            number_divs = numbers_soup.select("div[onclick*='getDetialsNumber']")
            if not number_divs: continue
            phone_numbers = [div.text.strip() for div in number_divs]
            
            for phone_number in phone_numbers:
                sms_payload = {'start': from_date_str, 'end': to_date_str, 'Number': phone_number, 'Range': group_id, '_token': csrf_token}
                sms_response = await client.post(sms_url, headers=headers, data=sms_payload)
                sms_soup = BeautifulSoup(sms_response.text, 'html.parser')
                final_sms_cards = sms_soup.find_all('div', class_='card-body')
                
                for card in final_sms_cards:
                    sms_text_p = card.find('p', class_='mb-0')
                    if sms_text_p:
                        sms_text = sms_text_p.get_text(separator='\n').strip()
                        date_str = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S') # استخدام التوقيت العالمي
                        
                        country_name_match = re.match(r'([a-zA-Z\s]+)', group_id)
                        if country_name_match: country_name = country_name_match.group(1).strip()
                        else: country_name = group_id.strip()
                        
                        service = "غير معروف"
                        lower_sms_text = sms_text.lower()
                        for service_name, keywords in SERVICE_KEYWORDS.items():
                            if any(keyword in lower_sms_text for keyword in keywords):
                                service = service_name
                                break
                        code_match = re.search(r'(\d{3}-\d{3})', sms_text) or re.search(r'\b(\d{4,8})\b', sms_text)
                        code = code_match.group(1) if code_match else "غير متوفر"
                        unique_id = f"{phone_number}-{sms_text}"
                        flag = COUNTRY_FLAGS.get(country_name, "🏴‍☠️")
                        
                        # استخدام 'sms_text' بدلاً من 'full_sms_text'
                        all_messages.append({"id": unique_id, "time": date_str, "number": phone_number, "country": country_name, "flag": flag, "service": service, "code": code, "full_sms": sms_text}) 
        return all_messages
    except httpx.RequestError as e:
        print(f"❌ مشكلة في الشبكة (httpx): {e}")
        return []
    except Exception as e:
        print(f"❌ خطأ في جلب أو معالجة بيانات API: {e}")
        traceback.print_exc()
        return []

async def send_telegram_message(context: ContextTypes.DEFAULT_TYPE, chat_id: str, message_data: dict):
    try:
        time_str, number_str = message_data.get("time", "غير متوفر"), message_data.get("number", "غير متوفر")
        country_name, flag_emoji = message_data.get("country", "غير متوفر"), message_data.get("flag", "🏴‍☠️")
        service_name, code_str = message_data.get("service", "غير متوفر"), message_data.get("code", "غير متوفر")
        full_sms_text = message_data.get("full_sms", "غير متوفر")
        
        # إضافة رمز تعبيري للخدمة
        service_emoji = SERVICE_EMOJIS.get(service_name, "❓") # إذا لم يتم العثور على الخدمة، عرض '❓'

        # تنسيق الرسالة معاد إلى الحالة السابقة مع مسافات إضافية
        full_message = (f"🔔 *تم استلام رمز التحقق بنجاح*\n\n" 
                        f"📞 *الرقم:* `{escape_markdown(number_str)}`\n" 
                        f"🔑 *الرمز:* `{escape_markdown(code_str)}`\n" 
                        f"🏆 *الخدمة:* {service_emoji} {escape_markdown(service_name)}\n" 
                        f"🌎 *الدولة:* {escape_markdown(country_name)} {flag_emoji}\n" 
                        f"⏳ *الوقت:* `{escape_markdown(time_str)}`\n\n" 
                        f"💬 *الرسالة:*\n" 
                        f"```\n{full_sms_text}\n```")
        
        await context.bot.send_message(chat_id=chat_id, text=full_message, parse_mode='MarkdownV2')
    except Exception as e:
        print(f"❌ خطأ في إرسال الرسالة إلى معرف الدردشة {chat_id}: {e}")

# --- المهمة أو العملية الرئيسية ---
async def check_sms_job(context: ContextTypes.DEFAULT_TYPE):
    print(f"\n--- [{datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')}] جاري التحقق من وجود رسائل جديدة ---") # استخدام التوقيت العالمي
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
    
    # توجيه عميل httpx لمتابعة إعادة التوجيه
    async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
        try:
            print("ℹ️ محاولة تسجيل الدخول...")
            login_page_res = await client.get(LOGIN_URL, headers=headers)
            soup = BeautifulSoup(login_page_res.text, 'html.parser')
            token_input = soup.find('input', {'name': '_token'})
            login_data = {'email': USERNAME, 'password': PASSWORD}
            if token_input: login_data['_token'] = token_input['value']

            login_res = await client.post(LOGIN_URL, data=login_data, headers=headers)
            
            # إعادة التوجيه 302 قد تكون علامة على نجاح تسجيل الدخول، لذا نتحقق من الرابط بدلاً من raise_for_status()
            if "login" in str(login_res.url):
                print("❌ فشل تسجيل الدخول. تحقق من اسم المستخدم/كلمة المرور.")
                return

            print("✅ تم تسجيل الدخول بنجاح!")
            dashboard_soup = BeautifulSoup(login_res.text, 'html.parser')
            csrf_token_meta = dashboard_soup.find('meta', {'name': 'csrf-token'})
            if not csrf_token_meta:
                print("❌ لم يتم العثور على رمز CSRF جديد.")
                return
            csrf_token = csrf_token_meta.get('content')

            headers['Referer'] = str(login_res.url)
            messages = await fetch_sms_from_api(client, headers, csrf_token)
            if not messages: 
                print("✔️ لا توجد رسائل جديدة.")
                return

            processed_ids = load_processed_ids()
            chat_ids_to_send = load_chat_ids()
            new_messages_found = 0
            
            for msg in reversed(messages):
                if msg["id"] not in processed_ids:
                    new_messages_found += 1
                    print(f"✔️ تم العثور على رسالة جديدة من: {msg['number']}.")
                    for chat_id in chat_ids_to_send:
                        await send_telegram_message(context, chat_id, msg)
                    save_processed_id(msg["id"])
            
            if new_messages_found > 0:
                print(f"✅ تم إرسال إجمالي {new_messages_found} رسالة جديدة إلى تيليجرام.")

        except httpx.RequestError as e:
            print(f"❌ مشكلة في الشبكة أو تسجيل الدخول (httpx): {e}")
        except Exception as e:
            print(f"❌ حدثت مشكلة في العملية الرئيسية: {e}")
            traceback.print_exc()

# --- الجزء الرئيسي لبدء تشغيل البوت ---
def main():
    print("🚀 بوت iVasms إلى تيليجرام قيد التشغيل...")

    # لم نعد نتحقق من 'YOUR_SECOND_ADMIN_ID_HERE'،
    # لأنك قمت بتوفير المعرفات بشكل صحيح في ADMIN_CHAT_IDS.
    # سيظهر تحذير إذا كانت قائمة ADMIN_CHAT_IDS فارغة.
    if not ADMIN_CHAT_IDS:
        print("\n!!! 🔴 تحذير: لم تقم بتعيين معرفات المشرفين بشكل صحيح في قائمة ADMIN_CHAT_IDS الخاصة بك. !!!\n")
        return

    # إنشاء تطبيق البوت
    application = Application.builder().token(YOUR_BOT_TOKEN).build()

    # إضافة معالجات الأوامر
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("add_chat", add_chat_command))
    application.add_handler(CommandHandler("remove_chat", remove_chat_command))
    application.add_handler(CommandHandler("list_chats", list_chats_command))

    # تعيين المهمة الرئيسية للتشغيل المتكرر على فترات محددة
    job_queue = application.job_queue
    job_queue.run_repeating(check_sms_job, interval=POLLING_INTERVAL_SECONDS, first=1)

    print(f"🚀 جاري التحقق من الرسائل الجديدة كل {POLLING_INTERVAL_SECONDS} ثانية.")
    print("🤖 البوت متصل الآن. جاهز لاستقبال الأوامر.")
    print("⚠️ اضغط Ctrl+C لإيقاف البوت.")
    
    # بدء تشغيل البوت
    application.run_polling()

if __name__ == "__main__":
    main()