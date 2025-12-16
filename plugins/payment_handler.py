from pyrogram import Client, filters, StopPropagation
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from pyrogram.errors import MessageNotModified
from bot import Bot
from config import OWNER_ID, LOG_CHANNEL
from database.database import db
from database.db_premium import add_premium, is_premium_user
from database.premium_database import add_super_premium, is_super_premium_user
import qrcode
from io import BytesIO
import time

# SMALL CAPS FONT CONVERSION
def to_small_caps(text):
    """Convert text to small caps style"""
    small_caps_map = {
        'a': 'ᴀ', 'b': 'ʙ', 'c': 'ᴄ', 'd': 'ᴅ', 'e': 'ᴇ', 'f': 'ғ', 'g': 'ɢ', 'h': 'ʜ',
        'i': 'ɪ', 'j': 'ᴊ', 'k': 'ᴋ', 'l': 'ʟ', 'm': 'ᴍ', 'n': 'ɴ', 'o': 'ᴏ', 'p': 'ᴘ',
        'q': 'ǫ', 'r': 'ʀ', 's': 's', 't': 'ᴛ', 'u': 'ᴜ', 'v': 'ᴠ', 'w': 'ᴡ', 'x': 'x',
        'y': 'ʏ', 'z': 'ᴢ',
        'A': 'ᴀ', 'B': 'ʙ', 'C': 'ᴄ', 'D': 'ᴅ', 'E': 'ᴇ', 'F': 'ғ', 'G': 'ɢ', 'H': 'ʜ',
        'I': 'ɪ', 'J': 'ᴊ', 'K': 'ᴋ', 'L': 'ʟ', 'M': 'ᴍ', 'N': 'ɴ', 'O': 'ᴏ', 'P': 'ᴘ',
        'Q': 'ǫ', 'R': 'ʀ', 'S': 's', 'T': 'ᴛ', 'U': 'ᴜ', 'V': 'ᴠ', 'W': 'ᴡ', 'X': 'x',
        'Y': 'ʏ', 'Z': 'ᴢ'
    }
    return ''.join(small_caps_map.get(char, char) for char in text)


UPI_ID = "7348433876@mbk"
OWNER_URL = "https://t.me/Yae_M_Miko"
OWNER_CHANNEL = "https://t.me/+Fb4d8a2t8xE4NDBl"

from plugins.payment_state import user_payment_state


# ============== UPI SCREENSHOT HANDLER ==============

