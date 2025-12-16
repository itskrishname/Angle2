import asyncio
from pyrogram import filters, Client
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from pyrogram.errors import FloodWait

from bot import Bot
from config import *
from helper_func import encode, admin

# ✅ Global state to track batch mode
batch_collection_active = {}

@Bot.on_message(filters.private & admin & ~filters.command(['start', 'commands','users','broadcast','batch', 'custom_batch', 'genlink','stats', 'dlt_time', 'check_dlt_time', 'dbroadcast', 'ban', 'unban', 'banlist', 'addchnl', 'delchnl', 'listchnl', 'fsub_mode', 'pbroadcast', 'add_admin', 'deladmin', 'admins', 'addpremium', 'premium_users', 'remove_premium', 'myplan', 'count', 'delreq', 'add_super_premium', 'remove_super_premium', 'super_premium_users']))
async def channel_post(client: Client, message: Message):
    # ✅ FIX 1: Ignore empty/service messages
    if message.empty or message.service:
        return
    
    # ✅ FIX 2: Check if message has actual content
    if not (message.text or message.photo or message.video or message.document or 
            message.audio or message.voice or message.animation or message.sticker or
            message.video_note or message.poll or message.location or message.contact):
        return
    
    # ✅ FIX 3: Check if batch/custom_batch is currently active for this user
    user_id = message.from_user.id
    if batch_collection_active.get(user_id, False):
        # Batch mode is active, skip link generation
        return
    
    reply_text = await message.reply_text("Please Wait...!", quote = True)
    
    # ✅ NORMAL FLOW: Generate direct link
    try:
        post_message = await message.copy(chat_id = client.db_channel.id, disable_notification=True)
    except FloodWait as e:
        await asyncio.sleep(e.value)
        post_message = await message.copy(chat_id = client.db_channel.id, disable_notification=True)
    except Exception as e:
        print(f"[ERROR] Failed to copy message: {e}")
        await reply_text.edit_text("Something went Wrong..!")
        return
    
    converted_id = post_message.id * abs(client.db_channel.id)
    string = f"get-{converted_id}"
    base64_string = await encode(string)
    link = f"https://t.me/{client.username}?start={base64_string}"

    # ✅ NEW LINK FORMAT
    link_message = f"""<blockquote><b>𝗔ɴɢʟᴇ 𝗕ᴀʙʏ 👠👠</b></blockquote>

<b>{link}</b>

<b>• 𝗠ᴜsᴛ 𝗝ᴏɪɴ: @Angle_Bases</b>
<b>• 𝗧𝗼𝘁𝘂𝗿𝗶𝗮𝗹: <a href="https://t.me/How_To_Take_Tokens/8"> 𝗖𝗹𝗶𝗰𝗸 𝗛𝗲𝗿𝗲 𝗧𝗼 𝗪𝗮𝘁𝗰𝗵 𝗛𝗼𝘄 𝗧𝗼 𝗧𝗮𝗸𝗲 𝗧𝗼𝗸𝗲𝗻</a>

<b>• ғᴏʟʟᴏᴡ ᴍᴇ ᴏɴ ɪɴsᴛᴀ ғᴏʀ ᴍᴏʀᴇ ᴜᴘᴅᴀᴛᴇ : https://www.instagram.com/yuki_x_miko?igsh=MWR6ZWw1am84ZmN5NA== 🔥💫⚡</b>"""

    await reply_text.edit(link_message, disable_web_page_preview = True)
