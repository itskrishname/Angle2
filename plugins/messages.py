from pyrogram import Client, filters
from pyrogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from pyrogram.errors.pyromod import ListenerTimeout
from config import OWNER_ID
from database.database import db

#===============================================================#

@Client.on_callback_query(filters.regex("^settings_messages$"), group=0)
async def settings_messages(client: Client, query: CallbackQuery):
    user_id = query.from_user.id
    if user_id != OWNER_ID:
        return await query.answer('✗ ᴏɴʟʏ ᴏᴡɴᴇʀ ᴄᴀɴ ᴜsᴇ ᴛʜɪs!', show_alert=True)
    
    await query.answer()
    
    # Get current messages
    settings_data = await db.get_bot_settings()
    start_msg = settings_data.get('start_msg', 'ɴᴏᴛ sᴇᴛ')
    force_msg = settings_data.get('force_msg', 'ɴᴏᴛ sᴇᴛ')
    custom_caption = settings_data.get('custom_caption', 'ɴᴏᴛ sᴇᴛ')
    
    # Show preview (first 50 chars)
    start_preview = start_msg[:50] + "..." if len(start_msg) > 50 and start_msg != 'ɴᴏᴛ sᴇᴛ' else start_msg
    force_preview = force_msg[:50] + "..." if len(force_msg) > 50 and force_msg != 'ɴᴏᴛ sᴇᴛ' else force_msg
    caption_preview = custom_caption[:50] + "..." if len(custom_caption) > 50 and custom_caption != 'ɴᴏᴛ sᴇᴛ' else custom_caption
    
    msg = f"""<b>✦ ᴍᴇssᴀɢᴇ ᴍᴀɴᴀɢᴇᴍᴇɴᴛ</b>

<b>ᴄᴜʀʀᴇɴᴛ ᴍᴇssᴀɢᴇs:</b>

<b>sᴛᴀʀᴛ ᴍᴇssᴀɢᴇ:</b>
<code>{start_preview}</code>

<b>ꜰᴏʀᴄᴇ sᴜʙ ᴍᴇssᴀɢᴇ:</b>
<code>{force_preview}</code>

<b>ᴄᴜsᴛᴏᴍ ᴄᴀᴘᴛɪᴏɴ:</b>
<code>{caption_preview}</code>

<i>ᴄʟɪᴄᴋ ʙᴇʟᴏᴡ ᴛᴏ ᴜᴘᴅᴀᴛᴇ ᴍᴇssᴀɢᴇs!</i>"""
    
    reply_markup = InlineKeyboardMarkup([
        [InlineKeyboardButton('• sᴛᴀʀᴛ ᴍᴇssᴀɢᴇ •', callback_data='update_start_msg')],
        [InlineKeyboardButton('• ꜰᴏʀᴄᴇ sᴜʙ ᴍᴇssᴀɢᴇ •', callback_data='update_force_msg')],
        [InlineKeyboardButton('• ᴄᴜsᴛᴏᴍ ᴄᴀᴘᴛɪᴏɴ •', callback_data='update_caption')],
        [InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_page_2'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]
    ])
    
    await query.message.edit_text(msg, reply_markup=reply_markup)

#===============================================================#

@Client.on_callback_query(filters.regex("^update_start_msg$"), group=0)
async def update_start_msg(client: Client, query: CallbackQuery):
    user_id = query.from_user.id
    if user_id != OWNER_ID:
        return await query.answer('✗ ᴏɴʟʏ ᴏᴡɴᴇʀ ᴄᴀɴ ᴜsᴇ ᴛʜɪs!', show_alert=True)
    
    await query.answer()
    
    msg = f"""<b>ᴜᴘᴅᴀᴛᴇ sᴛᴀʀᴛ ᴍᴇssᴀɢᴇ:</b>

<i>sᴇɴᴅ ɴᴇᴡ sᴛᴀʀᴛ ᴍᴇssᴀɢᴇ:</i>

<b>ᴀᴠᴀɪʟᴀʙʟᴇ ᴠᴀʀɪᴀʙʟᴇs:</b>
• <code>{{mention}}</code> - User mention
• <code>{{first}}</code> - First name
• <code>{{last}}</code> - Last name
• <code>{{username}}</code> - Username
• <code>{{id}}</code> - User ID

<b>ᴛɪᴍᴇᴏᴜᴛ:</b> 60 seconds
<b>ꜰᴏʀᴍᴀᴛᴛɪɴɢ:</b> HTML/Markdown supported"""
    
    await query.message.edit_text(msg)
    
    try:
        res = await client.listen(query.message.chat.id, filters=filters.text, timeout=60)
        new_msg = res.text
        
        # Update in database
        await db.update_bot_setting('start_msg', new_msg)
        
        try:
            await res.delete()
        except:
            pass
        
        await query.message.edit_text(
            "<b>✓ sᴛᴀʀᴛ ᴍᴇssᴀɢᴇ ᴜᴘᴅᴀᴛᴇᴅ!</b>\n\n<i>ᴘʀᴇᴠɪᴇᴡ:</i>\n" + new_msg[:200],
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_messages'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
        )
    except ListenerTimeout:
        await query.message.edit_text(
            "<b>⏰ ᴛɪᴍᴇᴏᴜᴛ!</b>",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_messages'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
        )

#===============================================================#

@Client.on_callback_query(filters.regex("^update_force_msg$"), group=0)
async def update_force_msg(client: Client, query: CallbackQuery):
    user_id = query.from_user.id
    if user_id != OWNER_ID:
        return await query.answer('✗ ᴏɴʟʏ ᴏᴡɴᴇʀ ᴄᴀɴ ᴜsᴇ ᴛʜɪs!', show_alert=True)
    
    await query.answer()
    
    msg = f"""<b>ᴜᴘᴅᴀᴛᴇ ꜰᴏʀᴄᴇ sᴜʙ ᴍᴇssᴀɢᴇ:</b>

<i>sᴇɴᴅ ɴᴇᴡ ꜰᴏʀᴄᴇ sᴜʙsᴄʀɪᴘᴛɪᴏɴ ᴍᴇssᴀɢᴇ:</i>

<b>ᴀᴠᴀɪʟᴀʙʟᴇ ᴠᴀʀɪᴀʙʟᴇs:</b>
• <code>{{mention}}</code> - User mention
• <code>{{first}}</code> - First name

<b>ᴛɪᴍᴇᴏᴜᴛ:</b> 60 seconds
<b>ꜰᴏʀᴍᴀᴛᴛɪɴɢ:</b> HTML/Markdown supported"""
    
    await query.message.edit_text(msg)
    
    try:
        res = await client.listen(query.message.chat.id, filters=filters.text, timeout=60)
        new_msg = res.text
        
        # Update in database
        await db.update_bot_setting('force_msg', new_msg)
        
        try:
            await res.delete()
        except:
            pass
        
        await query.message.edit_text(
            "<b>✓ ꜰᴏʀᴄᴇ sᴜʙ ᴍᴇssᴀɢᴇ ᴜᴘᴅᴀᴛᴇᴅ!</b>\n\n<i>ᴘʀᴇᴠɪᴇᴡ:</i>\n" + new_msg[:200],
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_messages'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
        )
    except ListenerTimeout:
        await query.message.edit_text(
            "<b>⏰ ᴛɪᴍᴇᴏᴜᴛ!</b>",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_messages'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
        )

#===============================================================#

@Client.on_callback_query(filters.regex("^update_caption$"), group=0)
async def update_caption(client: Client, query: CallbackQuery):
    user_id = query.from_user.id
    if user_id != OWNER_ID:
        return await query.answer('✗ ᴏɴʟʏ ᴏᴡɴᴇʀ ᴄᴀɴ ᴜsᴇ ᴛʜɪs!', show_alert=True)
    
    await query.answer()
    
    msg = f"""<b>ᴜᴘᴅᴀᴛᴇ ᴄᴜsᴛᴏᴍ ᴄᴀᴘᴛɪᴏɴ:</b>

<i>sᴇɴᴅ ɴᴇᴡ ᴄᴜsᴛᴏᴍ ᴄᴀᴘᴛɪᴏɴ:</i>

<b>ᴀᴠᴀɪʟᴀʙʟᴇ ᴠᴀʀɪᴀʙʟᴇs:</b>
• <code>{{previouscaption}}</code> - Original caption
• <code>{{filename}}</code> - File name

<b>ᴛɪᴍᴇᴏᴜᴛ:</b> 60 seconds
<b>ꜰᴏʀᴍᴀᴛᴛɪɴɢ:</b> HTML/Markdown supported"""
    
    await query.message.edit_text(msg)
    
    try:
        res = await client.listen(query.message.chat.id, filters=filters.text, timeout=60)
        new_caption = res.text
        
        # Update in database
        await db.update_bot_setting('custom_caption', new_caption)
        
        try:
            await res.delete()
        except:
            pass
        
        await query.message.edit_text(
            "<b>✓ ᴄᴜsᴛᴏᴍ ᴄᴀᴘᴛɪᴏɴ ᴜᴘᴅᴀᴛᴇᴅ!</b>\n\n<i>ᴘʀᴇᴠɪᴇᴡ:</i>\n" + new_caption[:200],
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_messages'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
        )
    except ListenerTimeout:
        await query.message.edit_text(
            "<b>⏰ ᴛɪᴍᴇᴏᴜᴛ!</b>",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_messages'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
        )
