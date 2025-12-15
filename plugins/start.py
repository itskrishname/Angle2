import asyncio
import os
import random
import sys
import re
import string 
import string as rohit
import time
from datetime import datetime, timedelta
from pyrogram import Client, filters, __version__
from pyrogram.enums import ParseMode, ChatAction
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery, ReplyKeyboardMarkup, ChatInviteLink, ChatPrivileges
from pyrogram.errors.exceptions.bad_request_400 import UserNotParticipant
from pyrogram.errors import FloodWait, UserIsBlocked, InputUserDeactivated, UserNotParticipant
from bot import Bot
from config import *
from helper_func import *
from database.database import *
from database.db_premium import *
from database.premium_database import is_super_premium_user, check_super_premium_plan
from pytz import timezone


BAN_SUPPORT = f"{BAN_SUPPORT}"
TUT_VID = f"{TUT_VID}"

chat_data_cache = {}
invite_links_cache = {}


def get_media_filename(msg):
    """Get filename from any media type"""
    if msg.document:
        return msg.document.file_name
    elif msg.video:
        return getattr(msg.video, 'file_name', 'video.mp4')
    elif msg.audio:
        return getattr(msg.audio, 'file_name', 'audio.mp3')
    elif msg.photo:
        return 'photo.jpg'
    elif msg.animation:
        return 'animation.gif'
    elif msg.voice:
        return 'voice.ogg'
    elif msg.video_note:
        return 'video_note.mp4'
    return None