@Bot.on_message(filters.private & filters.photo, group=-2)
async def handle_payment_screenshot(client: Client, message: Message):
    """Handle UPI payment screenshot submission"""
    user_id = message.from_user.id
    
    if user_id not in user_payment_state:
        return
    
    state = user_payment_state[user_id]
    
    if state.get("status") != "awaiting_proof" or state.get("payment_method") != "upi":
        return
    
    plan_type = state['type']
    days = state['days']
    amount = state['amount']
    
    plan_name = "ɴᴏʀᴍᴀʟ ᴘʀᴇᴍɪᴜᴍ" if plan_type == "normal" else "sᴜᴘᴇʀ ᴘʀᴇᴍɪᴜᴍ"
    username = f"@{message.from_user.username}" if message.from_user.username else "None"
    
    owner_buttons = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("✅ ᴀᴘᴘʀᴏᴠᴇ", callback_data=f"approve_{user_id}_{plan_type}_{days}_{amount}"),
            InlineKeyboardButton("❌ ʀᴇᴊᴇᴄᴛ", callback_data=f"reject_{user_id}")
        ]
    ])
    
    try:
        await message.forward(OWNER_ID)
        
        await client.send_message(
            OWNER_ID,
            f"💫 <b>ᴘᴀʏᴍᴇɴᴛ ᴘʀᴏᴏғ ʀᴇᴄᴇɪᴠᴇᴅ</b>\n\n"
            f"<b>ɴᴀᴍᴇ:</b> {message.from_user.mention}\n"
            f"<b>ᴜsᴇʀ ɪᴅ:</b> <code>{user_id}</code>\n"
            f"<b>ᴜsᴇʀɴᴀᴍᴇ:</b> {username}\n\n"
            f"<b>ᴘʟᴀɴ ᴛʏᴘᴇ:</b> {plan_name}\n"
            f"<b>ᴅᴜʀᴀᴛɪᴏɴ:</b> {days} ᴅᴀʏs\n"
            f"<b>ᴀᴍᴏᴜɴᴛ:</b> ₹{amount}\n\n"
            f"ᴘʟᴇᴀsᴇ ᴠᴇʀɪғʏ ᴛʜᴇ ᴘᴀʏᴍᴇɴᴛ sᴄʀᴇᴇɴsʜᴏᴛ ᴀʙᴏᴠᴇ:",
            reply_markup=owner_buttons
        )
        
        await message.reply_text(
            f"✅ <b>ᴘᴀʏᴍᴇɴᴛ sᴄʀᴇᴇɴsʜᴏᴛ sᴜʙᴍɪᴛᴛᴇᴅ!</b>\n\n"
            f"ʏᴏᴜʀ ᴘᴀʏᴍᴇɴᴛ ɪs ᴜɴᴅᴇʀ ʀᴇᴠɪᴇᴡ.\n"
            f"ʏᴏᴜ ᴡɪʟʟ ʙᴇ ɴᴏᴛɪғɪᴇᴅ sᴏᴏɴ!",
            reply_markup=InlineKeyboardMarkup([
                [
                    InlineKeyboardButton("ᴏᴡɴᴇʀ", url=OWNER_URL),
                    InlineKeyboardButton("ᴄʜᴀɴɴᴇʟ", url=OWNER_CHANNEL)
                ]
            ])
        )
        
        if "instruction_msg_id" in state:
            try:
                await client.delete_messages(user_id, state["instruction_msg_id"])
            except:
                pass
        
        del user_payment_state[user_id]
        raise StopPropagation
        
    except StopPropagation:
        raise
    except Exception as e:
        await message.reply_text("❌ ғᴀɪʟᴇᴅ ᴛᴏ sᴜʙᴍɪᴛ sᴄʀᴇᴇɴsʜᴏᴛ. ᴘʟᴇᴀsᴇ ᴛʀʏ ᴀɢᴀɪɴ.")


# ============== GIFT CARD CODE HANDLER ==============

