from pyrogram import Client, filters
from pyrogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from pyrogram.errors.pyromod import ListenerTimeout
from pyrogram.enums import ChatMemberStatus  # ✅ Added import
from config import OWNER_ID
from database.database import db
import asyncio

#===============================================================#

@Client.on_callback_query(filters.regex("^settings_fsub$"), group=0)
async def settings_fsub(client: Client, query: CallbackQuery):
    user_id = query.from_user.id
    admin_ids = await db.get_all_admins()
    if user_id != OWNER_ID and user_id not in admin_ids:
        return await query.answer('✗ ᴏɴʟʏ ᴀᴅᴍɪɴs ᴄᴀɴ ᴜsᴇ ᴛʜɪs!', show_alert=True)
    
    await query.answer()
    
    channels = await db.show_channels()
    
    if channels:
        channel_list = []
        for ch_id in channels:
            try:
                chat = await client.get_chat(ch_id)
                mode = await db.get_channel_mode(ch_id)
                request_status = "✓ ʀᴇǫᴜᴇsᴛ" if mode == "on" else "✗ ʀᴇǫᴜᴇsᴛ"
                channel_list.append(f"• <code>{chat.title}</code> (<code>{ch_id}</code>) - {request_status}")
            except:
                channel_list.append(f"• <code>{ch_id}</code> - ᴜɴᴀᴠᴀɪʟᴀʙʟᴇ")
        
        channels_display = "\n".join(channel_list)
    else:
        channels_display = "<i>ɴᴏ ꜰᴏʀᴄᴇ sᴜʙsᴄʀɪᴘᴛɪᴏɴ ᴄʜᴀɴɴᴇʟs ᴄᴏɴғɪɢᴜʀᴇᴅ</i>"
    
    msg = f"""<b>✦ ꜰᴏʀᴄᴇ sᴜʙsᴄʀɪᴘᴛɪᴏɴ sᴇᴛᴛɪɴɢs</b>

<b>ᴄᴏɴғɪɢᴜʀᴇᴅ ᴄʜᴀɴɴᴇʟs:</b>
{channels_display}

<i>ᴄʟɪᴄᴋ ʙᴇʟᴏᴡ ᴛᴏ ᴍᴀɴᴀɢᴇ ꜰsᴜʙ ᴄʜᴀɴɴᴇʟs!</i>"""
    
    reply_markup = InlineKeyboardMarkup([
        [InlineKeyboardButton('➕ ᴀᴅᴅ ᴄʜᴀɴɴᴇʟ', callback_data='add_fsub_channel')],
        [InlineKeyboardButton('➖ ʀᴇᴍᴏᴠᴇ ᴄʜᴀɴɴᴇʟ', callback_data='remove_fsub_channel')],
        [InlineKeyboardButton('🔄 ᴛᴏɢɢʟᴇ ʀᴇǫᴜᴇsᴛ', callback_data='toggle_fsub_mode')],
        [InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]
    ])
    
    await query.message.edit_text(msg, reply_markup=reply_markup)

#===============================================================#