@Bot.on_message(filters.command('start') & filters.private)
async def start_command(client: Client, message: Message):
    user_id = message.from_user.id
    id = message.from_user.id
    is_premium = await is_premium_user(id)
    is_super_premium = await is_super_premium_user(id)

    if not await db.present_user(user_id):
        try:
            await db.add_user(user_id)
        except:
            pass

    # ✅ Check if user needs to submit request (request mode channels)
    request_check = await check_request_required(client, user_id)
    if request_check:
        return await show_request_page(client, message)

    # ✅ Check normal force sub (non-request mode channels)
    if not await is_subscribed(client, user_id):
        return await not_joined(client, message)

    banned_users = await db.get_ban_users()
    if user_id in banned_users:
        return await message.reply_text(
            "<b>⛔️ You are Bᴀɴɴᴇᴅ from using this bot.</b>\n\n"
            "<i>Contact support if you think this is a mistake.</i>",
            reply_markup=InlineKeyboardMarkup(
                [[InlineKeyboardButton("Contact Support", url=BAN_SUPPORT)]]
            )
        )

    FILE_AUTO_DELETE = await db.get_del_timer()

    text = message.text
    if len(text) > 7:
        verify_status = await db.get_verify_status(id)

        admin_ids = await db.get_all_admins()
        is_admin = user_id == OWNER_ID or user_id in admin_ids

        if SHORTLINK_URL or SHORTLINK_API:
            if verify_status['is_verified'] and VERIFY_EXPIRE < (time.time() - verify_status['verified_time']):
                await db.update_verify_status(user_id, is_verified=False)

            if "verify_" in message.text:
                _, token = message.text.split("_", 1)
                if verify_status['verify_token'] != token:
                    return await message.reply("⚠️ 𝖨𝗇𝗏𝖺𝗅𝗂𝖽 𝗍𝗈𝗄𝖾𝗇. 𝖯𝗅𝖾𝖺𝗌𝖾 /start 𝖺𝗀𝖺𝗂𝗇.")

                await db.update_verify_status(id, is_verified=True, verified_time=time.time())
                current = await db.get_verify_count(id)
                await db.set_verify_count(id, current + 1)
                return await message.reply(
                    f"✅ 𝗧𝗼𝗸𝗲𝗻 𝘃𝗲𝗿𝗶𝗳𝗶𝗲𝗱! Vᴀʟɪᴅ ғᴏʀ {get_exp_time(VERIFY_EXPIRE)}"
                )

            if not verify_status['is_verified'] and not (is_premium or is_super_premium or is_admin):
                token = ''.join(random.choices(rohit.ascii_letters + rohit.digits, k=10))
                await db.update_verify_status(id, verify_token=token, link="")
                link = await get_shortlink(SHORTLINK_URL, SHORTLINK_API, f'https://telegram.dog/{client.username}?start=verify_{token}')
                btn = [
                    [InlineKeyboardButton("• ᴏᴘᴇɴ ʟɪɴᴋ •", url=link),
                     InlineKeyboardButton("• ᴛᴜᴛᴏʀɪᴀʟ •", url=TUT_VID)],
                    [InlineKeyboardButton("• ʙᴜʏ ᴘʀᴇᴍɪᴜᴍ •", callback_data="premium")]
                ]
                return await message.reply_photo(
                    photo=VERIFY_PIC,
                    caption=f"𝗬𝗼𝘂𝗿 𝘁𝗼𝗸𝗲𝗻 𝗵𝗮𝘀 𝗲𝘅𝗽𝗶𝗿𝗲𝗱. 𝗣𝗹𝗲𝗮𝘀𝗲 𝗿𝗲𝗳𝗿𝗲𝘀𝗵 𝘆𝗼𝘂𝗿 𝘁𝗼𝗸𝗲𝗻 𝘁𝗼 𝗰𝗼𝗻𝘁𝗶𝗻𝘂𝗲..\n\n<b>Tᴏᴋᴇɴ Tɪᴍᴇᴏᴜᴛ:</b> {get_exp_time(VERIFY_EXPIRE)}\n\n<b>ᴡʜᴀᴛ ɪs ᴛʜᴇ ᴛᴏᴋᴇɴ??</b>\n\nᴛʜɪs ɪs ᴀɴ ᴀᴅs ᴛᴏᴋᴇɴ. ᴘᴀssɪɴɢ ᴏɴᴇ ᴀᴅ ᴀʟʟᴏᴡs ʏᴏᴜ ᴛᴏ ᴜsᴇ ᴛʜᴇ ʙᴏᴛ ғᴏʀ {get_exp_time(VERIFY_EXPIRE)} ᴀғᴛᴇʀ ᴡʜɪᴄʜ ʏᴏᴜ ᴡɪʟʟ ʙᴇ ᴀsᴋᴇᴅ ᴛᴏ ᴘᴀss ᴛʜᴇ ᴀᴅ ᴀɢᴀɪɴ.",
                    reply_markup=InlineKeyboardMarkup(btn)
                )

        try:
            base64_string = text.split(" ", 1)[1]
        except IndexError:
            return

        string = await decode(base64_string)
        argument = string.split("-")

        ids = []
        if len(argument) == 3:
            try:
                start = int(int(argument[1]) / abs(client.db_channel.id))
                end = int(int(argument[2]) / abs(client.db_channel.id))
                ids = range(start, end + 1) if start <= end else list(range(start, end - 1, -1))
            except Exception as e:
                print(f"Error decoding IDs: {e}")
                return

        elif len(argument) == 2:
            try:
                ids = [int(int(argument[1]) / abs(client.db_channel.id))]
            except Exception as e:
                print(f"Error decoding ID: {e}")
                return

        temp_msg = await message.reply("<b>Please wait...</b>")
        try:
            messages = await get_messages(client, ids)
        except Exception as e:
            await message.reply_text("Something went wrong!")
            print(f"Error getting messages: {e}")
            return
        finally:
            await temp_msg.delete()

        settings_data = await db.get_bot_settings()
        custom_caption_db = settings_data.get('custom_caption', 'ɴᴏᴛ sᴇᴛ')
        protect_content_db = settings_data.get('protect_content', True)

        codeflix_msgs = []
        for msg in messages:
            if custom_caption_db != 'ɴᴏᴛ sᴇᴛ':
                caption_template = custom_caption_db
            elif CUSTOM_CAPTION:
                caption_template = CUSTOM_CAPTION
            else:
                caption_template = None

            if caption_template:
                filename = get_media_filename(msg)
                if filename:
                    previous_caption = msg.caption.html if msg.caption else ""
                    caption = caption_template.format(
                        previouscaption=previous_caption,
                        filename=filename
                    )
                else:
                    caption = msg.caption.html if msg.caption else ""
            else:
                caption = msg.caption.html if msg.caption else ""

            reply_markup = msg.reply_markup if DISABLE_CHANNEL_BUTTON else None

            protect_file = protect_content_db and not is_super_premium

            try:
                copied_msg = await msg.copy(
                    chat_id=message.from_user.id, 
                    caption=caption, 
                    parse_mode=ParseMode.HTML, 
                    reply_markup=reply_markup, 
                    protect_content=protect_file
                )
                codeflix_msgs.append(copied_msg)
            except FloodWait as e:
                await asyncio.sleep(e.x)
                copied_msg = await msg.copy(
                    chat_id=message.from_user.id, 
                    caption=caption, 
                    parse_mode=ParseMode.HTML, 
                    reply_markup=reply_markup, 
                    protect_content=protect_file
                )
                codeflix_msgs.append(copied_msg)
            except Exception as e:
                print(f"Failed to send message: {e}")
                pass

        if FILE_AUTO_DELETE > 0:
            notification_msg = await message.reply(
                f"<b>Tʜɪs Fɪʟᴇ ᴡɪʟʟ ʙᴇ Dᴇʟᴇᴛᴇᴅ ɪɴ  {get_exp_time(FILE_AUTO_DELETE)}. Pʟᴇᴀsᴇ sᴀᴠᴇ ᴏʀ ғᴏʀᴡᴀʀᴅ ɪᴛ ᴛᴏ ʏᴏᴜʀ sᴀᴠᴇᴅ ᴍᴇssᴀɢᴇs ʙᴇғᴏʀᴇ ɪᴛ ɢᴇᴛs Dᴇʟᴇᴛᴇᴅ.</b>"
            )

            await asyncio.sleep(FILE_AUTO_DELETE)

            for snt_msg in codeflix_msgs:    
                if snt_msg:
                    try:    
                        await snt_msg.delete()  
                    except Exception as e:
                        print(f"Error deleting message {snt_msg.id}: {e}")

            try:
                reload_url = (
                    f"https://t.me/{client.username}?start={message.command[1]}"
                    if message.command and len(message.command) > 1
                    else None
                )
                keyboard = InlineKeyboardMarkup(
                    [[InlineKeyboardButton("ɢᴇᴛ ғɪʟᴇ ᴀɢᴀɪɴ!", url=reload_url)]]
                ) if reload_url else None

                await notification_msg.edit(
                    "<b>ʏᴏᴜʀ ᴠɪᴅᴇᴏ / ꜰɪʟᴇ ɪꜱ ꜱᴜᴄᴄᴇꜱꜱꜰᴜʟʟʏ ᴅᴇʟᴇᴛᴇᴅ !!\n\nᴄʟɪᴄᴋ ʙᴇʟᴏᴡ ʙᴜᴛᴛᴏɴ ᴛᴏ ɢᴇᴛ ʏᴏᴜʀ ᴅᴇʟᴇᴛᴇᴅ ᴠɪᴅᴇᴏ / ꜰɪʟᴇ 👇</b>",
                    reply_markup=keyboard
                )
            except Exception as e:
                print(f"Error updating notification with 'Get File Again' button: {e}")
    else:
        premium_badge = ""
        if is_super_premium:
            premium_badge = "\n\n🌟 <b>SUPER PREMIUM MEMBER</b> 🌟"
        elif is_premium:
            premium_badge = "\n\n⭐ <b>PREMIUM MEMBER</b> ⭐"

        settings_data = await db.get_bot_settings()
        start_pic_db = settings_data.get('start_pic', 'ɴᴏᴛ sᴇᴛ')
        start_pic = start_pic_db if start_pic_db != 'ɴᴏᴛ sᴇᴛ' else START_PIC

        admin_ids = await db.get_all_admins()
        is_admin = user_id == OWNER_ID or user_id in admin_ids

        if is_admin:
            reply_markup = InlineKeyboardMarkup(
                [
                    [InlineKeyboardButton("• ᴄʜᴀɴɴᴇʟs •", url="https://t.me/Movies8777")],
                    [InlineKeyboardButton("⚙️ sᴇᴛᴛɪɴɢs", callback_data="settings")],
                    [InlineKeyboardButton("• ʙᴜʏ ᴘʀᴇᴍɪᴜᴍ •", callback_data="premium")],
                    [InlineKeyboardButton("• ᴄʟᴏsᴇ •", callback_data="close")]
                ]
            )
        else:
            reply_markup = InlineKeyboardMarkup(
                [
                    [InlineKeyboardButton("• ᴄʜᴀɴɴᴇʟs •", url="https://t.me/Movies8777")],
                    [InlineKeyboardButton("• ʙᴜʏ ᴘʀᴇᴍɪᴜᴍ •", callback_data="premium")],
                    [InlineKeyboardButton("• ᴄʟᴏsᴇ •", callback_data="close")]
                ]
            )

        await message.reply_photo(
            photo=start_pic,
            caption=START_MSG.format(
                first=message.from_user.first_name,
                last=message.from_user.last_name,
                username=None if not message.from_user.username else '@' + message.from_user.username,
                mention=message.from_user.mention,
                id=message.from_user.id
            ) + premium_badge,
            reply_markup=reply_markup
        )

        return