async def handle_gift_card_code(client: Client, message: Message, state: dict):
    """Handle gift card code submission"""
    user_id = message.from_user.id
    plan_type = state['type']
    days = state['days']
    amount = state['amount']
    
    if message.photo:
        code_display = "[Screenshot Submitted]"
        await message.forward(OWNER_ID)
    else:
        code = message.text.strip()
        code_display = f"<code>{code}</code>"
    
    plan_name = "ɴᴏʀᴍᴀʟ ᴘʀᴇᴍɪᴜᴍ" if plan_type == "normal" else "sᴜᴘᴇʀ ᴘʀᴇᴍɪᴜᴍ"
    username = f"@{message.from_user.username}" if message.from_user.username else "None"
    
    owner_buttons = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("✅ ᴀᴘᴘʀᴏᴠᴇ", callback_data=f"approve_{user_id}_{plan_type}_{days}_{amount}_gift"),
            InlineKeyboardButton("❌ ʀᴇᴊᴇᴄᴛ", callback_data=f"reject_{user_id}")
        ]
    ])
    
    try:
        if not message.photo:
            await client.send_message(
                OWNER_ID,
                f"💫 <b>ɢɪғᴛ ᴄᴀʀᴅ ᴘᴀʏᴍᴇɴᴛ ʀᴇᴄᴇɪᴠᴇᴅ</b>\n\n"
                f"<b>ɴᴀᴍᴇ:</b> {message.from_user.mention}\n"
                f"<b>ᴜsᴇʀ ɪᴅ:</b> <code>{user_id}</code>\n"
                f"<b>ᴜsᴇʀɴᴀᴍᴇ:</b> {username}\n\n"
                f"<b>ᴘʟᴀɴ ᴛʏᴘᴇ:</b> {plan_name}\n"
                f"<b>ᴅᴜʀᴀᴛɪᴏɴ:</b> {days} ᴅᴀʏs\n"
                f"<b>ᴀᴍᴏᴜɴᴛ:</b> ₹{amount}\n\n"
                f"<b>ɢɪғᴛ ᴄᴀʀᴅ ᴄᴏᴅᴇ:</b>\n{code_display}\n\n"
                f"ᴘʟᴇᴀsᴇ ᴠᴇʀɪғʏ ᴛʜᴇ ᴄᴏᴅᴇ:",
                reply_markup=owner_buttons
            )
        else:
            await client.send_message(
                OWNER_ID,
                f"💫 <b>ɢɪғᴛ ᴄᴀʀᴅ ᴘᴀʏᴍᴇɴᴛ ʀᴇᴄᴇɪᴠᴇᴅ</b>\n\n"
                f"<b>ɴᴀᴍᴇ:</b> {message.from_user.mention}\n"
                f"<b>ᴜsᴇʀ ɪᴅ:</b> <code>{user_id}</code>\n"
                f"<b>ᴜsᴇʀɴᴀᴍᴇ:</b> {username}\n\n"
                f"<b>ᴘʟᴀɴ ᴛʏᴘᴇ:</b> {plan_name}\n"
                f"<b>ᴅᴜʀᴀᴛɪᴏɴ:</b> {days} ᴅᴀʏs\n"
                f"<b>ᴀᴍᴏᴜɴᴛ:</b> ₹{amount}\n\n"
                f"<b>ɢɪғᴛ ᴄᴀʀᴅ:</b> {code_display}\n\n"
                f"ᴘʟᴇᴀsᴇ ᴠᴇʀɪғʏ ᴛʜᴇ sᴄʀᴇᴇɴsʜᴏᴛ ᴀʙᴏᴠᴇ:",
                reply_markup=owner_buttons
            )
        
        await message.reply_text(
            f"✅ <b>ɢɪғᴛ ᴄᴀʀᴅ sᴜʙᴍɪᴛᴛᴇᴅ!</b>\n\n"
            f"ʏᴏᴜʀ ᴘᴀʏᴍᴇɴᴛ ɪs ᴜɴᴅᴇʀ ʀᴇᴠɪᴇᴡ.\n"
            f"ʏᴏᴜ ᴡɪʟʟ ʙᴇ ɴᴏᴛɪғɪᴇᴅ sᴏᴏɴ!",
            reply_markup=InlineKeyboardMarkup([
                [
                    InlineKeyboardButton("ᴏᴡɴᴇʀ", url=OWNER_URL),
                    InlineKeyboardButton("ᴄʜᴀɴɴᴇʟ", url=OWNER_CHANNEL)
                ]
            ])
        )
        
        if "instruction_msg_id" in state:
            try:
                await client.delete_messages(user_id, state["instruction_msg_id"])
            except:
                pass
        
        del user_payment_state[user_id]
        
    except Exception as e:
        await message.reply_text("❌ ғᴀɪʟᴇᴅ ᴛᴏ sᴜʙᴍɪᴛ. ᴘʟᴇᴀsᴇ ᴛʀʏ ᴀɢᴀɪɴ.")


# ============== VOUCHER CARD CODE HANDLER ==============

