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
    
    msg = f"""<blockquote>✦ ᴍᴇssᴀɢᴇ ᴍᴀɴᴀɢᴇᴍᴇɴᴛ</blockquote>

**<u>ᴄᴜʀʀᴇɴᴛ ᴍᴇssᴀɢᴇs:</u>**

**sᴛᴀʀᴛ ᴍᴇssᴀɢᴇ:**
<pre>{start_preview}</pre>

**ꜰᴏʀᴄᴇ sᴜʙ ᴍᴇssᴀɢᴇ:**
<pre>{force_preview}</pre>

**ᴄᴜsᴛᴏᴍ ᴄᴀᴘᴛɪᴏɴ:**
<pre>{caption_preview}</pre>

__ᴄʟɪᴄᴋ ʙᴇʟᴏᴡ ᴛᴏ ᴜᴘᴅᴀᴛᴇ ᴍᴇssᴀɢᴇs!__
"""
    
    reply_markup = InlineKeyboardMarkup([
        [InlineKeyboardButton('• sᴛᴀʀᴛ ᴍᴇssᴀɢᴇ •', 'update_start_msg')],
        [InlineKeyboardButton('• ꜰᴏʀᴄᴇ sᴜʙ ᴍᴇssᴀɢᴇ •', 'update_force_msg')],
        [InlineKeyboardButton('• ᴄᴜsᴛᴏᴍ ᴄᴀᴘᴛɪᴏɴ •', 'update_caption')],
        [InlineKeyboardButton('‹ ʙᴀᴄᴋ', 'settings_page_2')]
    ])
    
    await query.message.edit_text(msg, reply_markup=reply_markup)

#===============================================================#

@Client.on_callback_query(filters.regex("^update_start_msg$"), group=0)
async def update_start_msg(client: Client, query: CallbackQuery):
    user_id = query.from_user.id
    if user_id != OWNER_ID:
        return await query.answer('✗ ᴏɴʟʏ ᴏᴡɴᴇʀ ᴄᴀɴ ᴜsᴇ ᴛʜɪs!', show_alert=True)
    
    await query.answer()
    
    msg = f"""<blockquote>**ᴜᴘᴅᴀᴛᴇ sᴛᴀʀᴛ ᴍᴇssᴀɢᴇ:**</blockquote>

__sᴇɴᴅ ɴᴇᴡ sᴛᴀʀᴛ ᴍᴇssᴀɢᴇ:__

**ᴀᴠᴀɪʟᴀʙʟᴇ ᴠᴀʀɪᴀʙʟᴇs:**
• `{{mention}}` - User mention
• `{{first}}` - First name
• `{{last}}` - Last name
• `{{username}}` - Username
• `{{id}}` - User ID

**ᴛɪᴍᴇᴏᴜᴛ:** 60 seconds
**ꜰᴏʀᴍᴀᴛᴛɪɴɢ:** HTML/Markdown supported
"""
    
    await query.message.edit_text(msg)
    
    try:
        res = await client.listen(user_id=user_id, filters=filters.text, timeout=60)
        new_msg = res.text
        
        # Update in database
        await db.update_bot_setting('start_msg', new_msg)
        
        await query.message.edit_text(
            "**✓ sᴛᴀʀᴛ ᴍᴇssᴀɢᴇ ᴜᴘᴅᴀᴛᴇᴅ!**\n\n__ᴘʀᴇᴠɪᴇᴡ:__\n" + new_msg[:200],
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', 'settings_messages')]])
        )
    except ListenerTimeout:
        await query.message.edit_text(
            "**⏰ ᴛɪᴍᴇᴏᴜᴛ!**",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', 'settings_messages')]])
        )

#===============================================================#

@Client.on_callback_query(filters.regex("^update_force_msg$"), group=0)
async def update_force_msg(client: Client, query: CallbackQuery):
    user_id = query.from_user.id
    if user_id != OWNER_ID:
        return await query.answer('✗ ᴏɴʟʏ ᴏᴡɴᴇʀ ᴄᴀɴ ᴜsᴇ ᴛʜɪs!', show_alert=True)
    
    await query.answer()
    
    msg = f"""<blockquote>**ᴜᴘᴅᴀᴛᴇ ꜰᴏʀᴄᴇ sᴜʙ ᴍᴇssᴀɢᴇ:**</blockquote>

__sᴇɴᴅ ɴᴇᴡ ꜰᴏʀᴄᴇ sᴜʙsᴄʀɪᴘᴛɪᴏɴ ᴍᴇssᴀɢᴇ:__

**ᴀᴠᴀɪʟᴀʙʟᴇ ᴠᴀʀɪᴀʙʟᴇs:**
• `{{mention}}` - User mention
• `{{first}}` - First name

**ᴛɪᴍᴇᴏᴜᴛ:** 60 seconds
**ꜰᴏʀᴍᴀᴛᴛɪɴɢ:** HTML/Markdown supported
"""
    
    await query.message.edit_text(msg)
    
    try:
        res = await client.listen(user_id=user_id, filters=filters.text, timeout=60)
        new_msg = res.text
        
        # Update in database
        await db.update_bot_setting('force_msg', new_msg)
        
        await query.message.edit_text(
            "**✓ ꜰᴏʀᴄᴇ sᴜʙ ᴍᴇssᴀɢᴇ ᴜᴘᴅᴀᴛᴇᴅ!**\n\n__ᴘʀᴇᴠɪᴇᴡ:__\n" + new_msg[:200],
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', 'settings_messages')]])
        )
    except ListenerTimeout:
        await query.message.edit_text(
            "**⏰ ᴛɪᴍᴇᴏᴜᴛ!**",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', 'settings_messages')]])
        )

#===============================================================#

@Client.on_callback_query(filters.regex("^update_caption$"), group=0)
async def update_caption(client: Client, query: CallbackQuery):
    user_id = query.from_user.id
    if user_id != OWNER_ID:
        return await query.answer('✗ ᴏɴʟʏ ᴏᴡɴᴇʀ ᴄᴀɴ ᴜsᴇ ᴛʜɪs!', show_alert=True)
    
    await query.answer()
    
    msg = f"""<blockquote>**ᴜᴘᴅᴀᴛᴇ ᴄᴜsᴛᴏᴍ ᴄᴀᴘᴛɪᴏɴ:**</blockquote>

__sᴇɴᴅ ɴᴇᴡ ᴄᴜsᴛᴏᴍ ᴄᴀᴘᴛɪᴏɴ:__

**ᴀᴠᴀɪʟᴀʙʟᴇ ᴠᴀʀɪᴀʙʟᴇs:**
• `{{previouscaption}}` - Original caption
• `{{filename}}` - File name

**ᴛɪᴍᴇᴏᴜᴛ:** 60 seconds
**ꜰᴏʀᴍᴀᴛᴛɪɴɢ:** HTML/Markdown supported
"""
    
    await query.message.edit_text(msg)
    
    try:
        res = await client.listen(user_id=user_id, filters=filters.text, timeout=60)
        new_caption = res.text
        
        # Update in database
        await db.update_bot_setting('custom_caption', new_caption)
        
        await query.message.edit_text(
            "**✓ ᴄᴜsᴛᴏᴍ ᴄᴀᴘᴛɪᴏɴ ᴜᴘᴅᴀᴛᴇᴅ!**\n\n__ᴘʀᴇᴠɪᴇᴡ:__\n" + new_caption[:200],
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', 'settings_messages')]])
        )
    except ListenerTimeout:
        await query.message.edit_text(
            "**⏰ ᴛɪᴍᴇᴏᴜᴛ!**",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', 'settings_messages')]])
        )