# ✅ Check if user needs to submit request (NO JOIN CHECK!)
async def check_request_required(client: Client, user_id: int):
    """Check if user needs to submit join request - NO join check, only request submission check"""
    try:
        all_channels = await db.show_channels()
        for chat_id in all_channels:
            mode = await db.get_channel_mode(chat_id)
            
            # ✅ Only check REQUEST MODE channels
            if mode == "on":
                # ✅ Check ONLY if request submitted (NO join check!)
                if not await db.req_user_exist(chat_id, user_id):
                    return True  # Request NOT submitted - BLOCK user!
        
        return False  # All requests submitted - Allow access!
    except Exception as e:
        print(f"[CHECK_REQUEST ERROR]: {e}")
        return False


# ✅ Show request submission page
async def show_request_page(client: Client, message: Message):
    """Show page to force user to submit request"""
    user_id = message.from_user.id
    buttons = []
    pending_channels = []

    try:
        all_channels = await db.show_channels()
        for chat_id in all_channels:
            mode = await db.get_channel_mode(chat_id)
            
            # ✅ Only show REQUEST MODE channels where request NOT submitted
            if mode == "on":
                if not await db.req_user_exist(chat_id, user_id):
                    try:
                        chat = await client.get_chat(chat_id)
                        # Create request link
                        link = await client.create_chat_invite_link(chat_id, creates_join_request=True)
                        buttons.append([InlineKeyboardButton(f"📝 Submit Request - {chat.title}", url=link.invite_link)])
                        pending_channels.append(chat.title)
                    except Exception as e:
                        print(f"[REQUEST PAGE ERROR] {chat_id}: {e}")
                        continue

        settings_data = await db.get_bot_settings()
        force_pic_db = settings_data.get('force_pic', 'ɴᴏᴛ sᴇᴛ')
        force_pic = force_pic_db if force_pic_db != 'ɴᴏᴛ sᴇᴛ' else FORCE_SUB_PIC

        msg = f"""<b>🔒 REQUEST SUBMISSION REQUIRED</b>

<b>You must submit join request to:</b>

{chr(10).join([f"• {ch}" for ch in pending_channels])}

<b>⚠️ How it works:</b>
1️⃣ Click the button below
2️⃣ Submit your join request
3️⃣ Use /start again to access files

<b>✅ Note:</b> You don't need to wait for approval! Just submit the request and use /start again!

<i>Files will be accessible immediately after request submission!</i>"""

        await message.reply_photo(
            photo=force_pic,
            caption=msg,
            reply_markup=InlineKeyboardMarkup(buttons)
        )
        return True

    except Exception as e:
        print(f"[SHOW_REQUEST_PAGE ERROR]: {e}")
        return False


