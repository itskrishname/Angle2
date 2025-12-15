from pyrogram import Client, filters
from pyrogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from pyrogram.errors.pyromod import ListenerTimeout
from config import OWNER_ID
from database.database import db

#===============================================================#

@Client.on_callback_query(filters.regex("^settings_photos$"), group=0)
async def settings_photos(client: Client, query: CallbackQuery):
    user_id = query.from_user.id
    if user_id != OWNER_ID:
        return await query.answer('✗ ᴏɴʟʏ ᴏᴡɴᴇʀ ᴄᴀɴ ᴜsᴇ ᴛʜɪs!', show_alert=True)
    
    await query.answer()
    
    # Get current photo URLs
    settings_data = await db.get_bot_settings()
    start_pic = settings_data.get('start_pic', 'ɴᴏᴛ sᴇᴛ')
    force_pic = settings_data.get('force_pic', 'ɴᴏᴛ sᴇᴛ')
    verify_pic = settings_data.get('verify_pic', 'ɴᴏᴛ sᴇᴛ')
    qr_pic = settings_data.get('qr_pic', 'ɴᴏᴛ sᴇᴛ')
    
    # Check status
    start_status = "✓ sᴇᴛ" if start_pic != 'ɴᴏᴛ sᴇᴛ' else "✗ ɴᴏᴛ sᴇᴛ"
    force_status = "✓ sᴇᴛ" if force_pic != 'ɴᴏᴛ sᴇᴛ' else "✗ ɴᴏᴛ sᴇᴛ"
    verify_status = "✓ sᴇᴛ" if verify_pic != 'ɴᴏᴛ sᴇᴛ' else "✗ ɴᴏᴛ sᴇᴛ"
    qr_status = "✓ sᴇᴛ" if qr_pic != 'ɴᴏᴛ sᴇᴛ' else "✗ ɴᴏᴛ sᴇᴛ"
    
    msg = f"""<blockquote>✦ ᴘʜᴏᴛᴏ ᴍᴀɴᴀɢᴇᴍᴇɴᴛ</blockquote>

**<u>ᴄᴜʀʀᴇɴᴛ ᴘʜᴏᴛᴏs:</u>**
<blockquote>›› **sᴛᴀʀᴛ ᴘʜᴏᴛᴏ:** {start_status}
›› **ꜰᴏʀᴄᴇ sᴜʙ ᴘʜᴏᴛᴏ:** {force_status}
›› **ᴠᴇʀɪꜰʏ ᴘʜᴏᴛᴏ:** {verify_status}
›› **ǫʀ ᴘʜᴏᴛᴏ:** {qr_status}</blockquote>

__ᴄʟɪᴄᴋ ʙᴇʟᴏᴡ ᴛᴏ ᴜᴘᴅᴀᴛᴇ ᴘʜᴏᴛᴏs!__
"""
    
    reply_markup = InlineKeyboardMarkup([
        [InlineKeyboardButton('• sᴛᴀʀᴛ ᴘʜᴏᴛᴏ •', 'update_start_pic')],
        [InlineKeyboardButton('• ꜰᴏʀᴄᴇ sᴜʙ ᴘʜᴏᴛᴏ •', 'update_force_pic')],
        [InlineKeyboardButton('• ᴠᴇʀɪꜰʏ ᴘʜᴏᴛᴏ •', 'update_verify_pic')],
        [InlineKeyboardButton('• ǫʀ ᴘʜᴏᴛᴏ •', 'update_qr_pic')],
        [InlineKeyboardButton('‹ ʙᴀᴄᴋ', 'settings')]
    ])
    
    await query.message.edit_text(msg, reply_markup=reply_markup)

#===============================================================#

