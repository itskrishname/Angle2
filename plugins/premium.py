# premium.py - Premium Payment System (Complete with UPI + Gift Card + Voucher Card)
import asyncio
from pyrogram import Client, filters, StopPropagation
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from bot import Bot
from config import OWNER_ID, LOG_CHANNEL
from helper_func import admin
from database.db_premium import add_premium, is_premium_user
from database.premium_database import is_super_premium_user
import qrcode
from io import BytesIO

# ✅ FIXED: Import from payment_state.py
from plugins.payment_state import user_payment_state

# Premium Image
PREMIUM_IMAGE = "https://graph.org/file/314cd3048bb3ba0a06e4f-c42a4d8ea05efd733e.jpg"

# UPI Details
UPI_ID = "7348433876@mbk"
UPI_NAME = "Angel Baby"

# Owner Details
OWNER_URL = "https://t.me/Yae_N_Miko"
OWNER_CHANNEL = "https://t.me/+Fb4d8a2t8xE4NDBl"

# Pricing
NORMAL_PREMIUM_PRICING = {
    "14": 89,
    "30": 170
}

SUPER_PREMIUM_PRICING = {
    "15": 150,
    "30": 260
}

NORMAL_CUSTOM_RATE = 10  # Rs per day
SUPER_CUSTOM_RATE = 15   # Rs per day

# ❌ REMOVED: user_payment_state = {}  (Line 31 deleted)


# ========================================
# UTILITY FUNCTIONS
# ========================================

def generate_upi_qr(upi_id, name, amount, plan_type="Normal"):
    """Generate UPI QR Code - Simplified"""
    # Create UPI URL
    upi_url = f"upi://pay?pa={upi_id}&pn={name}&am={amount}&cu=INR"
    
    # Generate QR Code
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(upi_url)
    qr.make(fit=True)
    
    # Create image (black & white)
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Save to BytesIO
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    buffer.name = "payment_qr.png"
    
    return buffer


# ========================================
# CALLBACK QUERY HANDLERS - ALL PREMIUM RELATED
# ========================================