async def not_joined(client: Client, message: Message):
    """Check only NORMAL JOIN MODE channels (not request mode)"""
    temp = await message.reply("<b><i>Checking Subscription...</i></b>")

    user_id = message.from_user.id
    buttons = []
    count = 0

    try:
        all_channels = await db.show_channels()
        for total, chat_id in enumerate(all_channels, start=1):
            mode = await db.get_channel_mode(chat_id)

            await message.reply_chat_action(ChatAction.TYPING)

            # ✅ Only check NORMAL MODE channels (not request mode)
            if mode != "on" and not await is_sub(client, user_id, chat_id):
                try:
                    chat = await client.get_chat(chat_id)
                    link = (await client.create_chat_invite_link(chat_id)).invite_link
                    buttons.append([InlineKeyboardButton(f"Join {chat.title}", url=link)])
                    count += 1
                except Exception as e:
                    print(f"[FSUB ERROR] Channel {chat_id}: {e}")
                    continue

        if count == 0:
            await temp.delete()
            return True

        settings_data = await db.get_bot_settings()
        force_pic_db = settings_data.get('force_pic', 'ɴᴏᴛ sᴇᴛ')
        force_pic = force_pic_db if force_pic_db != 'ɴᴏᴛ sᴇᴛ' else FORCE_SUB_PIC

        await temp.delete()
        await message.reply_photo(
            photo=force_pic,
            caption=FORCE_MSG.format(
                first=message.from_user.first_name,
                last=message.from_user.last_name,
                username=None if not message.from_user.username else '@' + message.from_user.username,
                mention=message.from_user.mention,
                id=message.from_user.id
            ),
            reply_markup=InlineKeyboardMarkup(buttons)
        )
        return False

    except Exception as e:
        print(f"[NOT_JOINED ERROR]: {e}")
        await temp.delete()
        return False
