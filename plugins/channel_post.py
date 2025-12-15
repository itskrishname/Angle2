import asyncio
from pyrogram import filters, Client
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from pyrogram.errors import FloodWait

from bot import Bot
from config import *
from helper_func import encode, admin
from database.database import db
from database.premium_database import is_super_premium_user, is_premium_user

@Bot.on_message(filters.private & admin & ~filters.command(['start', 'commands','users','broadcast','batch', 'custom_batch', 'genlink','stats', 'dlt_time', 'check_dlt_time', 'dbroadcast', 'ban', 'unban', 'banlist', 'addchnl', 'delchnl', 'listchnl', 'fsub_mode', 'pbroadcast', 'add_admin', 'deladmin', 'admins', 'addpremium', 'premium_users', 'remove_premium', 'myplan', 'count', 'delreq', 'add_super_premium', 'remove_super_premium', 'super_premium_users']))
async def channel_post(client: Client, message: Message):
    user_id = message.from_user.id
    
    # ✅ FIX: Skip for owner/admins/premium when they're updating settings
    # This prevents link generation during settings updates
    admin_ids = await db.get_all_admins()
    is_admin = user_id == OWNER_ID or user_id in admin_ids
    
    # Check if premium
    is_premium = await is_premium_user(user_id)
    is_super_premium = await is_super_premium_user(user_id)
    
    # ✅ Skip link generation if admin/premium (they might be updating settings)
    # Only generate links when explicitly needed (forwarded messages)
    if not message.forward_from_chat:
        # Not a forwarded message, likely settings update
        return
    
    reply_text = await message.reply_text("Please Wait...!", quote = True)
    try:
        post_message = await message.copy(chat_id = client.db_channel.id, disable_notification=True)
    except FloodWait as e:
        await asyncio.sleep(e.x)
        post_message = await message.copy(chat_id = client.db_channel.id, disable_notification=True)
    except Exception as e:
        print(e)
        await reply_text.edit_text("Something went Wrong..!")
        return
    converted_id = post_message.id * abs(client.db_channel.id)
    string = f"get-{converted_id}"
    base64_string = await encode(string)
    link = f"https://t.me/{client.username}?start={base64_string}"

    await reply_text.edit(f"<b>Here is your link</b>\n\n{link}", disable_web_page_preview = True)