@Client.on_callback_query(filters.regex("^update_start_pic$"), group=0)
async def update_start_pic(client: Client, query: CallbackQuery):
    user_id = query.from_user.id
    if user_id != OWNER_ID:
        return await query.answer('✗ ᴏɴʟʏ ᴏᴡɴᴇʀ ᴄᴀɴ ᴜsᴇ ᴛʜɪs!', show_alert=True)
    
    await query.answer()
    
    settings_data = await db.get_bot_settings()
    current_pic = settings_data.get('start_pic', 'ɴᴏᴛ sᴇᴛ')
    
    msg = f"""<blockquote>**ᴜᴘᴅᴀᴛᴇ sᴛᴀʀᴛ ᴘʜᴏᴛᴏ:**</blockquote>

**ᴄᴜʀʀᴇɴᴛ:** `{current_pic}`

__sᴇɴᴅ ᴘʜᴏᴛᴏ ᴜʀʟ ᴏʀ ᴅɪʀᴇᴄᴛʟʏ sᴇɴᴅ ᴘʜᴏᴛᴏ:__
**ᴇxᴀᴍᴘʟᴇ:** `https://telegra.ph/file/xyz.jpg`

**ᴛɪᴍᴇᴏᴜᴛ:** 60 seconds
"""
    
    await query.message.edit_text(msg)
    
    try:
        res = await client.listen(user_id=user_id, timeout=60)
        
        if res.photo:
            # User sent photo directly
            file_id = res.photo.file_id
            await db.update_bot_setting('start_pic', file_id)
            await query.message.edit_text(
                "**✓ sᴛᴀʀᴛ ᴘʜᴏᴛᴏ ᴜᴘᴅᴀᴛᴇᴅ!**",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', 'settings_photos')]])
            )
        elif res.text:
            # User sent URL
            new_pic = res.text.strip()
            if new_pic and (new_pic.startswith('https://') or new_pic.startswith('http://')):
                await db.update_bot_setting('start_pic', new_pic)
                await query.message.edit_text(
                    f"**✓ sᴛᴀʀᴛ ᴘʜᴏᴛᴏ ᴜᴘᴅᴀᴛᴇᴅ!**\n\n`{new_pic}`",
                    reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', 'settings_photos')]])
                )
            else:
                await query.message.edit_text(
                    "**✗ ɪɴᴠᴀʟɪᴅ ᴜʀʟ!**",
                    reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', 'settings_photos')]])
                )
        else:
            await query.message.edit_text(
                "**✗ ɪɴᴠᴀʟɪᴅ ɪɴᴘᴜᴛ!**",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', 'settings_photos')]])
            )
    except ListenerTimeout:
        await query.message.edit_text(
            "**⏰ ᴛɪᴍᴇᴏᴜᴛ!**",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', 'settings_photos')]])
        )

#===============================================================#

@Client.on_callback_query(filters.regex("^update_force_pic$"), group=0)
async def update_force_pic(client: Client, query: CallbackQuery):
    user_id = query.from_user.id
    if user_id != OWNER_ID:
        return await query.answer('✗ ᴏɴʟʏ ᴏᴡɴᴇʀ ᴄᴀɴ ᴜsᴇ ᴛʜɪs!', show_alert=True)
    
    await query.answer()
    
    settings_data = await db.get_bot_settings()
    current_pic = settings_data.get('force_pic', 'ɴᴏᴛ sᴇᴛ')
    
    msg = f"""<blockquote>**ᴜᴘᴅᴀᴛᴇ ꜰᴏʀᴄᴇ sᴜʙ ᴘʜᴏᴛᴏ:**</blockquote>

**ᴄᴜʀʀᴇɴᴛ:** `{current_pic}`

__sᴇɴᴅ ᴘʜᴏᴛᴏ ᴜʀʟ ᴏʀ ᴅɪʀᴇᴄᴛʟʏ sᴇɴᴅ ᴘʜᴏᴛᴏ:__
**ᴇxᴀᴍᴘʟᴇ:** `https://telegra.ph/file/xyz.jpg`

**ᴛɪᴍᴇᴏᴜᴛ:** 60 seconds
"""
    
    await query.message.edit_text(msg)
    
    try:
        res = await client.listen(user_id=user_id, timeout=60)
        
        if res.photo:
            file_id = res.photo.file_id
            await db.update_bot_setting('force_pic', file_id)
            await query.message.edit_text(
                "**✓ ꜰᴏʀᴄᴇ sᴜʙ ᴘʜᴏᴛᴏ ᴜᴘᴅᴀᴛᴇᴅ!**",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', 'settings_photos')]])
            )
        elif res.text:
            new_pic = res.text.strip()
            if new_pic and (new_pic.startswith('https://') or new_pic.startswith('http://')):
                await db.update_bot_setting('force_pic', new_pic)
                await query.message.edit_text(
                    f"**✓ ꜰᴏʀᴄᴇ sᴜʙ ᴘʜᴏᴛᴏ ᴜᴘᴅᴀᴛᴇᴅ!**\n\n`{new_pic}`",
                    reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', 'settings_photos')]])
                )
            else:
                await query.message.edit_text(
                    "**✗ ɪɴᴠᴀʟɪᴅ ᴜʀʟ!**",
                    reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', 'settings_photos')]])
                )
        else:
            await query.message.edit_text(
                "**✗ ɪɴᴠᴀʟɪᴅ ɪɴᴘᴜᴛ!**",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', 'settings_photos')]])
            )
    except ListenerTimeout:
        await query.message.edit_text(
            "**⏰ ᴛɪᴍᴇᴏᴜᴛ!**",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', 'settings_photos')]])
        )

#===============================================================#

