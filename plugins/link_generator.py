#(©)Codexbotz

from pyrogram import Client, filters
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from bot import Bot
from pyrogram.types import ReplyKeyboardMarkup, ReplyKeyboardRemove
from asyncio import TimeoutError
from helper_func import encode, get_message_id, admin
import asyncio

# ✅ Import batch state from channel_post
from plugins.channel_post import batch_collection_active

@Bot.on_message(filters.private & admin & filters.command('batch'))
async def batch(client: Client, message: Message):
    user_id = message.from_user.id
    
    # ✅ Set batch mode ON for this user
    batch_collection_active[user_id] = True
    
    while True:
        try:
            first_message = await client.ask(text = "Forward the First Message from DB Channel (with Quotes)..\n\nor Send the DB Channel Post Link", chat_id = message.from_user.id, filters=(filters.forwarded | (filters.text & ~filters.forwarded)), timeout=60)
        except:
            batch_collection_active[user_id] = False  # ✅ Turn OFF on cancel
            return
        f_msg_id = await get_message_id(client, first_message)
        if f_msg_id:
            break
        else:
            await first_message.reply("❌ Error\n\nthis Forwarded Post is not from my DB Channel or this Link is taken from DB Channel", quote = True)
            continue

    while True:
        try:
            second_message = await client.ask(text = "Forward the Last Message from DB Channel (with Quotes)..\nor Send the DB Channel Post link", chat_id = message.from_user.id, filters=(filters.forwarded | (filters.text & ~filters.forwarded)), timeout=60)
        except:
            batch_collection_active[user_id] = False  # ✅ Turn OFF on cancel
            return
        s_msg_id = await get_message_id(client, second_message)
        if s_msg_id:
            break
        else:
            await second_message.reply("❌ Error\n\nthis Forwarded Post is not from my DB Channel or this Link is taken from DB Channel", quote = True)
            continue

    string = f"get-{f_msg_id * abs(client.db_channel.id)}-{s_msg_id * abs(client.db_channel.id)}"
    base64_string = await encode(string)
    link = f"https://t.me/{client.username}?start={base64_string}"
    
    # ✅ NEW LINK FORMAT
    link_message = f"""<blockquote><b>𝗔ɴɢʟᴇ 𝗕ᴀʙʏ 👠👠</b></blockquote>

<b>{link}</b>

<b>• 𝗠ᴜsᴛ 𝗝ᴏɪɴ: @Angle_Bases</b>
<b>• 𝗧𝗼𝘁𝘂𝗿𝗶𝗮𝗹: <a href="https://t.me/How_To_Take_Tokens/8"> 𝗖𝗹𝗶𝗰𝗸 𝗛𝗲𝗿𝗲 𝗧𝗼 𝗪𝗮𝘁𝗰𝗵 𝗛𝗼𝘄 𝗧𝗼 𝗧𝗮𝗸𝗲 𝗧𝗼𝗸𝗲𝗻</a>

<b>• ғᴏʟʟᴏᴡ ᴍᴇ ᴏɴ ɪɴsᴛᴀ ғᴏʀ ᴍᴏʀᴇ ᴜᴘᴅᴀᴛᴇ : https://www.instagram.com/yuki_x_miko?igsh=MWR6ZWw1am84ZmN5NA== 🔥💫⚡</b>"""
    
    reply_markup = InlineKeyboardMarkup([[InlineKeyboardButton("🔁 Share URL", url=f'https://telegram.me/share/url?url={link}')]])
    await second_message.reply_text(link_message, quote=True, reply_markup=reply_markup, disable_web_page_preview=True)
    
    # ✅ Turn OFF batch mode after completion
    batch_collection_active[user_id] = False