async def handle_voucher_card_code(client: Client, message: Message, state: dict):
    """Handle voucher card code submission"""
    user_id = message.from_user.id
    plan_type = state['type']
    days = state['days']
    amount = state['amount']
    
    if message.photo:
        code_display = "[Screenshot Submitted]"
        await message.forward(OWNER_ID)
    else:
        code = message.text.strip()
        code_display = f"<code>{code}</code>"
    
    plan_name = "ɴᴏʀᴍᴀʟ ᴘʀᴇᴍɪᴜᴍ" if plan_type == "normal" else "sᴜᴘᴇʀ ᴘʀᴇᴍɪᴜᴍ"
    username = f"@{message.from_user.username}" if message.from_user.username else "None"
    
    owner_buttons = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("✅ ᴀᴘᴘʀᴏᴠᴇ", callback_data=f"approve_{user_id}_{plan_type}_{days}_{amount}_voucher"),
            InlineKeyboardButton("❌ ʀᴇᴊᴇᴄᴛ", callback_data=f"reject_{user_id}")
        ]
    ])
    
    try:
        if not message.photo:
            await client.send_message(
                OWNER_ID,
                f"💫 <b>ᴠᴏᴜᴄʜᴇʀ ᴄᴀʀᴅ ᴘᴀʏᴍᴇɴᴛ ʀᴇᴄᴇɪᴠᴇᴅ</b>\n\n"
                f"<b>ɴᴀᴍᴇ:</b> {message.from_user.mention}\n"
                f"<b>ᴜsᴇʀ ɪᴅ:</b> <code>{user_id}</code>\n"
                f"<b>ᴜsᴇʀɴᴀᴍᴇ:</b> {username}\n\n"
                f"<b>ᴘʟᴀɴ ᴛʏᴘᴇ:</b> {plan_name}\n"
                f"<b>ᴅᴜʀᴀᴛɪᴏɴ:</b> {days} ᴅᴀʏs\n"
                f"<b>ᴀᴍᴏᴜɴᴛ:</b> ₹{amount}\n\n"
                f"<b>ᴠᴏᴜᴄʜᴇʀ ᴄᴏᴅᴇ:</b>\n{code_display}\n\n"
                f"ᴘʟᴇᴀsᴇ ᴠᴇʀɪғʏ ᴛʜᴇ ᴄᴏᴅᴇ:",
                reply_markup=owner_buttons
            )
        else:
            await client.send_message(
                OWNER_ID,
                f"💫 <b>ᴠᴏᴜᴄʜᴇʀ ᴄᴀʀᴅ ᴘᴀʏᴍᴇɴᴛ ʀᴇᴄᴇɪᴠᴇᴅ</b>\n\n"
                f"<b>ɴᴀᴍᴇ:</b> {message.from_user.mention}\n"
                f"<b>ᴜsᴇʀ ɪᴅ:</b> <code>{user_id}</code>\n"
                f"<b>ᴜsᴇʀɴᴀᴍᴇ:</b> {username}\n\n"
                f"<b>ᴘʟᴀɴ ᴛʏᴘᴇ:</b> {plan_name}\n"
                f"<b>ᴅᴜʀᴀᴛɪᴏɴ:</b> {days} ᴅᴀʏs\n"
                f"<b>ᴀᴍᴏᴜɴᴛ:</b> ₹{amount}\n\n"
                f"<b>ᴠᴏᴜᴄʜᴇʀ ᴄᴀʀᴅ:</b> {code_display}\n\n"
                f"ᴘʟᴇᴀsᴇ ᴠᴇʀɪғʏ ᴛʜᴇ sᴄʀᴇᴇɴsʜᴏᴛ ᴀʙᴏᴠᴇ:",
                reply_markup=owner_buttons
            )
        
        await message.reply_text(
            f"✅ <b>ᴠᴏᴜᴄʜᴇʀ ᴄᴀʀᴅ sᴜʙᴍɪᴛᴛᴇᴅ!</b>\n\n"
            f"ʏᴏᴜʀ ᴘᴀʏᴍᴇɴᴛ ɪs ᴜɴᴅᴇʀ ʀᴇᴠɪᴇᴡ.\n"
            f"ʏᴏᴜ ᴡɪʟʟ ʙᴇ ɴᴏᴛɪғɪᴇᴅ sᴏᴏɴ!",
            reply_markup=InlineKeyboardMarkup([
                [
                    InlineKeyboardButton("ᴏᴡɴᴇʀ", url=OWNER_URL),
                    InlineKeyboardButton("ᴄʜᴀɴɴᴇʟ", url=OWNER_CHANNEL)
                ]
            ])
        )
        
        if "instruction_msg_id" in state:
            try:
                await client.delete_messages(user_id, state["instruction_msg_id"])
            except:
                pass
        
        del user_payment_state[user_id]
        
    except Exception as e:
        await message.reply_text("❌ ғᴀɪʟᴇᴅ ᴛᴏ sᴜʙᴍɪᴛ. ᴘʟᴇᴀsᴇ ᴛʀʏ ᴀɢᴀɪɴ.")