@Client.on_callback_query(filters.regex("^add_fsub_channel$"), group=0)
async def add_fsub_channel(client: Client, query: CallbackQuery):
    user_id = query.from_user.id
    admin_ids = await db.get_all_admins()
    if user_id != OWNER_ID and user_id not in admin_ids:
        return await query.answer('✗ ᴏɴʟʏ ᴀᴅᴍɪɴs ᴄᴀɴ ᴜsᴇ ᴛʜɪs!', show_alert=True)
    
    await query.answer()
    
    msg = """<b>➕ ᴀᴅᴅ ꜰsᴜʙ ᴄʜᴀɴɴᴇʟ</b>

<i>sᴇɴᴅ ᴄʜᴀɴɴᴇʟ ID:</i>

<b>ꜰᴏʀᴍᴀᴛ:</b> <code>-100xxxxxxxxxx</code>

<b>ɴᴏᴛᴇ:</b> Bot must be admin in the channel!

<b>ᴛɪᴍᴇᴏᴜᴛ:</b> 60 seconds"""
    
    await query.message.edit_text(msg)
    
    try:
        res = await client.listen(query.message.chat.id, filters=filters.text, timeout=60)
        channel_id_text = res.text.strip()
        
        try:
            channel_id = int(channel_id_text)
        except:
            await res.delete()
            return await query.message.edit_text(
                "<b>✗ ɪɴᴠᴀʟɪᴅ ᴄʜᴀɴɴᴇʟ ID!</b>",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_fsub'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
            )
        
        all_channels = await db.show_channels()
        if channel_id in all_channels:
            await res.delete()
            return await query.message.edit_text(
                "<b>✗ ᴄʜᴀɴɴᴇʟ ᴀʟʀᴇᴀᴅʏ ᴀᴅᴅᴇᴅ!</b>",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_fsub'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
            )
        
        try:
            chat = await client.get_chat(channel_id)
            bot_member = await client.get_chat_member(channel_id, client.me.id)
            
            # ✅ Fixed: Use proper ChatMemberStatus enum
            if bot_member.status not in [ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.OWNER]:
                await res.delete()
                return await query.message.edit_text(
                    "<b>✗ ʙᴏᴛ ɪs ɴᴏᴛ ᴀᴅᴍɪɴ ɪɴ ᴛʜɪs ᴄʜᴀɴɴᴇʟ!</b>",
                    reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_fsub'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
                )
            
            await db.add_channel(channel_id)
            
            await res.delete()
            await query.message.edit_text(
                f"<b>✅ ᴄʜᴀɴɴᴇʟ ᴀᴅᴅᴇᴅ!</b>\n\n<b>ɴᴀᴍᴇ:</b> <code>{chat.title}</code>\n<b>ID:</b> <code>{channel_id}</code>",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_fsub'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
            )
        except Exception as e:
            await res.delete()
            await query.message.edit_text(
                f"<b>✗ ᴇʀʀᴏʀ:</b> <code>{str(e)}</code>",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_fsub'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
            )
    except ListenerTimeout:
        await query.message.edit_text("<b>⏰ ᴛɪᴍᴇᴏᴜᴛ! ʀᴇᴛᴜʀɴɪɴɢ ᴛᴏ sᴇᴛᴛɪɴɢs...</b>")
        await asyncio.sleep(2)
        await settings_fsub(client, query)

#===============================================================#

@Client.on_callback_query(filters.regex("^remove_fsub_channel$"), group=0)
async def remove_fsub_channel(client: Client, query: CallbackQuery):
    user_id = query.from_user.id
    admin_ids = await db.get_all_admins()
    if user_id != OWNER_ID and user_id not in admin_ids:
        return await query.answer('✗ ᴏɴʟʏ ᴀᴅᴍɪɴs ᴄᴀɴ ᴜsᴇ ᴛʜɪs!', show_alert=True)
    
    await query.answer()
    
    msg = """<b>➖ ʀᴇᴍᴏᴠᴇ ꜰsᴜʙ ᴄʜᴀɴɴᴇʟ</b>

<i>sᴇɴᴅ ᴄʜᴀɴɴᴇʟ ID ᴛᴏ ʀᴇᴍᴏᴠᴇ:</i>

<b>ꜰᴏʀᴍᴀᴛ:</b> <code>-100xxxxxxxxxx</code>
<b>ᴏʀ sᴇɴᴅ:</b> <code>all</code> (ᴛᴏ ʀᴇᴍᴏᴠᴇ ᴀʟʟ)

<b>ᴛɪᴍᴇᴏᴜᴛ:</b> 60 seconds"""
    
    await query.message.edit_text(msg)
    
    try:
        res = await client.listen(query.message.chat.id, filters=filters.text, timeout=60)
        input_text = res.text.strip()
        
        all_channels = await db.show_channels()
        
        if input_text.lower() == "all":
            if not all_channels:
                await res.delete()
                return await query.message.edit_text(
                    "<b>✗ ɴᴏ ᴄʜᴀɴɴᴇʟs ᴛᴏ ʀᴇᴍᴏᴠᴇ!</b>",
                    reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_fsub'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
                )
            
            for ch_id in all_channels:
                await db.rem_channel(ch_id)
            
            await res.delete()
            await query.message.edit_text(
                f"<b>✅ ʀᴇᴍᴏᴠᴇᴅ ᴀʟʟ {len(all_channels)} ᴄʜᴀɴɴᴇʟs!</b>",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_fsub'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
            )
        else:
            try:
                channel_id = int(input_text)
            except:
                await res.delete()
                return await query.message.edit_text(
                    "<b>✗ ɪɴᴠᴀʟɪᴅ ᴄʜᴀɴɴᴇʟ ID!</b>",
                    reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_fsub'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
                )
            
            if channel_id not in all_channels:
                await res.delete()
                return await query.message.edit_text(
                    "<b>✗ ᴄʜᴀɴɴᴇʟ ɴᴏᴛ ɪɴ ꜰsᴜʙ ʟɪsᴛ!</b>",
                    reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_fsub'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
                )
            
            await db.rem_channel(channel_id)
            
            await res.delete()
            await query.message.edit_text(
                f"<b>✅ ᴄʜᴀɴɴᴇʟ ʀᴇᴍᴏᴠᴇᴅ!</b>\n\n<b>ID:</b> <code>{channel_id}</code>",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_fsub'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
            )
    except ListenerTimeout:
        await query.message.edit_text("<b>⏰ ᴛɪᴍᴇᴏᴜᴛ! ʀᴇᴛᴜʀɴɪɴɢ ᴛᴏ sᴇᴛᴛɪɴɢs...</b>")
        await asyncio.sleep(2)
        await settings_fsub(client, query)