@Client.on_callback_query(filters.regex("^update_verify_pic$"), group=0)
async def update_verify_pic(client: Client, query: CallbackQuery):
    user_id = query.from_user.id
    if user_id != OWNER_ID:
        return await query.answer('✗ ᴏɴʟʏ ᴏᴡɴᴇʀ ᴄᴀɴ ᴜsᴇ ᴛʜɪs!', show_alert=True)
    
    await query.answer()
    
    settings_data = await db.get_bot_settings()
    current_pic = settings_data.get('verify_pic', 'ɴᴏᴛ sᴇᴛ')
    
    msg = f"""<blockquote>**ᴜᴘᴅᴀᴛᴇ ᴠᴇʀɪꜰʏ ᴘʜᴏᴛᴏ:**</blockquote>

**ᴄᴜʀʀᴇɴᴛ:** `{current_pic}`

__sᴇɴᴅ ᴘʜᴏᴛᴏ ᴜʀʟ ᴏʀ ᴅɪʀᴇᴄᴛʟʏ sᴇɴᴅ ᴘʜᴏᴛᴏ:__
**ᴇxᴀᴍᴘʟᴇ:** `https://telegra.ph/file/xyz.jpg`

**ᴛɪᴍᴇᴏᴜᴛ:** 60 seconds
"""
    
    await query.message.edit_text(msg)
    
    try:
        res = await client.listen(user_id=user_id, timeout=60)
        
        if res.photo:
            file_id = res.photo.file_id
            await db.update_bot_setting('verify_pic', file_id)
            await query.message.edit_text(
                "**✓ ᴠᴇʀɪꜰʏ ᴘʜᴏᴛᴏ ᴜᴘᴅᴀᴛᴇᴅ!**",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', 'settings_photos')]])
            )
        elif res.text:
            new_pic = res.text.strip()
            if new_pic and (new_pic.startswith('https://') or new_pic.startswith('http://')):
                await db.update_bot_setting('verify_pic', new_pic)
                await query.message.edit_text(
                    f"**✓ ᴠᴇʀɪꜰʏ ᴘʜᴏᴛᴏ ᴜᴘᴅᴀᴛᴇᴅ!**\n\n`{new_pic}`",
                    reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', 'settings_photos')]])
                )
            else:
                await query.message.edit_text(
                    "**✗ ɪɴᴠᴀʟɪᴅ ᴜʀʟ!**",
                    reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', 'settings_photos')]])
                )
        else:
            await query.message.edit_text(
                "**✗ ɪɴᴠᴀʟɪᴅ ɪɴᴘᴜᴛ!**",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', 'settings_photos')]])
            )
    except ListenerTimeout:
        await query.message.edit_text(
            "**⏰ ᴛɪᴍᴇᴏᴜᴛ!**",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', 'settings_photos')]])
        )

#===============================================================#

@Client.on_callback_query(filters.regex("^update_qr_pic$"), group=0)
async def update_qr_pic(client: Client, query: CallbackQuery):
    user_id = query.from_user.id
    if user_id != OWNER_ID:
        return await query.answer('✗ ᴏɴʟʏ ᴏᴡɴᴇʀ ᴄᴀɴ ᴜsᴇ ᴛʜɪs!', show_alert=True)
    
    await query.answer()
    
    settings_data = await db.get_bot_settings()
    current_pic = settings_data.get('qr_pic', 'ɴᴏᴛ sᴇᴛ')
    
    msg = f"""<blockquote>**ᴜᴘᴅᴀᴛᴇ ǫʀ ᴘʜᴏᴛᴏ:**</blockquote>

**ᴄᴜʀʀᴇɴᴛ:** `{current_pic}`

__sᴇɴᴅ ᴘʜᴏᴛᴏ ᴜʀʟ ᴏʀ ᴅɪʀᴇᴄᴛʟʏ sᴇɴᴅ ᴘʜᴏᴛᴏ:__
**ᴇxᴀᴍᴘʟᴇ:** `https://telegra.ph/file/xyz.jpg`

**ᴛɪᴍᴇᴏᴜᴛ:** 60 seconds
"""
    
    await query.message.edit_text(msg)
    
    try:
        res = await client.listen(user_id=user_id, timeout=60)
        
        if res.photo:
            file_id = res.photo.file_id
            await db.update_bot_setting('qr_pic', file_id)
            await query.message.edit_text(
                "**✓ ǫʀ ᴘʜᴏᴛᴏ ᴜᴘᴅᴀᴛᴇᴅ!**",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', 'settings_photos')]])
            )
        elif res.text:
            new_pic = res.text.strip()
            if new_pic and (new_pic.startswith('https://') or new_pic.startswith('http://')):
                await db.update_bot_setting('qr_pic', new_pic)
                await query.message.edit_text(
                    f"**✓ ǫʀ ᴘʜᴏᴛᴏ ᴜᴘᴅᴀᴛᴇᴅ!**\n\n`{new_pic}`",
                    reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', 'settings_photos')]])
                )
            else:
                await query.message.edit_text(
                    "**✗ ɪɴᴠᴀʟɪᴅ ᴜʀʟ!**",
                    reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', 'settings_photos')]])
                )
        else:
            await query.message.edit_text(
                "**✗ ɪɴᴠᴀʟɪᴅ ɪɴᴘᴜᴛ!**",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', 'settings_photos')]])
            )
    except ListenerTimeout:
        await query.message.edit_text(
            "**⏰ ᴛɪᴍᴇᴏᴜᴛ!**",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', 'settings_photos')]])
        )