@Bot.on_callback_query(group=-1)
async def premium_callback_router(client: Client, query: CallbackQuery):
    """Main router for all premium callbacks"""
    data = query.data
    first_name = query.from_user.first_name
    user_id = query.from_user.id
    
    # Only process premium-related callbacks
    premium_prefixes = [
        "premium", "select_premium", "normal_premium", "super_premium",
        "payment_amazon", "gift_", "voucher_", "normal_plan_", "super_plan_",
        "custom_", "send_proof_", "send_gift_code_", "send_voucher_code_",
        "close_screenshot", "close"
    ]
    
    if not any(data.startswith(prefix) for prefix in premium_prefixes):
        return  # Not a premium callback, let other handlers process it
    
    # Premium - Payment Mode Selection
    if data == "premium":
        buttons = InlineKeyboardMarkup([
            [
                InlineKeyboardButton("ᴘʀᴇᴍɪᴜᴍ", callback_data="select_premium_type"),
                InlineKeyboardButton("ᴘʀᴏᴏғ", url="https://t.me/Angle_Premium_Zone")
            ],
            [
                InlineKeyboardButton("ᴀᴍᴀᴢᴏɴ ɢɪғᴛ ᴄᴀʀᴅ", callback_data="payment_amazon_gift"),
                InlineKeyboardButton("ᴠᴏᴜᴄʜᴇʀ ᴄᴀʀᴅ", callback_data="payment_amazon_voucher")
            ],
            [
                InlineKeyboardButton("ᴏᴡɴᴇʀ", url=OWNER_URL),
                InlineKeyboardButton("ᴄʜᴀɴɴᴇʟ", url=OWNER_CHANNEL)
            ],
            [
                InlineKeyboardButton("ʙᴀᴄᴋ", callback_data="start")
            ]
        ])
        
        try:
            await query.message.edit_caption(
                caption=f"<b>ʜᴇʏ {first_name}, ᴘʟᴇᴀsᴇ sᴇʟᴇᴄᴛ ᴘᴀʏᴍᴇɴᴛ ᴍᴏᴅᴇ ᴛᴏ ᴄᴏɴᴛɪɴᴜᴇ.</b>",
                reply_markup=buttons
            )
        except:
            try:
                await query.message.delete()
                await query.message.reply_photo(
                    photo=PREMIUM_IMAGE,
                    caption=f"<b>ʜᴇʏ {first_name}, ᴘʟᴇᴀsᴇ sᴇʟᴇᴄᴛ ᴘᴀʏᴍᴇɴᴛ ᴍᴏᴅᴇ ᴛᴏ ᴄᴏɴᴛɪɴᴜᴇ.</b>",
                    reply_markup=buttons
                )
            except:
                pass
    
    # Select Premium Type - Normal vs Super (UPI)
    elif data == "select_premium_type":
        caption = f"""<b>ʜᴇʟʟᴏ {first_name}, ɪᴛ ʟᴏᴏᴋs ʟɪᴋᴇ ʏᴏᴜ ᴀʀᴇ ᴛʀʏɪɴɢ ᴛᴏ ʙᴜʏ ᴏᴜʀ ᴘʀᴇᴍɪᴜᴍ ᴍᴇᴍʙᴇʀsʜɪᴘ.

✨ 𝗡𝗼𝗿𝗺𝗮𝗹 𝗣𝗿𝗲𝗺𝗶𝘂𝗺 𝗙𝗲𝗮𝘁𝘂𝗿𝗲𝘀
• ʏᴏᴜʀ ᴛᴏᴋᴇɴ ᴠᴇʀɪғɪᴄᴀᴛɪᴏɴ ᴡɪʟʟ ʙᴇ ʀᴇᴍᴏᴠᴇᴅ ᴜɴᴛɪʟʟ ʏᴏᴜʀ ɴᴏʀᴍᴀʟ ᴘʀᴇᴍɪᴜᴍ ᴀᴄᴛɪᴠᴇ.

💎 𝗦𝘂𝗽𝗲𝗿 𝗣𝗿𝗲𝗺𝗶𝘂𝗺 𝗙𝗲𝗮𝘁𝘂𝗿𝗲𝘀
• ʏᴏᴜʀ ᴛᴏᴋᴇɴ ᴠᴇʀɪғɪᴄᴀᴛɪᴏɴ ᴡɪʟʟ ʙᴇ ʀᴇᴍᴍᴏᴠᴇᴅ ᴜɴᴛɪʟʟ ʏᴏᴜʀ sᴜᴘᴇʀ ᴘʀᴇᴍɪᴜᴍ ᴀᴄᴛɪᴠᴇ.
• ʏᴏᴜ ᴄᴀɴ sᴀᴠᴇ ᴏᴜʀ ʙᴏᴛ ᴄᴏɴᴛᴇɴᴛ ɪɴ ɢᴀʟʟᴇʀʏ.
• ʏᴏᴜ ᴄᴀɴ ғᴏʀᴡᴀʀᴅ ᴀʟʟ ᴘʀᴇᴍɪᴜᴍ ᴄᴏɴᴛᴇɴᴛ ᴛᴏ ʏᴏᴜʀ ғʀɪᴇɴᴅs.

ᴡᴀʀɴɪɴɢ : ᴅᴏɴ'ᴛ ᴘᴀʏ ᴀғᴛᴇʀ 11 ᴘᴍ ᴀᴛ ɴɪɢʜᴛ ɪғ ʏᴏᴜ ᴘᴀɪᴅ ᴛʜᴀɴ ʏᴏᴜʀ ᴘʀᴇᴍɪᴜᴍ ᴡɪʟʟ ʙᴇ ᴀᴄᴛɪᴠᴇ ɪɴ ᴍᴏʀɴɪɴɢ. ɪғ ɪɴ ᴀɴʏ ᴄᴀsᴇ ᴏᴡɴᴇʀ ɪs ᴀᴄᴛɪᴠᴇ ᴛʜᴀɴ ʏᴏᴜʀ ᴘʀᴇᴍɪᴜᴍ ᴡɪʟʟ ᴀᴄᴛɪᴠᴇ sᴏᴏɴ.

🔥 ᴄʜᴏᴏsᴇ ʏᴏᴜʀ ᴘʟᴀɴ ᴀɴᴅ ᴇɴᴊᴏʏ ᴇxᴄʟᴜsɪᴠᴇ ᴀᴄᴄᴇss!</b>"""
        
        buttons = InlineKeyboardMarkup([
            [
                InlineKeyboardButton("ɴᴏʀᴍᴀʟ ᴘʀᴇᴍɪᴜᴍ", callback_data="normal_premium"),
                InlineKeyboardButton("sᴜᴘᴇʀ ᴘʀᴇᴍɪᴜᴍ", callback_data="super_premium")
            ],
            [
                InlineKeyboardButton("ʙᴀᴄᴋ", callback_data="premium")
            ]
        ])
        
        try:
            await query.message.edit_caption(
                caption=caption,
                reply_markup=buttons
            )
        except:
            try:
                await query.message.delete()
                await query.message.reply_photo(
                    photo=PREMIUM_IMAGE,
                    caption=caption,
                    reply_markup=buttons
                )
            except:
                pass
    
    # Normal Premium Selected - Show Plans
    elif data == "normal_premium":
        caption = f"""<b>ʜᴇʟʟᴏ {first_name}, ɪᴛ ʟᴏᴏᴋs ʟɪᴋᴇ ʏᴏᴜ ᴀʀᴇ ᴛʀʏɪɴɢ ᴛᴏ ʙᴜʏ ᴏᴜʀ ɴᴏʀᴍᴀʟ ᴘʀᴇᴍɪᴜᴍ ᴍᴇᴍʙᴇʀsʜɪᴘ.

✨ 𝗡𝗼𝗿𝗺𝗮𝗹 𝗣𝗿𝗲𝗺𝗶𝘂𝗺 𝗙𝗲𝗮𝘁𝘂𝗿𝗲𝘀
• ʏᴏᴜʀ ᴛᴏᴋᴇɴ ᴠᴇʀɪғɪᴄᴀᴛɪᴏɴ ᴡɪʟʟ ʙᴇ ʀᴇᴍᴏᴠᴇᴅ ᴜɴᴛɪʟʟ ʏᴏᴜʀ ɴᴏʀᴍᴀʟ ᴘʀᴇᴍɪᴜᴍ ᴀᴄᴛɪᴠᴇ.

ᴡᴀʀɴɪɴɢ : ᴅᴏɴ'ᴛ ᴘᴀʏ ᴀғᴛᴇʀ 11 ᴘᴍ ᴀᴛ ɴɪɢʜᴛ ɪғ ʏᴏᴜ ᴘᴀɪᴅ ᴛʜᴀɴ ʏᴏᴜʀ ᴘʀᴇᴍɪᴜᴍ ᴡɪʟʟ ʙᴇ ᴀᴄᴛɪᴠᴇ ɪɴ ᴍᴏʀɴɪɴɢ. ɪғ ɪɴ ᴀɴʏ ᴄᴀsᴇ ᴏᴡɴᴇʀ ɪs ᴀᴄᴛɪᴠᴇ ᴛʜᴀɴ ʏᴏᴜʀ ᴘʀᴇᴍɪᴜᴍ ᴡɪʟʟ ᴀᴄᴛɪᴠᴇ sᴏᴏɴ.

🔥 ᴄʜᴏᴏsᴇ ʏᴏᴜʀ ᴘʟᴀɴ ᴀɴᴅ ᴇɴᴊᴏʏ ᴇxᴄʟᴜsɪᴠᴇ ᴀᴄᴄᴇss!

• 14 ᴅᴀʏs 89 ʀs 
• 30 ᴅᴀʏs 170 ʀs
• ᴄᴜsᴛᴏᴍ ᴘʟᴀɴ : ᴘᴇʀ ᴅᴀʏ 10 ʀs (ʏᴏᴜ ʜᴀᴠᴇ ᴛᴏ ᴛᴀᴋᴇ ᴀᴛ ʟᴇᴀsᴛ 7 ᴅᴀʏs)</b>"""
        
        buttons = InlineKeyboardMarkup([
            [
                InlineKeyboardButton("14 ᴅᴀʏs", callback_data="normal_plan_14"),
                InlineKeyboardButton("30 ᴅᴀʏs", callback_data="normal_plan_30")
            ],
            [
                InlineKeyboardButton("ᴄᴜsᴛᴏᴍ ᴘʟᴀɴ", callback_data="custom_normal"),
                InlineKeyboardButton("ᴘʀᴏᴏғ", url="https://t.me/Angle_Sell")
            ],
            [
                InlineKeyboardButton("ᴏᴡɴᴇʀ", url=OWNER_URL),
                InlineKeyboardButton("ᴄʜᴀɴɴᴇʟ", url=OWNER_CHANNEL)
            ],
            [
                InlineKeyboardButton("ʙᴀᴄᴋ", callback_data="select_premium_type")
            ]
        ])
        
        try:
            await query.message.edit_caption(
                caption=caption,
                reply_markup=buttons
            )
        except:
            try:
                await query.message.delete()
                await query.message.reply_photo(
                    photo=PREMIUM_IMAGE,
                    caption=caption,
                    reply_markup=buttons
                )
            except:
                pass
    
    # Super Premium Selected - Show Plans
    elif data == "super_premium":
        caption = f"""<b>ʜᴇʟʟᴏ {first_name}, ɪᴛ ʟᴏᴏᴋs ʟɪᴋᴇ ʏᴏᴜ ᴀʀᴇ ᴛʀʏɪɴɢ ᴛᴏ ʙᴜʏ ᴏᴜʀ sᴜᴘᴇʀ ᴘʀᴇᴍɪᴜᴍ ᴍᴇᴍʙᴇʀsʜɪᴘ.

💎 𝗦𝘂𝗽𝗲𝗿 𝗣𝗿𝗲𝗺𝗶𝘂𝗺 𝗙𝗲𝗮𝘁𝘂𝗿𝗲𝘀
• ʏᴏᴜʀ ᴛᴏᴋᴇɴ ᴠᴇʀɪғɪᴄᴀᴛɪᴏɴ ᴡɪʟʟ ʙᴇ ʀᴇᴍᴍᴏᴠᴇᴅ ᴜɴᴛɪʟʟ ʏᴏᴜʀ sᴜᴘᴇʀ ᴘʀᴇᴍɪᴜᴍ ᴀᴄᴛɪᴠᴇ.
• ʏᴏᴜ ᴄᴀɴ sᴀᴠᴇ ᴏᴜʀ ʙᴏᴛ ᴄᴏɴᴛᴇɴᴛ ɪɴ ɢᴀʟʟᴇʀʏ.
• ʏᴏᴜ ᴄᴀɴ ғᴏʀᴡᴀʀᴅ ᴀʟʟ ᴘʀᴇᴍɪᴜᴍ ᴄᴏɴᴛᴇɴᴛ ᴛᴏ ʏᴏᴜʀ ғʀɪᴇɴᴅs.

ᴡᴀʀɴɪɴɢ : ᴅᴏɴ'ᴛ ᴘᴀʏ ᴀғᴛᴇʀ 11 ᴘᴍ ᴀᴛ ɴɪɢʜᴛ ɪғ ʏᴏᴜ ᴘᴀɪᴅ ᴛʜᴀɴ ʏᴏᴜʀ ᴘʀᴇᴍɪᴜᴍ ᴡɪʟʟ ʙᴇ ᴀᴄᴛɪᴠᴇ ɪɴ ᴍᴏʀɴɪɴɢ. ɪғ ɪɴ ᴀɴʏ ᴄᴀsᴇ ᴏᴡɴᴇʀ ɪs ᴀᴄᴛɪᴠᴇ ᴛʜᴀɴ ʏᴏᴜʀ ᴘʀᴇᴍɪᴜᴍ ᴡɪʟʟ ᴀᴄᴛɪᴠᴇ sᴏᴏɴ.

🔥 ᴄʜᴏᴏsᴇ ʏᴏᴜʀ ᴘʟᴀɴ ᴀɴᴅ ᴇɴᴊᴏʏ ᴇxᴄʟᴜsɪᴠᴇ ᴀᴄᴄᴇss!

• 15 ᴅᴀʏs 150 ʀs 
• 30 ᴅᴀʏs 260 ʀs
• ᴄᴜsᴛᴏᴍ ᴘʟᴀɴ : ᴘᴇʀ ᴅᴀʏ 15 ʀs (ʏᴏᴜ ʜᴀᴠᴇ ᴛᴏ ᴛᴀᴋᴇ ᴀᴛ ʟᴇᴀsᴛ 7 ᴅᴀʏs)</b>"""
        
        buttons = InlineKeyboardMarkup([
            [
                InlineKeyboardButton("15 ᴅᴀʏs", callback_data="super_plan_15"),
                InlineKeyboardButton("30 ᴅᴀʏs", callback_data="super_plan_30")
            ],
            [
                InlineKeyboardButton("ᴄᴜsᴛᴏᴍ ᴘʟᴀɴ", callback_data="custom_super"),
                InlineKeyboardButton("ᴘʀᴏᴏғ", url="https://t.me/Angle_Premium_Zone")
            ],
            [
                InlineKeyboardButton("ᴏᴡɴᴇʀ", url=OWNER_URL),
                InlineKeyboardButton("ᴄʜᴀɴɴᴇʟ", url=OWNER_CHANNEL)
            ],
            [
                InlineKeyboardButton("ʙᴀᴄᴋ", callback_data="select_premium_type")
            ]
        ])
        
        try:
            await query.message.edit_caption(
                caption=caption,
                reply_markup=buttons
            )
        except:
            try:
                await query.message.delete()
                await query.message.reply_photo(
                    photo=PREMIUM_IMAGE,
                    caption=caption,
                    reply_markup=buttons
                )
            except:
                pass
    
    # Normal Premium Plans - 14 or 30 days (UPI)
    elif data.startswith("normal_plan_"):
        days = data.split("_")[2]
        amount = NORMAL_PREMIUM_PRICING.get(days, 0)
        
        if amount == 0:
            await query.answer("Invalid plan!", show_alert=True)
            return
        
        # Generate QR Code
        try:
            qr_buffer = generate_upi_qr(UPI_ID, UPI_NAME, amount, "Normal Premium")
            
            caption = f"""<b>💳 ɴᴏʀᴍᴀʟ ᴘʀᴇᴍɪᴜᴍ ᴘᴀʏᴍᴇɴᴛ

ᴘʟᴀɴ: {days} ᴅᴀʏs
ᴀᴍᴏᴜɴᴛ: ₹{amount}

• ɪɴsᴛʀᴜᴄᴛɪᴏɴ 
1. sᴄᴀɴ ᴛʜᴇ ǫʀ ᴄᴏᴅᴇ ᴛᴏ ᴘᴀʏ
2. sᴇɴᴅ ᴛʜᴇ ᴇxᴀᴄᴛ ᴀᴍᴏᴜɴᴛ: ₹{amount}
3. ᴄʟɪᴄᴋ ᴏɴ sᴄʀᴇᴇɴsʜᴏᴛ ʙᴜᴛᴛᴏɴ ᴛᴏ sᴇɴᴅ sᴄʀᴇᴇɴsʜᴏᴛ ғᴏʀ ᴠᴇʀɪғɪᴄᴀᴛɪᴏɴ.

ᴡᴀʀɴɪɴɢ : ᴅᴏɴ'ᴛ ᴘᴀʏ ᴀғᴛᴇʀ 11 ᴘᴍ ᴀᴛ ɴɪɢʜᴛ ɪғ ʏᴏᴜ ᴘᴀɪᴅ ᴛʜᴀɴ ʏᴏᴜʀ ᴘʀᴇᴍɪᴜᴍ ᴡɪʟʟ ʙᴇ ᴀᴄᴛɪᴠᴇ ɪɴ ᴍᴏʀɴɪɴɢ. ɪғ ɪɴ ᴀɴʏ ᴄᴀsᴇ ᴏᴡɴᴇʀ ɪs ᴀᴄᴛɪᴠᴇ ᴛʜᴀɴ ʏᴏᴜʀ ᴘʀᴇᴍɪᴜᴍ ᴡɪʟʟ ᴀᴄᴛɪᴠᴇ sᴏᴏɴ.

━━━━━━━━━━━━━━━━━━
ᴘᴏᴡᴇʀʀᴇᴅ ʙʏ 𝗔ɴɢʟɪᴄ 𝗕ᴀʙʏ</b>"""
            
            buttons = InlineKeyboardMarkup([
                [
                    InlineKeyboardButton("sᴄʀᴇᴇɴsʜᴏᴛ", callback_data=f"send_proof_normal_{days}_{amount}"),
                    InlineKeyboardButton("ᴘʀᴏᴏғ", url="https://t.me/Angle_Premium_Zone")
                ],
                [
                    InlineKeyboardButton("ᴏᴡɴᴇʀ", url=OWNER_URL),
                    InlineKeyboardButton("ᴄʜᴀɴɴᴇʟ", url=OWNER_CHANNEL)
                ],
                [
                    InlineKeyboardButton("ʙᴀᴄᴋ", callback_data="normal_premium")
                ]
            ])
            
            await query.message.delete()
            await query.message.reply_photo(
                photo=qr_buffer,
                caption=caption,
                reply_markup=buttons
            )
            
            # Store user state for payment proof
            user_payment_state[user_id] = {
                "type": "normal",
                "days": int(days),
                "amount": amount,
                "status": "awaiting_payment",
                "payment_method": "upi"
            }
            
        except Exception as e:
            await query.answer(f"Error generating QR: {str(e)}", show_alert=True)
    
    # Super Premium Plans - 15 or 30 days (UPI)
    elif data.startswith("super_plan_"):
        days = data.split("_")[2]
        amount = SUPER_PREMIUM_PRICING.get(days, 0)
        
        if amount == 0:
            await query.answer("Invalid plan!", show_alert=True)
            return
        
        # Generate QR Code
        try:
            qr_buffer = generate_upi_qr(UPI_ID, UPI_NAME, amount, "Super Premium")
            
            caption = f"""<b>💎 sᴜᴘᴇʀ ᴘʀᴇᴍɪᴜᴍ ᴘᴀʏᴍᴇɴᴛ

ᴘʟᴀɴ: {days} ᴅᴀʏs
ᴀᴍᴏᴜɴᴛ: ₹{amount}

• ɪɴsᴛʀᴜᴄᴛɪᴏɴ 
1. sᴄᴀɴ ᴛʜᴇ ǫʀ ᴄᴏᴅᴇ ᴛᴏ ᴘᴀʏ
2. sᴇɴᴅ ᴛʜᴇ ᴇxᴀᴄᴛ ᴀᴍᴏᴜɴᴛ: ₹{amount}
3. ᴄʟɪᴄᴋ ᴏɴ sᴄʀᴇᴇɴsʜᴏᴛ ʙᴜᴛᴛᴏɴ ᴛᴏ sᴇɴᴅ sᴄʀᴇᴇɴsʜᴏᴛ ғᴏʀ ᴠᴇʀɪғɪᴄᴀᴛɪᴏɴ.

ᴡᴀʀɴɪɴɢ : ᴅᴏɴ'ᴛ ᴘᴀʏ ᴀғᴛᴇʀ 11 ᴘᴍ ᴀᴛ ɴɪɢʜᴛ ɪғ ʏᴏᴜ ᴘᴀɪᴅ ᴛʜᴀɴ ʏᴏᴜʀ ᴘʀᴇᴍɪᴜᴍ ᴡɪʟʟ ʙᴇ ᴀᴄᴛɪᴠᴇ ɪɴ ᴍᴏʀɴɪɴɢ. ɪғ ɪɴ ᴀɴʏ ᴄᴀsᴇ ᴏᴡɴᴇʀ ɪs ᴀᴄᴛɪᴠᴇ ᴛʜᴀɴ ʏᴏᴜʀ ᴘʀᴇᴍɪᴜᴍ ᴡɪʟʟ ᴀᴄᴛɪᴠᴇ sᴏᴏɴ.

━━━━━━━━━━━━━━━━━━
ᴘᴏᴡᴇʀʀᴇᴅ ʙʏ 𝗔ɴɢʟɪᴄ 𝗕ᴀʙʏ</b>"""
            
            buttons = InlineKeyboardMarkup([
                [
                    InlineKeyboardButton("sᴄʀᴇᴇɴsʜᴏᴛ", callback_data=f"send_proof_super_{days}_{amount}"),
                    InlineKeyboardButton("ᴘʀᴏᴏғ", url="https://t.me/Angle_Premium_Zone")
                ],
                [
                    InlineKeyboardButton("ᴏᴡɴᴇʀ", url=OWNER_URL),
                    InlineKeyboardButton("ᴄʜᴀɴɴᴇʟ", url=OWNER_CHANNEL)
                ],
                [
                    InlineKeyboardButton("ʙᴀᴄᴋ", callback_data="super_premium")
                ]
            ])
            
            await query.message.delete()
            await query.message.reply_photo(
                photo=qr_buffer,
                caption=caption,
                reply_markup=buttons
            )
            
            # Store user state for payment proof
            user_payment_state[user_id] = {
                "type": "super",
                "days": int(days),
                "amount": amount,
                "status": "awaiting_payment",
                "payment_method": "upi"
            }
            
        except Exception as e:
            await query.answer(f"Error generating QR: {str(e)}", show_alert=True)
    
    # ========== GIFT CARD FLOW ==========
    
    # Amazon Gift Card - Select Type
    elif data == "payment_amazon_gift":
        buttons = InlineKeyboardMarkup([
            [
                InlineKeyboardButton("ɴᴏʀᴍᴀʟ ᴘʀᴇᴍɪᴜᴍ", callback_data="gift_normal"),
                InlineKeyboardButton("sᴜᴘᴇʀ ᴘʀᴇᴍɪᴜᴍ", callback_data="gift_super")
            ],
            [
                InlineKeyboardButton("ʙᴀᴄᴋ", callback_data="premium")
            ]
        ])
        
        try:
            await query.message.edit_caption(
                caption=f"<b>ᴀᴍᴀᴢᴏɴ ɢɪғᴛ ᴄᴀʀᴅ ᴘᴀʏᴍᴇɴᴛ\n\nsᴇʟᴇᴄᴛ ʏᴏᴜʀ ᴘʀᴇᴍɪᴜᴍ ᴛʏᴘᴇ:</b>",
                reply_markup=buttons
            )
        except:
            pass
    
    # Gift Card - Normal Premium Plans
    elif data == "gift_normal":
        caption = f"""<b>ᴀᴍᴀᴢᴏɴ ɢɪғᴛ ᴄᴀʀᴅ - ɴᴏʀᴍᴀʟ ᴘʀᴇᴍɪᴜᴍ

sᴇʟᴇᴄᴛ ʏᴏᴜʀ ᴘʟᴀɴ:

• 14 ᴅᴀʏs - ₹89
• 30 ᴅᴀʏs - ₹170
• ᴄᴜsᴛᴏᴍ ᴘʟᴀɴ - ₹10/ᴅᴀʏ (ᴍɪɴ 7 ᴅᴀʏs)</b>"""
        
        buttons = InlineKeyboardMarkup([
            [
                InlineKeyboardButton("14 ᴅᴀʏs", callback_data="gift_normal_14"),
                InlineKeyboardButton("30 ᴅᴀʏs", callback_data="gift_normal_30")
            ],
            [
                InlineKeyboardButton("ᴄᴜsᴛᴏᴍ ᴘʟᴀɴ", callback_data="gift_custom_normal")
            ],
            [
                InlineKeyboardButton("ʙᴀᴄᴋ", callback_data="payment_amazon_gift")
            ]
        ])
        
        try:
            await query.message.edit_caption(caption=caption, reply_markup=buttons)
        except:
            pass
    
    # Gift Card - Super Premium Plans
    elif data == "gift_super":
        caption = f"""<b>ᴀᴍᴀᴢᴏɴ ɢɪғᴛ ᴄᴀʀᴅ - sᴜᴘᴇʀ ᴘʀᴇᴍɪᴜᴍ

sᴇʟᴇᴄᴛ ʏᴏᴜʀ ᴘʟᴀɴ:

• 15 ᴅᴀʏs - ₹150
• 30 ᴅᴀʏs - ₹260
• ᴄᴜsᴛᴏᴍ ᴘʟᴀɴ - ₹15/ᴅᴀʏ (ᴍɪɴ 7 ᴅᴀʏs)</b>"""
        
        buttons = InlineKeyboardMarkup([
            [
                InlineKeyboardButton("15 ᴅᴀʏs", callback_data="gift_super_15"),
                InlineKeyboardButton("30 ᴅᴀʏs", callback_data="gift_super_30")
            ],
            [
                InlineKeyboardButton("ᴄᴜsᴛᴏᴍ ᴘʟᴀɴ", callback_data="gift_custom_super")
            ],
            [
                InlineKeyboardButton("ʙᴀᴄᴋ", callback_data="payment_amazon_gift")
            ]
        ])
        
        try:
            await query.message.edit_caption(caption=caption, reply_markup=buttons)
        except:
            pass
    
    # Gift Card - Normal Plan Selected
    elif data.startswith("gift_normal_"):
        days = data.split("_")[2]
        amount = NORMAL_PREMIUM_PRICING.get(days, 0)
        
        caption = f"""<b>ᴀᴍᴀᴢᴏɴ ɢɪғᴛ ᴄᴀʀᴅ - ɴᴏʀᴍᴀʟ ᴘʀᴇᴍɪᴜᴍ

ᴘʟᴀɴ: {days} ᴅᴀʏs
ᴀᴍᴏᴜɴᴛ: ₹{amount}

ɪɴsᴛʀᴜᴄᴛɪᴏɴs:
1. ʙᴜʏ ᴀᴍᴀᴢᴏɴ ɢɪғᴛ ᴄᴀʀᴅ ᴏғ ₹{amount}
2. ᴄʟɪᴄᴋ "sᴇɴᴅ ᴄᴏᴅᴇ" ʙᴜᴛᴛᴏɴ
3. sᴇɴᴅ ᴛʜᴇ ɢɪғᴛ ᴄᴀʀᴅ ᴄᴏᴅᴇ ᴏʀ sᴄʀᴇᴇɴsʜᴏᴛ

ᴇxᴀᴍᴘʟᴇ: ABCD-1234-EFGH-5678</b>"""
        
        buttons = InlineKeyboardMarkup([
            [
                InlineKeyboardButton("sᴇɴᴅ ᴄᴏᴅᴇ", callback_data=f"send_gift_code_normal_{days}_{amount}"),
                InlineKeyboardButton("ᴘʀᴏᴏғ", url="https://t.me/Angle_Premium_Zone")
            ],
            [
                InlineKeyboardButton("ᴏᴡɴᴇʀ", url=OWNER_URL),
                InlineKeyboardButton("ᴄʜᴀɴɴᴇʟ", url=OWNER_CHANNEL)
            ],
            [
                InlineKeyboardButton("ʙᴀᴄᴋ", callback_data="gift_normal")
            ]
        ])
        
        try:
            await query.message.edit_caption(caption=caption, reply_markup=buttons)
        except:
            pass
        
        # Store state
        user_payment_state[user_id] = {
            "type": "normal",
            "days": int(days),
            "amount": amount,
            "status": "awaiting_gift_code",
            "payment_method": "gift_card"
        }
    
    # Gift Card - Super Plan Selected
    elif data.startswith("gift_super_"):
        days = data.split("_")[2]
        amount = SUPER_PREMIUM_PRICING.get(days, 0)
        
        caption = f"""<b>ᴀᴍᴀᴢᴏɴ ɢɪғᴛ ᴄᴀʀᴅ - sᴜᴘᴇʀ ᴘʀᴇᴍɪᴜᴍ

ᴘʟᴀɴ: {days} ᴅᴀʏs
ᴀᴍᴏᴜɴᴛ: ₹{amount}

ɪɴsᴛʀᴜᴄᴛɪᴏɴs:
1. ʙᴜʏ ᴀᴍᴀᴢᴏɴ ɢɪғᴛ ᴄᴀʀᴅ ᴏғ ₹{amount}
2. ᴄʟɪᴄᴋ "sᴇɴᴅ ᴄᴏᴅᴇ" ʙᴜᴛᴛᴏɴ
3. sᴇɴᴅ ᴛʜᴇ ɢɪғᴛ ᴄᴀʀᴅ ᴄᴏᴅᴇ ᴏʀ sᴄʀᴇᴇɴsʜᴏᴛ

ᴇxᴀᴍᴘʟᴇ: ABCD-1234-EFGH-5678</b>"""
        
        buttons = InlineKeyboardMarkup([
            [
                InlineKeyboardButton("sᴇɴᴅ ᴄᴏᴅᴇ", callback_data=f"send_gift_code_super_{days}_{amount}"),
                InlineKeyboardButton("ᴘʀᴏᴏғ", url="https://t.me/Angle_Premium_Zone")
            ],
            [
                InlineKeyboardButton("ᴏᴡɴᴇʀ", url=OWNER_URL),
                InlineKeyboardButton("ᴄʜᴀɴɴᴇʟ", url=OWNER_CHANNEL)
            ],
            [
                InlineKeyboardButton("ʙᴀᴄᴋ", callback_data="gift_super")
            ]
        ])
        
        try:
            await query.message.edit_caption(caption=caption, reply_markup=buttons)
        except:
            pass
        
        # Store state
        user_payment_state[user_id] = {
            "type": "super",
            "days": int(days),
            "amount": amount,
            "status": "awaiting_gift_code",
            "payment_method": "gift_card"
        }
    
    # Gift Card - Custom Normal
    elif data == "gift_custom_normal":
        user_payment_state[user_id] = {
            "type": "normal",
            "status": "awaiting_custom_days_gift",
            "rate": NORMAL_CUSTOM_RATE,
            "payment_method": "gift_card"
        }
        
        caption = f"""<b>ᴀᴍᴀᴢᴏɴ ɢɪғᴛ ᴄᴀʀᴅ - ᴄᴜsᴛᴏᴍ ɴᴏʀᴍᴀʟ ᴘʟᴀɴ

ʀᴀᴛᴇ: ₹{NORMAL_CUSTOM_RATE} ᴘᴇʀ ᴅᴀʏ
ᴍɪɴɪᴍᴜᴍ: 7 ᴅᴀʏs

ᴘʟᴇᴀsᴇ sᴇɴᴅ ᴛʜᴇ ɴᴜᴍʙᴇʀ ᴏғ ᴅᴀʏs ʏᴏᴜ ᴡᴀɴᴛ.

ᴇxᴀᴍᴘʟᴇ: 15</b>"""
        
        buttons = InlineKeyboardMarkup([
            [InlineKeyboardButton("ʙᴀᴄᴋ", callback_data="gift_normal")]
        ])
        
        try:
            await query.message.edit_caption(caption=caption, reply_markup=buttons)
        except:
            pass
    
    # Gift Card - Custom Super
    elif data == "gift_custom_super":
        user_payment_state[user_id] = {
            "type": "super",
            "status": "awaiting_custom_days_gift",
            "rate": SUPER_CUSTOM_RATE,
            "payment_method": "gift_card"
        }
        
        caption = f"""<b>ᴀᴍᴀᴢᴏɴ ɢɪғᴛ ᴄᴀʀᴅ - ᴄᴜsᴛᴏᴍ sᴜᴘᴇʀ ᴘʟᴀɴ

ʀᴀᴛᴇ: ₹{SUPER_CUSTOM_RATE} ᴘᴇʀ ᴅᴀʏ
ᴍɪɴɪᴍᴜᴍ: 7 ᴅᴀʏs

ᴘʟᴇᴀsᴇ sᴇɴᴅ ᴛʜᴇ ɴᴜᴍʙᴇʀ ᴏғ ᴅᴀʏs ʏᴏᴜ ᴡᴀɴᴛ.

ᴇxᴀᴍᴘʟᴇ: 15</b>"""
        
        buttons = InlineKeyboardMarkup([
            [InlineKeyboardButton("ʙᴀᴄᴋ", callback_data="gift_super")]
        ])
        
        try:
            await query.message.edit_caption(caption=caption, reply_markup=buttons)
        except:
            pass
    
    # ========== VOUCHER CARD FLOW ==========
    
    # Amazon Voucher Card - Select Type
    elif data == "payment_amazon_voucher":
        buttons = InlineKeyboardMarkup([
            [
                InlineKeyboardButton("ɴᴏʀᴍᴀʟ ᴘʀᴇᴍɪᴜᴍ", callback_data="voucher_normal"),
                InlineKeyboardButton("sᴜᴘᴇʀ ᴘʀᴇᴍɪᴜᴍ", callback_data="voucher_super")
            ],
            [
                InlineKeyboardButton("ʙᴀᴄᴋ", callback_data="premium")
            ]
        ])
        
        try:
            await query.message.edit_caption(
                caption=f"<b>ᴠᴏᴜᴄʜᴇʀ ᴄᴀʀᴅ ᴘᴀʏᴍᴇɴᴛ\n\nsᴇʟᴇᴄᴛ ʏᴏᴜʀ ᴘʀᴇᴍɪᴜᴍ ᴛʏᴘᴇ:</b>",
                reply_markup=buttons
            )
        except:
            pass
    
    # Voucher Card - Normal Premium Plans
    elif data == "voucher_normal":
        caption = f"""<b>ᴠᴏᴜᴄʜᴇʀ ᴄᴀʀᴅ - ɴᴏʀᴍᴀʟ ᴘʀᴇᴍɪᴜᴍ

sᴇʟᴇᴄᴛ ʏᴏᴜʀ ᴘʟᴀɴ:

• 14 ᴅᴀʏs - ₹89
• 30 ᴅᴀʏs - ₹170
• ᴄᴜsᴛᴏᴍ ᴘʟᴀɴ - ₹10/ᴅᴀʏ (ᴍɪɴ 7 ᴅᴀʏs)</b>"""
        
        buttons = InlineKeyboardMarkup([
            [
                InlineKeyboardButton("14 ᴅᴀʏs", callback_data="voucher_normal_14"),
                InlineKeyboardButton("30 ᴅᴀʏs", callback_data="voucher_normal_30")
            ],
            [
                InlineKeyboardButton("ᴄᴜsᴛᴏᴍ ᴘʟᴀɴ", callback_data="voucher_custom_normal")
            ],
            [
                InlineKeyboardButton("ʙᴀᴄᴋ", callback_data="payment_amazon_voucher")
            ]
        ])
        
        try:
            await query.message.edit_caption(caption=caption, reply_markup=buttons)
        except:
            pass
    
    # Voucher Card - Super Premium Plans
    elif data == "voucher_super":
        caption = f"""<b>ᴠᴏᴜᴄʜᴇʀ ᴄᴀʀᴅ - sᴜᴘᴇʀ ᴘʀᴇᴍɪᴜᴍ

sᴇʟᴇᴄᴛ ʏᴏᴜʀ ᴘʟᴀɴ:

• 15 ᴅᴀʏs - ₹150
• 30 ᴅᴀʏs - ₹260
• ᴄᴜsᴛᴏᴍ ᴘʟᴀɴ - ₹15/ᴅᴀʏ (ᴍɪɴ 7 ᴅᴀʏs)</b>"""
        
        buttons = InlineKeyboardMarkup([
            [
                InlineKeyboardButton("15 ᴅᴀʏs", callback_data="voucher_super_15"),
                InlineKeyboardButton("30 ᴅᴀʏs", callback_data="voucher_super_30")
            ],
            [
                InlineKeyboardButton("ᴄᴜsᴛᴏᴍ ᴘʟᴀɴ", callback_data="voucher_custom_super")
            ],
            [
                InlineKeyboardButton("ʙᴀᴄᴋ", callback_data="payment_amazon_voucher")
            ]
        ])
        
        try:
            await query.message.edit_caption(caption=caption, reply_markup=buttons)
        except:
            pass
    
    # Voucher Card - Normal Plan Selected
    elif data.startswith("voucher_normal_"):
        days = data.split("_")[2]
        amount = NORMAL_PREMIUM_PRICING.get(days, 0)
        
        caption = f"""<b>ᴠᴏᴜᴄʜᴇʀ ᴄᴀʀᴅ - ɴᴏʀᴍᴀʟ ᴘʀᴇᴍɪᴜᴍ

ᴘʟᴀɴ: {days} ᴅᴀʏs
ᴀᴍᴏᴜɴᴛ: ₹{amount}

ɪɴsᴛʀᴜᴄᴛɪᴏɴs:
1. ʙᴜʏ ᴠᴏᴜᴄʜᴇʀ ᴄᴀʀᴅ ᴏғ ₹{amount}
2. ᴄʟɪᴄᴋ "sᴇɴᴅ ᴄᴏᴅᴇ" ʙᴜᴛᴛᴏɴ
3. sᴇɴᴅ ᴛʜᴇ ᴠᴏᴜᴄʜᴇʀ ᴄᴏᴅᴇ ᴏʀ sᴄʀᴇᴇɴsʜᴏᴛ

ᴇxᴀᴍᴘʟᴇ: VOUCHER-1234-5678</b>"""
        
        buttons = InlineKeyboardMarkup([
            [
                InlineKeyboardButton("sᴇɴᴅ ᴄᴏᴅᴇ", callback_data=f"send_voucher_code_normal_{days}_{amount}"),
                InlineKeyboardButton("ᴘʀᴏᴏғ", url="https://t.me/Angle_Premium_Zone")
            ],
            [
                InlineKeyboardButton("ᴏᴡɴᴇʀ", url=OWNER_URL),
                InlineKeyboardButton("ᴄʜᴀɴɴᴇʟ", url=OWNER_CHANNEL)
            ],
            [
                InlineKeyboardButton("ʙᴀᴄᴋ", callback_data="voucher_normal")
            ]
        ])
        
        try:
            await query.message.edit_caption(caption=caption, reply_markup=buttons)
        except:
            pass
        
        # Store state
        user_payment_state[user_id] = {
            "type": "normal",
            "days": int(days),
            "amount": amount,
            "status": "awaiting_voucher_code",
            "payment_method": "voucher_card"
        }
    
    # Voucher Card - Super Plan Selected
    elif data.startswith("voucher_super_"):
        days = data.split("_")[2]
        amount = SUPER_PREMIUM_PRICING.get(days, 0)
        
        caption = f"""<b>ᴠᴏᴜᴄʜᴇʀ ᴄᴀʀᴅ - sᴜᴘᴇʀ ᴘʀᴇᴍɪᴜᴍ

ᴘʟᴀɴ: {days} ᴅᴀʏs
ᴀᴍᴏᴜɴᴛ: ₹{amount}

ɪɴsᴛʀᴜᴄᴛɪᴏɴs:
1. ʙᴜʏ ᴠᴏᴜᴄʜᴇʀ ᴄᴀʀᴅ ᴏғ ₹{amount}
2. ᴄʟɪᴄᴋ "sᴇɴᴅ ᴄᴏᴅᴇ" ʙᴜᴛᴛᴏɴ
3. sᴇɴᴅ ᴛʜᴇ ᴠᴏᴜᴄʜᴇʀ ᴄᴏᴅᴇ ᴏʀ sᴄʀᴇᴇɴsʜᴏᴛ

ᴇxᴀᴍᴘʟᴇ: VOUCHER-1234-5678</b>"""
        
        buttons = InlineKeyboardMarkup([
            [
                InlineKeyboardButton("sᴇɴᴅ ᴄᴏᴅᴇ", callback_data=f"send_voucher_code_super_{days}_{amount}"),
                InlineKeyboardButton("ᴘʀᴏᴏғ", url="https://t.me/Angle_Premium_Zone")
            ],
            [
                InlineKeyboardButton("ᴏᴡɴᴇʀ", url=OWNER_URL),
                InlineKeyboardButton("ᴄʜᴀɴɴᴇʟ", url=OWNER_CHANNEL)
            ],
            [
                InlineKeyboardButton("ʙᴀᴄᴋ", callback_data="voucher_super")
            ]
        ])
        
        try:
            await query.message.edit_caption(caption=caption, reply_markup=buttons)
        except:
            pass
        
        # Store state
        user_payment_state[user_id] = {
            "type": "super",
            "days": int(days),
            "amount": amount,
            "status": "awaiting_voucher_code",
            "payment_method": "voucher_card"
        }
    
    # Voucher Card - Custom Normal
    elif data == "voucher_custom_normal":
        user_payment_state[user_id] = {
            "type": "normal",
            "status": "awaiting_custom_days_voucher",
            "rate": NORMAL_CUSTOM_RATE,
            "payment_method": "voucher_card"
        }
        
        caption = f"""<b>ᴠᴏᴜᴄʜᴇʀ ᴄᴀʀᴅ - ᴄᴜsᴛᴏᴍ ɴᴏʀᴍᴀʟ ᴘʟᴀɴ

ʀᴀᴛᴇ: ₹{NORMAL_CUSTOM_RATE} ᴘᴇʀ ᴅᴀʏ
ᴍɪɴɪᴍᴜᴍ: 7 ᴅᴀʏs

ᴘʟᴇᴀsᴇ sᴇɴᴅ ᴛʜᴇ ɴᴜᴍʙᴇʀ ᴏғ ᴅᴀʏs ʏᴏᴜ ᴡᴀɴᴛ.

ᴇxᴀᴍᴘʟᴇ: 15</b>"""
        
        buttons = InlineKeyboardMarkup([
            [InlineKeyboardButton("ʙᴀᴄᴋ", callback_data="voucher_normal")]
        ])
        
        try:
            await query.message.edit_caption(caption=caption, reply_markup=buttons)
        except:
            pass
    
    # Voucher Card - Custom Super
    elif data == "voucher_custom_super":
        user_payment_state[user_id] = {
            "type": "super",
            "status": "awaiting_custom_days_voucher",
            "rate": SUPER_CUSTOM_RATE,
            "payment_method": "voucher_card"
        }
        
        caption = f"""<b>ᴠᴏᴜᴄʜᴇʀ ᴄᴀʀᴅ - ᴄᴜsᴛᴏᴍ sᴜᴘᴇʀ ᴘʟᴀɴ

ʀᴀᴛᴇ: ₹{SUPER_CUSTOM_RATE} ᴘᴇʀ ᴅᴀʏ
ᴍɪɴɪᴍᴜᴍ: 7 ᴅᴀʏs

ᴘʟᴇᴀsᴇ sᴇɴᴅ ᴛʜᴇ ɴᴜᴍʙᴇʀ ᴏғ ᴅᴀʏs ʏᴏᴜ ᴡᴀɴᴛ.

ᴇxᴀᴍᴘʟᴇ: 15</b>"""
        
        buttons = InlineKeyboardMarkup([
            [InlineKeyboardButton("ʙᴀᴄᴋ", callback_data="voucher_super")]
        ])
        
        try:
            await query.message.edit_caption(caption=caption, reply_markup=buttons)
        except:
            pass
    
    # Custom Normal Premium (UPI)
    elif data == "custom_normal":
        user_payment_state[user_id] = {
            "type": "normal",
            "status": "awaiting_custom_days",
            "rate": NORMAL_CUSTOM_RATE,
            "payment_method": "upi"
        }
        
        caption = f"""<b>ᴄᴜsᴛᴏᴍ ɴᴏʀᴍᴀʟ ᴘʀᴇᴍɪᴜᴍ ᴘʟᴀɴ

ʀᴀᴛᴇ: ₹{NORMAL_CUSTOM_RATE} ᴘᴇʀ ᴅᴀʏ
ᴍɪɴɪᴍᴜᴍ: 7 ᴅᴀʏs

ᴘʟᴇᴀsᴇ sᴇɴᴅ ᴛʜᴇ ɴᴜᴍʙᴇʀ ᴏғ ᴅᴀʏs ʏᴏᴜ ᴡᴀɴᴛ.

ᴇxᴀᴍᴘʟᴇ: 15</b>"""
        
        buttons = InlineKeyboardMarkup([
            [InlineKeyboardButton("ʙᴀᴄᴋ", callback_data="normal_premium")]
        ])
        
        try:
            await query.message.edit_caption(
                caption=caption,
                reply_markup=buttons
            )
        except:
            pass
    
    # Custom Super Premium (UPI)
    elif data == "custom_super":
        user_payment_state[user_id] = {
            "type": "super",
            "status": "awaiting_custom_days",
            "rate": SUPER_CUSTOM_RATE,
            "payment_method": "upi"
        }
        
        caption = f"""<b>ᴄᴜsᴛᴏᴍ sᴜᴘᴇʀ ᴘʀᴇᴍɪᴜᴍ ᴘʟᴀɴ

ʀᴀᴛᴇ: ₹{SUPER_CUSTOM_RATE} ᴘᴇʀ ᴅᴀʏ
ᴍɪɴɪᴍᴜᴍ: 7 ᴅᴀʏs

ᴘʟᴇᴀsᴇ sᴇɴᴅ ᴛʜᴇ ɴᴜᴍʙᴇʀ ᴏғ ᴅᴀʏs ʏᴏᴜ ᴡᴀɴᴛ.

ᴇxᴀᴍᴘʟᴇ: 15</b>"""
        
        buttons = InlineKeyboardMarkup([
            [InlineKeyboardButton("ʙᴀᴄᴋ", callback_data="super_premium")]
        ])
        
        try:
            await query.message.edit_caption(
                caption=caption,
                reply_markup=buttons
            )
        except:
            pass
    
    # Screenshot Button Handler (UPI)
    elif data.startswith("send_proof_"):
        if user_id in user_payment_state:
            state = user_payment_state[user_id]
            
            if state.get("status") == "awaiting_payment" and state.get("payment_method") == "upi":
                user_payment_state[user_id]["status"] = "awaiting_proof"
                
                await query.answer("Please send your payment screenshot now!", show_alert=True)
                
                buttons = InlineKeyboardMarkup([
                    [
                        InlineKeyboardButton("ᴏᴡɴᴇʀ", url=OWNER_URL),
                        InlineKeyboardButton("ᴄʜᴀɴɴᴇʟ", url=OWNER_CHANNEL)
                    ],
                    [
                        InlineKeyboardButton("ᴄʟᴏsᴇ", callback_data="close_screenshot_msg")
                    ]
                ])
                try:
                    sent_msg = await query.message.reply(
                        "<b>📸 ᴘʟᴇᴀsᴇ sᴇɴᴅ ʏᴏᴜʀ ᴘᴀʏᴍᴇɴᴛ sᴄʀᴇᴇɴsʜᴏᴛ ɴᴏᴡ.\n\n"
                        "ᴀғᴛᴇʀ ᴠᴇʀɪғɪᴄᴀᴛɪᴏɴ, ʏᴏᴜʀ ᴘʀᴇᴍɪᴜᴍ ᴡɪʟʟ ʙᴇ ᴀᴄᴛɪᴠᴀᴛᴇᴅ.</b>",
                        reply_markup=buttons
                    )
                    user_payment_state[user_id]["instruction_msg_id"] = sent_msg.id
                except:
                    pass
            else:
                await query.answer("Please generate QR code first!", show_alert=True)
        else:
            await query.answer("Please start payment process first!", show_alert=True)
    
    # Send Gift Code Button Handler
    elif data.startswith("send_gift_code_"):
        if user_id in user_payment_state:
            state = user_payment_state[user_id]
            
            if state.get("payment_method") == "gift_card" and state.get("status") == "awaiting_gift_code":
                user_payment_state[user_id]["status"] = "awaiting_gift_code_input"
                
                await query.answer("📝 ᴘʟᴇᴀsᴇ sᴇɴᴅ ʏᴏᴜʀ ɢɪғᴛ ᴄᴀʀᴅ ᴄᴏᴅᴇ ᴏʀ sᴄʀᴇᴇɴsʜᴏᴛ ɴᴏᴡ", show_alert=True)
                
                buttons = InlineKeyboardMarkup([
                    [
                        InlineKeyboardButton("ᴏᴡɴᴇʀ", url=OWNER_URL),
                        InlineKeyboardButton("ᴄʜᴀɴɴᴇʟ", url=OWNER_CHANNEL)
                    ],
                    [
                        InlineKeyboardButton("ᴄʟᴏsᴇ", callback_data="close")
                    ]
                ])
                
                try:
                    sent_msg = await query.message.reply(
                        "<b>📝 ᴘʟᴇᴀsᴇ sᴇɴᴅ ʏᴏᴜʀ ɢɪғᴛ ᴄᴀʀᴅ ᴄᴏᴅᴇ ᴏʀ sᴄʀᴇᴇɴsʜᴏᴛ ɴᴏᴡ.\n\n"
                        "ᴀғᴛᴇʀ ᴠᴇʀɪғɪᴄᴀᴛɪᴏɴ, ʏᴏᴜʀ ᴘʀᴇᴍɪᴜᴍ ᴡɪʟʟ ʙᴇ ᴀᴄᴛɪᴠᴀᴛᴇᴅ.</b>",
                        reply_markup=buttons
                    )
                    user_payment_state[user_id]["instruction_msg_id"] = sent_msg.id
                except:
                    pass
            else:
                await query.answer("ᴘʟᴇᴀsᴇ sᴇʟᴇᴄᴛ ᴀ ᴘʟᴀɴ ғɪʀsᴛ!", show_alert=True)
        else:
            await query.answer("ᴘʟᴇᴀsᴇ sᴛᴀʀᴛ ᴘᴀʏᴍᴇɴᴛ ᴘʀᴏᴄᴇss ғɪʀsᴛ!", show_alert=True)
    
    # Send Voucher Code Button Handler
    elif data.startswith("send_voucher_code_"):
        if user_id in user_payment_state:
            state = user_payment_state[user_id]
            
            if state.get("payment_method") == "voucher_card" and state.get("status") == "awaiting_voucher_code":
                user_payment_state[user_id]["status"] = "awaiting_voucher_code_input"
                
                await query.answer("📝 ᴘʟᴇᴀsᴇ sᴇɴᴅ ʏᴏᴜʀ ᴠᴏᴜᴄʜᴇʀ ᴄᴏᴅᴇ ᴏʀ sᴄʀᴇᴇɴsʜᴏᴛ ɴᴏᴡ", show_alert=True)
                
                buttons = InlineKeyboardMarkup([
                    [
                        InlineKeyboardButton("ᴏᴡɴᴇʀ", url=OWNER_URL),
                        InlineKeyboardButton("ᴄʜᴀɴɴᴇʟ", url=OWNER_CHANNEL)
                    ],
                    [
                        InlineKeyboardButton("ᴄʟᴏsᴇ", callback_data="close")
                    ]
                ])
                
                try:
                    sent_msg = await query.message.reply(
                        "<b>📝 ᴘʟᴇᴀsᴇ sᴇɴᴅ ʏᴏᴜʀ ᴠᴏᴜᴄʜᴇʀ ᴄᴏᴅᴇ ᴏʀ sᴄʀᴇᴇɴsʜᴏᴛ ɴᴏᴡ.\n\n"
                        "ᴀғᴛᴇʀ ᴠᴇʀɪғɪᴄᴀᴛɪᴏɴ, ʏᴏᴜʀ ᴘʀᴇᴍɪᴜᴍ ᴡɪʟʟ ʙᴇ ᴀᴄᴛɪᴠᴀᴛᴇᴅ.</b>",
                        reply_markup=buttons
                    )
                    user_payment_state[user_id]["instruction_msg_id"] = sent_msg.id
                except:
                    pass
            else:
                await query.answer("ᴘʟᴇᴀsᴇ sᴇʟᴇᴄᴛ ᴀ ᴘʟᴀɴ ғɪʀsᴛ!", show_alert=True)
        else:
            await query.answer("ᴘʟᴇᴀsᴇ sᴛᴀʀᴛ ᴘᴀʏᴍᴇɴᴛ ᴘʀᴏᴄᴇss ғɪʀsᴛ!", show_alert=True)
    
    # Close screenshot message
    elif data == "close_screenshot_msg" or data == "close":
        try:
            await query.message.delete()
        except:
            pass


