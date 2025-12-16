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

# ✅ FIXED: Import user_payment_state from payment_state.py
from plugins.payment_state import user_payment_state


# ============== UPI SCREENSHOT HANDLER ==============

@Bot.on_message(filters.private & filters.photo, group=-2)
async def handle_payment_screenshot(client: Client, message: Message):
    """Handle UPI payment screenshot submission"""
    user_id = message.from_user.id
    
    # Check if user is in payment state
    if user_id not in user_payment_state:
        return
    
    state = user_payment_state[user_id]
    
    # Only handle UPI screenshots
    if state.get("status") != "awaiting_proof" or state.get("payment_method") != "upi":
        return
    
    print(f"[PAYMENT] Screenshot received from user {user_id}")
    
    plan_type = state['type']
    days = state['days']
    amount = state['amount']
    
    # Forward screenshot to owner with approval buttons
    plan_name = "ɴᴏʀᴍᴀʟ ᴘʀᴇᴍɪᴜᴍ" if plan_type == "normal" else "sᴜᴘᴇʀ ᴘʀᴇᴍɪᴜᴍ"
    username = f"@{message.from_user.username}" if message.from_user.username else "None"
    
    owner_buttons = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("✅ ᴀᴘᴘʀᴏᴠᴇ", callback_data=f"approve_{user_id}_{plan_type}_{days}_{amount}"),
            InlineKeyboardButton("❌ ʀᴇᴊᴇᴄᴛ", callback_data=f"reject_{user_id}")
        ]
    ])
    
    try:
        # Forward screenshot to owner
        await message.forward(OWNER_ID)
        
        # Send payment details to owner (ORIGINAL FORMAT)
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
        
        # Notify user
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
        
        # Delete instruction message if exists
        if "instruction_msg_id" in state:
            try:
                await client.delete_messages(user_id, state["instruction_msg_id"])
            except:
                pass
        
        # Clear state
        del user_payment_state[user_id]
        print(f"[PAYMENT] User {user_id} state cleared after screenshot submission")
        
        # STOP PROPAGATION - Prevent other handlers from processing this photo
        raise StopPropagation
        
    except StopPropagation:
        raise  # Re-raise to actually stop
    except Exception as e:
        print(f"[ERROR] Failed to process screenshot: {e}")
        await message.reply_text("❌ ғᴀɪʟᴇᴅ ᴛᴏ sᴜʙᴍɪᴛ sᴄʀᴇᴇɴsʜᴏᴛ. ᴘʟᴇᴀsᴇ ᴛʀʏ ᴀɢᴀɪɴ.")


# ============== GIFT CARD CODE HANDLER (Text + Screenshot) ==============

async def handle_gift_card_code(client: Client, message: Message, state: dict):
    """Handle gift card code submission (text or screenshot)"""
    user_id = message.from_user.id
    
    plan_type = state['type']
    days = state['days']
    amount = state['amount']
    
    # Check if it's text or photo
    if message.photo:
        code_display = "[Screenshot Submitted]"
        # Forward screenshot to owner
        await message.forward(OWNER_ID)
    else:
        code = message.text.strip()
        code_display = f"<code>{code}</code>"
    
    # Forward code to owner with approval buttons
    plan_name = "ɴᴏʀᴍᴀʟ ᴘʀᴇᴍɪᴜᴍ" if plan_type == "normal" else "sᴜᴘᴇʀ ᴘʀᴇᴍɪᴜᴍ"
    username = f"@{message.from_user.username}" if message.from_user.username else "None"
    
    owner_buttons = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("✅ ᴀᴘᴘʀᴏᴠᴇ", callback_data=f"approve_{user_id}_{plan_type}_{days}_{amount}_gift"),
            InlineKeyboardButton("❌ ʀᴇᴊᴇᴄᴛ", callback_data=f"reject_{user_id}")
        ]
    ])
    
    try:
        # Send code to owner (only if text, screenshot already forwarded)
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
            # Screenshot already forwarded, just send details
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
        
        # Notify user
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
        
        # Delete instruction message if exists
        if "instruction_msg_id" in state:
            try:
                await client.delete_messages(user_id, state["instruction_msg_id"])
            except:
                pass
        
        # Clear state
        del user_payment_state[user_id]
        print(f"[PAYMENT] Gift card submitted by user {user_id}")
        
    except Exception as e:
        print(f"[ERROR] Failed to process gift card: {e}")
        await message.reply_text("❌ ғᴀɪʟᴇᴅ ᴛᴏ sᴜʙᴍɪᴛ. ᴘʟᴇᴀsᴇ ᴛʀʏ ᴀɢᴀɪɴ.")


# ============== VOUCHER CARD CODE HANDLER (Text + Screenshot) ==============