#===============================================================#

@Client.on_callback_query(filters.regex("^toggle_fsub_mode$"), group=0)
async def toggle_fsub_mode(client: Client, query: CallbackQuery):
    user_id = query.from_user.id
    admin_ids = await db.get_all_admins()
    if user_id != OWNER_ID and user_id not in admin_ids:
        return await query.answer('✗ ᴏɴʟʏ ᴀᴅᴍɪɴs ᴄᴀɴ ᴜsᴇ ᴛʜɪs!', show_alert=True)
    
    await query.answer()
    
    msg = """<b>🔄 ᴛᴏɢɢʟᴇ ʀᴇǫᴜᴇsᴛ ᴍᴏᴅᴇ</b>

<i>sᴇɴᴅ ᴄʜᴀɴɴᴇʟ ID:</i>

<b>ꜰᴏʀᴍᴀᴛ:</b> <code>-100xxxxxxxxxx</code>

<b>ɴᴏᴛᴇ:</b> This will toggle request mode on/off

<b>ᴛɪᴍᴇᴏᴜᴛ:</b> 60 seconds"""
    
    await query.message.edit_text(msg)
    
    try:
        res = await client.listen(query.message.chat.id, filters=filters.text, timeout=60)
        channel_id_text = res.text.strip()
        
        try:
            channel_id = int(channel_id_text)
        except:
            await res.delete()
            return await query.message.edit_text(
                "<b>✗ ɪɴᴠᴀʟɪᴅ ᴄʜᴀɴɴᴇʟ ID!</b>",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_fsub'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
            )
        
        all_channels = await db.show_channels()
        if channel_id not in all_channels:
            await res.delete()
            return await query.message.edit_text(
                "<b>✗ ᴄʜᴀɴɴᴇʟ ɴᴏᴛ ɪɴ ꜰsᴜʙ ʟɪsᴛ!</b>",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_fsub'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
            )
        
        current_mode = await db.get_channel_mode(channel_id)
        new_mode = "off" if current_mode == "on" else "on"
        
        await db.set_channel_mode(channel_id, new_mode)
        
        await res.delete()
        mode_text = "ᴇɴᴀʙʟᴇᴅ ✓" if new_mode == "on" else "ᴅɪsᴀʙʟᴇᴅ ✗"
        await query.message.edit_text(
            f"<b>✅ ʀᴇǫᴜᴇsᴛ ᴍᴏᴅᴇ {mode_text}</b>\n\n<b>ᴄʜᴀɴɴᴇʟ ID:</b> <code>{channel_id}</code>",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_fsub'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
        )
    except ListenerTimeout:
        await query.message.edit_text("<b>⏰ ᴛɪᴍᴇᴏᴜᴛ! ʀᴇᴛᴜʀɴɪɴɢ ᴛᴏ sᴇᴛᴛɪɴɢs...</b>")
        await asyncio.sleep(2)
        await settings_fsub(client, query)