# ========================================
# MESSAGE HANDLER - Custom Days Input & CODE (Text + Photo)
# ========================================

@Bot.on_message(filters.private & (filters.text | filters.photo) & ~filters.command(['start', 'referral', 'add_admin', 'restart', 'settings', 'broadcast', 'stats', 'referral']), group=-1)
async def handle_custom_days_input(client: Client, message: Message):
    """Handle custom days input and gift/voucher codes (text or photo)"""
    user_id = message.from_user.id
    
    # Check if user is in custom days flow
    if user_id in user_payment_state:
        state = user_payment_state[user_id]
        
        # Custom Days - UPI
        if state.get("status") == "awaiting_custom_days" and message.text:
            text = message.text.strip()
            
            if not text.isdigit():
                await message.reply("<b>ᴘʟᴇᴀsᴇ sᴇɴᴅ ᴀ ᴠᴀʟɪᴅ ɴᴜᴍʙᴇʀ!</b>")
                raise StopPropagation
            
            days = int(text)
            
            if days < 7:
                await message.reply("<b>ᴍɪɴɪᴍᴜᴍ 7 ᴅᴀʏs ʀᴇǫᴜɪʀᴇᴅ!</b>")
                raise StopPropagation
            
            rate = state.get("rate")
            amount = days * rate
            plan_type = state.get("type")
            
            try:
                qr_buffer = generate_upi_qr(UPI_ID, UPI_NAME, amount, f"{plan_type.title()} Premium")
                
                plan_name = "ɴᴏʀᴍᴀʟ ᴘʀᴇᴍɪᴜᴍ" if plan_type == "normal" else "sᴜᴘᴇʀ ᴘʀᴇᴍɪᴜᴍ"
                emoji = "✨" if plan_type == "normal" else "💎"
                
                caption = f"""<b>{emoji} {plan_name} ᴘᴀʏᴍᴇɴᴛ

ᴘʟᴀɴ: {days} ᴅᴀʏs (ᴄᴜsᴛᴏᴍ)
ʀᴀᴛᴇ: ₹{rate}/ᴅᴀʏ
ᴀᴍᴏᴜɴᴛ: ₹{amount}

• ɪɴsᴛʀᴜᴄᴛɪᴏɴ 
1. sᴄᴀɴ ᴛʜᴇ ǫʀ ᴄᴏᴅᴇ ᴛᴏ ᴘᴀʏ
2. sᴇɴᴅ ᴛʜᴇ ᴇxᴀᴄᴛ ᴀᴍᴏᴜɴᴛ: ₹{amount}
3. ᴄʟɪᴄᴋ ᴏɴ sᴄʀᴇᴇɴsʜᴏᴛ ʙᴜᴛᴛᴏɴ ᴛᴏ sᴇɴᴅ sᴄʀᴇᴇɴsʜᴏᴛ ғᴏʀ ᴠᴇʀɪғɪᴄᴀᴛɪᴏɴ.

ᴡᴀʀɴɪɴɢ : ᴅᴏɴ'ᴛ ᴘᴀʏ ᴀғᴛᴇʀ 11 ᴘᴍ ᴀᴛ ɴɪɢʜᴛ ɪғ ʏᴏᴜ ᴘᴀɪᴅ ᴛʜᴀɴ ʏᴏᴜʀ ᴘʀᴇᴍɪᴜᴍ ᴡɪʟʟ ʙᴇ ᴀᴄᴛɪᴠᴇ ɪɴ ᴍᴏʀɴɪɴɢ. ɪғ ɪɴ ᴀɴʏ ᴄᴀsᴇ ᴏᴡɴᴇʀ ɪs ᴀᴄᴛɪᴠᴇ ᴛʜᴀɴ ʏᴏᴜʀ ᴘʀᴇᴍɪᴜᴍ ᴡɪʟʟ ᴀᴄᴛɪᴠᴇ sᴏᴏɴ.

━━━━━━━━━━━━━━━━━━
ᴘᴏᴡᴇʀʀᴇᴅ ʙʏ 𝗔ɴɢʟɪᴄ 𝗕ᴀʙʏ</b>"""
                
                back_callback = "normal_premium" if plan_type == "normal" else "super_premium"
                
                buttons = InlineKeyboardMarkup([
                    [
                        InlineKeyboardButton("sᴄʀᴇᴇɴsʜᴏᴛ", callback_data=f"send_proof_{plan_type}_{days}_{amount}"),
                        InlineKeyboardButton("ᴘʀᴏᴏғ", url="https://t.me/Angle_Premium_Zone")
                    ],
                    [
                        InlineKeyboardButton("ᴏᴡɴᴇʀ", url=OWNER_URL),
                        InlineKeyboardButton("ᴄʜᴀɴɴᴇʟ", url=OWNER_CHANNEL)
                    ],
                    [
                        InlineKeyboardButton("ʙᴀᴄᴋ", callback_data=back_callback)
                    ]
                ])
                
                await message.reply_photo(
                    photo=qr_buffer,
                    caption=caption,
                    reply_markup=buttons
                )
                
                user_payment_state[user_id] = {
                    "type": plan_type,
                    "days": days,
                    "amount": amount,
                    "status": "awaiting_payment",
                    "payment_method": "upi"
                }
                
                raise StopPropagation
                
            except StopPropagation:
                raise
            except Exception as e:
                await message.reply(f"<b>❌ ᴇʀʀᴏʀ ɢᴇɴᴇʀᴀᴛɪɴɢ ǫʀ: {str(e)}</b>")
                raise StopPropagation
        
        # Custom Days - Gift Card
        elif state.get("status") == "awaiting_custom_days_gift" and message.text:
            text = message.text.strip()
            
            if not text.isdigit():
                await message.reply("<b>ᴘʟᴇᴀsᴇ sᴇɴᴅ ᴀ ᴠᴀʟɪᴅ ɴᴜᴍʙᴇʀ!</b>")
                raise StopPropagation
            
            days = int(text)
            
            if days < 7:
                await message.reply("<b>ᴍɪɴɪᴍᴜᴍ 7 ᴅᴀʏs ʀᴇǫᴜɪʀᴇᴅ!</b>")
                raise StopPropagation
            
            rate = state.get("rate")
            amount = days * rate
            plan_type = state.get("type")
            
            plan_name = "ɴᴏʀᴍᴀʟ ᴘʀᴇᴍɪᴜᴍ" if plan_type == "normal" else "sᴜᴘᴇʀ ᴘʀᴇᴍɪᴜᴍ"
            
            caption = f"""<b>ᴀᴍᴀᴢᴏɴ ɢɪғᴛ ᴄᴀʀᴅ - {plan_name}

ᴘʟᴀɴ: {days} ᴅᴀʏs (ᴄᴜsᴛᴏᴍ)
ʀᴀᴛᴇ: ₹{rate}/ᴅᴀʏ
ᴀᴍᴏᴜɴᴛ: ₹{amount}

ɪɴsᴛʀᴜᴄᴛɪᴏɴs:
1. ʙᴜʏ ᴀᴍᴀᴢᴏɴ ɢɪғᴛ ᴄᴀʀᴅ ᴏғ ₹{amount}
2. ᴄʟɪᴄᴋ "sᴇɴᴅ ᴄᴏᴅᴇ" ʙᴜᴛᴛᴏɴ
3. sᴇɴᴅ ᴛʜᴇ ɢɪғᴛ ᴄᴀʀᴅ ᴄᴏᴅᴇ ᴏʀ sᴄʀᴇᴇɴsʜᴏᴛ</b>"""
            
            buttons = InlineKeyboardMarkup([
                [
                    InlineKeyboardButton("sᴇɴᴅ ᴄᴏᴅᴇ", callback_data=f"send_gift_code_{plan_type}_{days}_{amount}"),
                    InlineKeyboardButton("ᴘʀᴏᴏғ", url="https://t.me/Angle_Premium_Zone")
                ],
                [
                    InlineKeyboardButton("ᴏᴡɴᴇʀ", url=OWNER_URL),
                    InlineKeyboardButton("ᴄʜᴀɴɴᴇʟ", url=OWNER_CHANNEL)
                ],
                [
                    InlineKeyboardButton("ʙᴀᴄᴋ", callback_data=f"gift_{plan_type}")
                ]
            ])
            
            await message.reply(caption, reply_markup=buttons)
            
            user_payment_state[user_id] = {
                "type": plan_type,
                "days": days,
                "amount": amount,
                "status": "awaiting_gift_code",
                "payment_method": "gift_card"
            }
            
            raise StopPropagation
        
        # Custom Days - Voucher Card
        elif state.get("status") == "awaiting_custom_days_voucher" and message.text:
            text = message.text.strip()
            
            if not text.isdigit():
                await message.reply("<b>ᴘʟᴇᴀsᴇ sᴇɴᴅ ᴀ ᴠᴀʟɪᴅ ɴᴜᴍʙᴇʀ!</b>")
                raise StopPropagation
            
            days = int(text)
            
            if days < 7:
                await message.reply("<b>ᴍɪɴɪᴍᴜᴍ 7 ᴅᴀʏs ʀᴇǫᴜɪʀᴇᴅ!</b>")
                raise StopPropagation
            
            rate = state.get("rate")
            amount = days * rate
            plan_type = state.get("type")
            
            plan_name = "ɴᴏʀᴍᴀʟ ᴘʀᴇᴍɪᴜᴍ" if plan_type == "normal" else "sᴜᴘᴇʀ ᴘʀᴇᴍɪᴜᴍ"
            
            caption = f"""<b>ᴠᴏᴜᴄʜᴇʀ ᴄᴀʀᴅ - {plan_name}

ᴘʟᴀɴ: {days} ᴅᴀʏs (ᴄᴜsᴛᴏᴍ)
ʀᴀᴛᴇ: ₹{rate}/ᴅᴀʏ
ᴀᴍᴏᴜɴᴛ: ₹{amount}

ɪɴsᴛʀᴜᴄᴛɪᴏɴs:
1. ʙᴜʏ ᴠᴏᴜᴄʜᴇʀ ᴄᴀʀᴅ ᴏғ ₹{amount}
2. ᴄʟɪᴄᴋ "sᴇɴᴅ ᴄᴏᴅᴇ" ʙᴜᴛᴛᴏɴ
3. sᴇɴᴅ ᴛʜᴇ ᴠᴏᴜᴄʜᴇʀ ᴄᴏᴅᴇ ᴏʀ sᴄʀᴇᴇɴsʜᴏᴛ</b>"""
            
            buttons = InlineKeyboardMarkup([
                [
                    InlineKeyboardButton("sᴇɴᴅ ᴄᴏᴅᴇ", callback_data=f"send_voucher_code_{plan_type}_{days}_{amount}"),
                    InlineKeyboardButton("ᴘʀᴏᴏғ", url="https://t.me/Angle_Premium_Zone")
                ],
                [
                    InlineKeyboardButton("ᴏᴡɴᴇʀ", url=OWNER_URL),
                    InlineKeyboardButton("ᴄʜᴀɴɴᴇʟ", url=OWNER_CHANNEL)
                ],
                [
                    InlineKeyboardButton("ʙᴀᴄᴋ", callback_data=f"voucher_{plan_type}")
                ]
            ])
            
            await message.reply(caption, reply_markup=buttons)
            
            user_payment_state[user_id] = {
                "type": plan_type,
                "days": days,
                "amount": amount,
                "status": "awaiting_voucher_code",
                "payment_method": "voucher_card"
            }
            
            raise StopPropagation
        
        # Gift Card Code Handler (text or photo)
        elif state.get("status") == "awaiting_gift_code_input":
            from plugins.payment_handler import handle_gift_card_code
            await handle_gift_card_code(client, message, state)
            
            raise StopPropagation
        
        # Voucher Card Code Handler (text or photo)
        elif state.get("status") == "awaiting_voucher_code_input":
            from plugins.payment_handler import handle_voucher_card_code
            await handle_voucher_card_code(client, message, state)
            
            raise StopPropagation