# ============== OWNER APPROVAL ==============

@Bot.on_callback_query(filters.regex(r"^approve_"))
async def approve_payment(client: Client, callback_query: CallbackQuery):
    """Owner approves payment"""
    
    if callback_query.from_user.id != OWNER_ID:
        return await callback_query.answer("ʏᴏᴜ ᴀʀᴇ ɴᴏᴛ ᴀᴜᴛʜᴏʀɪᴢᴇᴅ!", show_alert=True)
    
    await callback_query.answer("Processing payment...", show_alert=False)
    
    try:
        parts = callback_query.data.split("_")
        user_id = int(parts[1])
        plan_type = parts[2]
        days = int(parts[3])
        amount = int(parts[4])
        
        payment_mode = "UPI"
        if len(parts) > 5:
            if parts[5] == "gift":
                payment_mode = "Amazon Gift Card"
            elif parts[5] == "voucher":
                payment_mode = "Amazon Voucher Card"
        
    except Exception as e:
        await callback_query.message.reply_text(f"❌ Error: {e}")
        return
    
    try:
        if plan_type == "normal":
            expiry = await add_premium(user_id, days, 'd')
        else:
            expiry = await add_super_premium(user_id, days, 'd')
        
        plan_name = "ɴᴏʀᴍᴀʟ ᴘʀᴇᴍɪᴜᴍ" if plan_type == "normal" else "sᴜᴘᴇʀ ᴘʀᴇᴍɪᴜᴍ"
        
        # Notify user
        try:
            await client.send_message(
                user_id,
                f"🎉 <b>ᴘᴀʏᴍᴇɴᴛ ᴀᴘᴘʀᴏᴠᴇᴅ!</b>\n\n"
                f"<b>ᴘʟᴀɴ:</b> {plan_name}\n"
                f"<b>ᴅᴜʀᴀᴛɪᴏɴ:</b> {days} ᴅᴀʏs\n"
                f"<b>ᴇxᴘɪʀʏ:</b> {expiry}\n\n"
                f"ᴇɴᴊᴏʏ ʏᴏᴜʀ ᴘʀᴇᴍɪᴜᴍ ᴀᴄᴄᴇss!",
                reply_markup=InlineKeyboardMarkup([
                    [
                        InlineKeyboardButton("ᴏᴡɴᴇʀ", url=OWNER_URL),
                        InlineKeyboardButton("ᴄʜᴀɴɴᴇʟ", url=OWNER_CHANNEL)
                    ]
                ])
            )
        except:
            pass
        
        # Send to log channel
        if LOG_CHANNEL:
            try:
                bot_username = (await client.get_me()).username
                
                try:
                    user_info = await client.get_users(user_id)
                    user_name = user_info.first_name
                except:
                    user_name = "Unknown User"
                
                await client.send_message(
                    LOG_CHANNEL,
                    f"💎 <b>ɴᴇᴡ ᴘʀᴇᴍɪᴜᴍ ᴘᴀʏᴍᴇɴᴛ</b>\n\n"
                    f"<b>ʙᴏᴛ:</b> @{bot_username}\n"
                    f"<b>ᴜsᴇʀ:</b> {user_name}\n"
                    f"<b>ɪᴅ:</b> <code>{user_id}</code>\n\n"
                    f"<b>ᴘʟᴀɴ:</b> {plan_name}\n"
                    f"<b>ᴀᴍᴏᴜɴᴛ:</b> ₹{amount}\n"
                    f"<b>ᴍᴏᴅᴇ:</b> {payment_mode}\n\n"
                    f"<b>sᴛᴀᴛᴜs:</b> ✅ ᴀᴘᴘʀᴏᴠᴇᴅ\n"
                    f"<b>ᴇxᴘɪʀʏ:</b> {expiry}",
                    reply_markup=InlineKeyboardMarkup([
                        [InlineKeyboardButton("💎 ʙᴜʏ ᴘʀᴇᴍɪᴜᴍ", url=f"https://t.me/{bot_username}?start=premium")]
                    ])
                )
            except:
                pass
        
        # Update owner message
        try:
            await callback_query.message.edit_text(
                f"{callback_query.message.text}\n\n"
                f"✅ <b>ᴀᴘᴘʀᴏᴠᴇᴅ</b>\n"
                f"<b>ᴘʟᴀɴ:</b> {plan_name}\n"
                f"<b>ᴇxᴘɪʀʏ:</b> {expiry}",
                reply_markup=None
            )
        except:
            await callback_query.message.reply_text(
                f"✅ <b>ᴘᴀʏᴍᴇɴᴛ ᴀᴘᴘʀᴏᴠᴇᴅ</b>\n\n"
                f"<b>ᴜsᴇʀ:</b> <code>{user_id}</code>\n"
                f"<b>ᴘʟᴀɴ:</b> {plan_name}\n"
                f"<b>ᴇxᴘɪʀʏ:</b> {expiry}"
            )
        
    except Exception as e:
        await callback_query.message.reply_text(f"❌ ᴇʀʀᴏʀ: {str(e)}")