async def handle_voucher_card_code(client: Client, message: Message, state: dict):
    """Handle voucher card code submission (text or screenshot)"""
    user_id = message.from_user.id
    
    plan_type = state['type']
    days = state['days']
    amount = state['amount']
    
    # Check if it's text or photo
    if message.photo:
        code_display = "[Screenshot Submitted]"
        # Forward screenshot to owner
        await message.forward(OWNER_ID)
    else:
        code = message.text.strip()
        code_display = f"<code>{code}</code>"
    
    # Forward code to owner with approval buttons
    plan_name = "ɴᴏʀᴍᴀʟ ᴘʀᴇᴍɪᴜᴍ" if plan_type == "normal" else "sᴜᴘᴇʀ ᴘʀᴇᴍɪᴜᴍ"
    username = f"@{message.from_user.username}" if message.from_user.username else "None"
    
    owner_buttons = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("✅ ᴀᴘᴘʀᴏᴠᴇ", callback_data=f"approve_{user_id}_{plan_type}_{days}_{amount}_voucher"),
            InlineKeyboardButton("❌ ʀᴇᴊᴇᴄᴛ", callback_data=f"reject_{user_id}")
        ]
    ])
    
    try:
        # Send code to owner (only if text, screenshot already forwarded)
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
            # Screenshot already forwarded, just send details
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
        
        # Notify user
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
        
        # Delete instruction message if exists
        if "instruction_msg_id" in state:
            try:
                await client.delete_messages(user_id, state["instruction_msg_id"])
            except:
                pass
        
        # Clear state
        del user_payment_state[user_id]
        print(f"[PAYMENT] Voucher card submitted by user {user_id}")
        
    except Exception as e:
        print(f"[ERROR] Failed to process voucher card: {e}")
        await message.reply_text("❌ ғᴀɪʟᴇᴅ ᴛᴏ sᴜʙᴍɪᴛ. ᴘʟᴇᴀsᴇ ᴛʀʏ ᴀɢᴀɪɴ.")


# ============== OWNER APPROVAL/REJECTION ==============

@Bot.on_callback_query(filters.regex(r"^approve_"))
async def approve_payment(client: Client, callback_query: CallbackQuery):
    """Owner approves payment"""
    
    # ✅ DEBUG LOG
    print(f"[CALLBACK] Received: {callback_query.data}")
    print(f"[CALLBACK] From user: {callback_query.from_user.id}")
    print(f"[CALLBACK] OWNER_ID: {OWNER_ID}")
    
    if callback_query.from_user.id != OWNER_ID:
        print(f"[CALLBACK] Unauthorized access attempt")
        return await callback_query.answer("ʏᴏᴜ ᴀʀᴇ ɴᴏᴛ ᴀᴜᴛʜᴏʀɪᴢᴇᴅ!", show_alert=True)
    
    # Answer immediately to remove loading state
    await callback_query.answer("Processing payment...", show_alert=False)
    
    # Extract data
    try:
        parts = callback_query.data.split("_")
        print(f"[CALLBACK] Parts: {parts}")
        
        user_id = int(parts[1])
        plan_type = parts[2]
        days = int(parts[3])
        amount = int(parts[4])
        
        # Determine payment method
        payment_mode = "UPI"
        if len(parts) > 5:
            if parts[5] == "gift":
                payment_mode = "Amazon Gift Card"
            elif parts[5] == "voucher":
                payment_mode = "Amazon Voucher Card"
        
        print(f"[APPROVE] User: {user_id}, Plan: {plan_type}, Days: {days}, Amount: {amount}, Mode: {payment_mode}")
        
    except Exception as e:
        print(f"[ERROR] Failed to parse callback data: {e}")
        import traceback
        traceback.print_exc()
        await callback_query.message.reply_text(f"❌ Error parsing data: {e}")
        return
    
    # Add premium based on type
    try:
        if plan_type == "normal":
            print(f"[APPROVE] Adding normal premium...")
            expiry = await add_premium(user_id, days, 'd')
            
            # ✅ Verify if added
            is_added = await is_premium_user(user_id)
            print(f"[APPROVE] User {user_id} premium status: {is_added}")
            
        else:
            print(f"[APPROVE] Adding super premium...")
            expiry = await add_super_premium(user_id, days, 'd')
            
            # ✅ Verify if added
            is_added = await is_super_premium_user(user_id)
            print(f"[APPROVE] User {user_id} super premium status: {is_added}")
        
        print(f"[APPROVE] Premium added successfully! Expiry: {expiry}")
        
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
            print(f"[APPROVE] User notification sent")
        except Exception as e:
            print(f"[ERROR] Failed to notify user {user_id}: {e}")
        
        # Send to log channel
        try:
            bot_username = (await client.get_me()).username
            
            # Get user info
            try:
                user_info = await client.get_users(user_id)
                user_name = user_info.first_name
            except:
                user_name = "Unknown User"
            
            await client.send_message(
                LOG_CHANNEL,
                f"💎 <b>ɴᴇᴡ ᴘʀᴇᴍɪᴜᴍ ᴘᴀʏᴍᴇɴᴛ ʀᴇǫᴜᴇsᴛ</b>\n\n"
                f"<b>ʙᴏᴛ ɴᴀᴍᴇ:</b> {bot_username}\n"
                f"<b>ᴜsᴇʀ ɴᴀᴍᴇ:</b> {user_name}\n\n"
                f"<b>ᴘʟᴀɴ:</b> {plan_name}\n"
                f"<b>ᴀᴍᴏᴜɴᴛ:</b> ₹{amount}\n"
                f"<b>ᴘᴀʏᴍᴇɴᴛ ᴍᴏᴅᴇ:</b> {payment_mode}\n\n"
                f"<b>sᴛᴀᴛᴜs:</b> ✅ ᴀᴘᴘʀᴏᴠᴇᴅ\n"
                f"<b>ᴘʀᴇᴍɪᴜᴍ ᴀᴄᴛɪᴠᴀᴛᴇᴅ ᴜɴᴛɪʟ:</b> {expiry}\n\n"
                f"<b>ɴᴏᴛᴇ:</b> ɪғ ʏᴏᴜ ᴡᴀɴᴛ ᴛᴏ ʙᴜʏ ᴛʜᴀɴ ᴄʟɪᴄᴋ ʙᴇʟᴏᴡ ʙᴜᴛᴛᴏɴ.",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("💎 ʙᴜʏ ᴘʀᴇᴍɪᴜᴍ", url=f"https://t.me/{bot_username}?start=premium")]
                ])
            )
            print(f"[APPROVE] Log channel notification sent with payment mode: {payment_mode}")
        except Exception as e:
            print(f"[ERROR] Failed to send log: {e}")
            import traceback
            traceback.print_exc()
        
        # Update owner message
        try:
            await callback_query.message.edit_text(
                f"{callback_query.message.text}\n\n"
                f"✅ <b>sᴛᴀᴛᴜs: ᴀᴘᴘʀᴏᴠᴇᴅ</b>\n"
                f"<b>ᴘʟᴀɴ:</b> {plan_name}\n"
                f"<b>ᴜsᴇʀ:</b> {callback_query.from_user.mention}\n"
                f"<b>ᴘʀᴇᴍɪᴜᴍ ᴀᴄᴛɪᴠᴇ ᴜɴᴛɪʟ:</b> {expiry}",
                reply_markup=None
            )
            print(f"[APPROVE] Owner message updated")
        except Exception as e:
            print(f"[ERROR] Failed to update owner message: {e}")
            # Fallback: Send new message
            try:
                await callback_query.message.reply_text(
                    f"✅ <b>ᴘᴀʏᴍᴇɴᴛ ᴀᴘᴘʀᴏᴠᴇᴅ</b>\n\n"
                    f"<b>ᴘʟᴀɴ:</b> {plan_name}\n"
                    f"<b>ᴜsᴇʀ ɪᴅ:</b> <code>{user_id}</code>\n"
                    f"<b>ᴘʀᴇᴍɪᴜᴍ ᴀᴄᴛɪᴠᴇ ᴜɴᴛɪʟ:</b> {expiry}"
                )
            except:
                pass
        
    except Exception as e:
        print(f"[ERROR] Failed to approve payment: {e}")
        import traceback
        traceback.print_exc()
        await callback_query.message.reply_text(f"❌ ᴇʀʀᴏʀ: {str(e)}")