@Bot.on_message(filters.private & admin & filters.command('genlink'))
async def link_generator(client: Client, message: Message):
    while True:
        try:
            channel_message = await client.ask(text = "Forward Message from the DB Channel (with Quotes)..\nor Send the DB Channel Post link", chat_id = message.from_user.id, filters=(filters.forwarded | (filters.text & ~filters.forwarded)), timeout=60)
        except:
            return
        msg_id = await get_message_id(client, channel_message)
        if msg_id:
            break
        else:
            await channel_message.reply("❌ Error\n\nthis Forwarded Post is not from my DB Channel or this Link is not taken from DB Channel", quote = True)
            continue

    base64_string = await encode(f"get-{msg_id * abs(client.db_channel.id)}")
    link = f"https://t.me/{client.username}?start={base64_string}"
    
    # ✅ NEW LINK FORMAT
    link_message = f"""<blockquote><b>𝗔ɴɢʟᴇ 𝗕ᴀʙʏ 👠👠</b></blockquote>

<b>{link}</b>

<b>• 𝗠ᴜsᴛ 𝗝ᴏɪɴ: @Angle_Bases</b>
<b>• 𝗧𝗼𝘁𝘂𝗿𝗶𝗮𝗹: <a href="https://t.me/How_To_Take_Tokens/8"> 𝗖𝗹𝗶𝗰𝗸 𝗛𝗲𝗿𝗲 𝗧𝗼 𝗪𝗮𝘁𝗰𝗵 𝗛𝗼𝘄 𝗧𝗼 𝗧𝗮𝗸𝗲 𝗧𝗼𝗸𝗲𝗻</a>

<b>• ғᴏʟʟᴏᴡ ᴍᴇ ᴏɴ ɪɴsᴛᴀ ғᴏʀ ᴍᴏʀᴇ ᴜᴘᴅᴀᴛᴇ : https://www.instagram.com/yuki_x_miko?igsh=MWR6ZWw1am84ZmN5NA== 🔥💫⚡</b>"""
    
    reply_markup = InlineKeyboardMarkup([[InlineKeyboardButton("🔁 Share URL", url=f'https://telegram.me/share/url?url={link}')]])
    await channel_message.reply_text(link_message, quote=True, reply_markup=reply_markup, disable_web_page_preview=True)


@Bot.on_message(filters.private & admin & filters.command("custom_batch"))
async def custom_batch(client: Client, message: Message):
    user_id = message.from_user.id
    
    # ✅ Set batch mode ON for this user
    batch_collection_active[user_id] = True
    
    collected = []
    STOP_KEYBOARD = ReplyKeyboardMarkup([["STOP"]], resize_keyboard=True)

    await message.reply("Send all messages you want to include in batch.\n\nPress STOP when you're done.", reply_markup=STOP_KEYBOARD)

    while True:
        try:
            user_msg = await client.ask(
                chat_id=message.chat.id,
                text="Waiting for files/messages...\nPress STOP to finish.",
                timeout=60
            )
        except asyncio.TimeoutError:
            batch_collection_active[user_id] = False  # ✅ Turn OFF on timeout
            break

        if user_msg.text and user_msg.text.strip().upper() == "STOP":
            break

        try:
            sent = await user_msg.copy(client.db_channel.id, disable_notification=True)
            collected.append(sent.id)
        except Exception as e:
            await message.reply(f"❌ Failed to store a message:\n<code>{e}</code>")
            continue

    await message.reply("✅ Batch collection complete.", reply_markup=ReplyKeyboardRemove())

    if not collected:
        await message.reply("❌ No messages were added to batch.")
        batch_collection_active[user_id] = False  # ✅ Turn OFF
        return

    start_id = collected[0] * abs(client.db_channel.id)
    end_id = collected[-1] * abs(client.db_channel.id)
    string = f"get-{start_id}-{end_id}"
    base64_string = await encode(string)
    link = f"https://t.me/{client.username}?start={base64_string}"

    # ✅ NEW LINK FORMAT
    link_message = f"""<blockquote><b>𝗔ɴɢʟᴇ 𝗕ᴀʙʏ 👠👠</b></blockquote>

<b>{link}</b>

<b>• 𝗠ᴜsᴛ 𝗝ᴏɪɴ: @Angle_Bases</b>
<b>• 𝗧𝗼𝘁𝘂𝗿𝗶𝗮𝗹: <a href="https://t.me/How_To_Take_Tokens/8"> 𝗖𝗹𝗶𝗰𝗸 𝗛𝗲𝗿𝗲 𝗧𝗼 𝗪𝗮𝘁𝗰𝗵 𝗛𝗼𝘄 𝗧𝗼 𝗧𝗮𝗸𝗲 𝗧𝗼𝗸𝗲𝗻</a>

<b>• ғᴏʟʟᴏᴡ ᴍᴇ ᴏɴ ɪɴsᴛᴀ ғᴏʀ ᴍᴏʀᴇ ᴜᴘᴅᴀᴛᴇ : https://www.instagram.com/yuki_x_miko?igsh=MWR6ZWw1am84ZmN5NA== 🔥💫⚡</b>"""

    reply_markup = InlineKeyboardMarkup([[InlineKeyboardButton("🔁 Share URL", url=f'https://telegram.me/share/url?url={link}')]])
    await message.reply(link_message, reply_markup=reply_markup, disable_web_page_preview=True)
    
    # ✅ Turn OFF batch mode after completion
    batch_collection_active[user_id] = False