# ============== OWNER REJECTION ==============

@Bot.on_callback_query(filters.regex(r"^reject_"))
async def reject_payment(client: Client, callback_query: CallbackQuery):
    """Owner rejects payment"""
    
    if callback_query.from_user.id != OWNER_ID:
        return await callback_query.answer("ʏᴏᴜ ᴀʀᴇ ɴᴏᴛ ᴀᴜᴛʜᴏʀɪᴢᴇᴅ!", show_alert=True)
    
    await callback_query.answer("Rejecting...", show_alert=False)
    
    try:
        user_id = int(callback_query.data.split("_")[1])
    except:
        return
    
    try:
        await client.send_message(
            user_id,
            f"❌ <b>ᴘᴀʏᴍᴇɴᴛ ʀᴇᴊᴇᴄᴛᴇᴅ</b>\n\n"
            f"ʏᴏᴜʀ ᴘᴀʏᴍᴇɴᴛ ᴡᴀs ʀᴇᴊᴇᴄᴛᴇᴅ.\n"
            f"ᴘʟᴇᴀsᴇ ᴄᴏɴᴛᴀᴄᴛ ᴏᴡɴᴇʀ ғᴏʀ ᴅᴇᴛᴀɪʟs.",
            reply_markup=InlineKeyboardMarkup([
                [
                    InlineKeyboardButton("ᴏᴡɴᴇʀ", url=OWNER_URL),
                    InlineKeyboardButton("ᴄʜᴀɴɴᴇʟ", url=OWNER_CHANNEL)
                ]
            ])
        )
    except:
        pass
    
    try:
        await callback_query.message.edit_text(
            f"{callback_query.message.text}\n\n"
            f"❌ <b>ʀᴇᴊᴇᴄᴛᴇᴅ</b>",
            reply_markup=None
        )
    except:
        await callback_query.message.reply_text(f"❌ <b>ᴘᴀʏᴍᴇɴᴛ ʀᴇᴊᴇᴄᴛᴇᴅ</b>\n\n<b>ᴜsᴇʀ:</b> <code>{user_id}</code>")