@Bot.on_callback_query(filters.regex(r"^reject_"))
async def reject_payment(client: Client, callback_query: CallbackQuery):
    """Owner rejects payment"""
    
    print(f"[CALLBACK] Reject received: {callback_query.data}")
    print(f"[CALLBACK] From user: {callback_query.from_user.id}")
    print(f"[CALLBACK] OWNER_ID: {OWNER_ID}")
    
    if callback_query.from_user.id != OWNER_ID:
        print(f"[CALLBACK] Unauthorized rejection attempt")
        return await callback_query.answer("ʏᴏᴜ ᴀʀᴇ ɴᴏᴛ ᴀᴜᴛʜᴏʀɪᴢᴇᴅ!", show_alert=True)
    
    await callback_query.answer("Rejecting payment...", show_alert=False)
    
    try:
        user_id = int(callback_query.data.split("_")[1])
        print(f"[REJECT] User: {user_id}")
    except Exception as e:
        print(f"[ERROR] Failed to parse reject data: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # Notify user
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
        print(f"[REJECT] User notification sent")
    except Exception as e:
        print(f"[ERROR] Failed to notify user {user_id}: {e}")
        import traceback
        traceback.print_exc()
    
    # Update owner message
    try:
        await callback_query.message.edit_text(
            f"{callback_query.message.text}\n\n"
            f"❌ <b>sᴛᴀᴛᴜs: ʀᴇᴊᴇᴄᴛᴇᴅ</b>\n"
            f"<b>ʀᴇᴊᴇᴄᴛᴇᴅ ʙʏ:</b> {callback_query.from_user.mention}",
            reply_markup=None
        )
        print(f"[REJECT] Owner message updated")
    except Exception as e:
        print(f"[ERROR] Failed to update rejection message: {e}")
        try:
            await callback_query.message.reply_text(
                f"❌ <b>ᴘᴀʏᴍᴇɴᴛ ʀᴇᴊᴇᴄᴛᴇᴅ</b>\n\n"
                f"<b>ᴜsᴇʀ ɪᴅ:</b> <code>{user_id}</code>"
            )
        except:
            pass
