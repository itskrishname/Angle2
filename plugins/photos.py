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
    
    msg = f"""<b>✦ ᴘʜᴏᴛᴏ ᴍᴀɴᴀɢᴇᴍᴇɴᴛ</b>

<b>ᴄᴜʀʀᴇɴᴛ ᴘʜᴏᴛᴏs:</b>
• <b>sᴛᴀʀᴛ ᴘʜᴏᴛᴏ:</b> {start_status}
• <b>ꜰᴏʀᴄᴇ sᴜʙ ᴘʜᴏᴛᴏ:</b> {force_status}
• <b>ᴠᴇʀɪꜰʏ ᴘʜᴏᴛᴏ:</b> {verify_status}
• <b>ǫʀ ᴘʜᴏᴛᴏ:</b> {qr_status}

<i>ᴄʟɪᴄᴋ ʙᴇʟᴏᴡ ᴛᴏ ᴜᴘᴅᴀᴛᴇ ᴘʜᴏᴛᴏs!</i>"""
    
    reply_markup = InlineKeyboardMarkup([
        [InlineKeyboardButton('• sᴛᴀʀᴛ ᴘʜᴏᴛᴏ •', callback_data='update_start_pic')],
        [InlineKeyboardButton('• ꜰᴏʀᴄᴇ sᴜʙ ᴘʜᴏᴛᴏ •', callback_data='update_force_pic')],
        [InlineKeyboardButton('• ᴠᴇʀɪꜰʏ ᴘʜᴏᴛᴏ •', callback_data='update_verify_pic')],
        [InlineKeyboardButton('• ǫʀ ᴘʜᴏᴛᴏ •', callback_data='update_qr_pic')],
        [InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]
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
    
    msg = f"""<b>ᴜᴘᴅᴀᴛᴇ sᴛᴀʀᴛ ᴘʜᴏᴛᴏ:</b>

<b>ᴄᴜʀʀᴇɴᴛ:</b> <code>{current_pic}</code>

<i>sᴇɴᴅ ᴘʜᴏᴛᴏ ᴜʀʟ ᴏʀ ᴅɪʀᴇᴄᴛʟʏ sᴇɴᴅ ᴘʜᴏᴛᴏ:</i>
<b>ᴇxᴀᴍᴘʟᴇ:</b> <code>https://telegra.ph/file/xyz.jpg</code>

<b>ᴛɪᴍᴇᴏᴜᴛ:</b> 60 seconds"""
    
    await query.message.edit_text(msg)
    
    try:
        res = await client.listen(query.message.chat.id, filters=filters.photo | filters.text, timeout=60)
        
        if res.photo:
            file_id = res.photo.file_id
            await db.update_bot_setting('start_pic', file_id)
            try:
                await res.delete()
            except:
                pass
            await query.message.edit_text(
                "<b>✓ sᴛᴀʀᴛ ᴘʜᴏᴛᴏ ᴜᴘᴅᴀᴛᴇᴅ!</b>",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_photos'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
            )
        elif res.text:
            new_pic = res.text.strip()
            if new_pic and (new_pic.startswith('https://') or new_pic.startswith('http://')):
                await db.update_bot_setting('start_pic', new_pic)
                try:
                    await res.delete()
                except:
                    pass
                await query.message.edit_text(
                    f"<b>✓ sᴛᴀʀᴛ ᴘʜᴏᴛᴏ ᴜᴘᴅᴀᴛᴇᴅ!</b>\n\n<code>{new_pic}</code>",
                    reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_photos'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
                )
            else:
                await query.message.edit_text(
                    "<b>✗ ɪɴᴠᴀʟɪᴅ ᴜʀʟ!</b>",
                    reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_photos'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
                )
        else:
            await query.message.edit_text(
                "<b>✗ ɪɴᴠᴀʟɪᴅ ɪɴᴘᴜᴛ!</b>",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_photos'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
            )
    except ListenerTimeout:
        await query.message.edit_text(
            "<b>⏰ ᴛɪᴍᴇᴏᴜᴛ!</b>",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_photos'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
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
    
    msg = f"""<b>ᴜᴘᴅᴀᴛᴇ ꜰᴏʀᴄᴇ sᴜʙ ᴘʜᴏᴛᴏ:</b>

<b>ᴄᴜʀʀᴇɴᴛ:</b> <code>{current_pic}</code>

<i>sᴇɴᴅ ᴘʜᴏᴛᴏ ᴜʀʟ ᴏʀ ᴅɪʀᴇᴄᴛʟʏ sᴇɴᴅ ᴘʜᴏᴛᴏ:</i>
<b>ᴇxᴀᴍᴘʟᴇ:</b> <code>https://telegra.ph/file/xyz.jpg</code>

<b>ᴛɪᴍᴇᴏᴜᴛ:</b> 60 seconds"""
    
    await query.message.edit_text(msg)
    
    try:
        res = await client.listen(query.message.chat.id, filters=filters.photo | filters.text, timeout=60)
        
        if res.photo:
            file_id = res.photo.file_id
            await db.update_bot_setting('force_pic', file_id)
            try:
                await res.delete()
            except:
                pass
            await query.message.edit_text(
                "<b>✓ ꜰᴏʀᴄᴇ sᴜʙ ᴘʜᴏᴛᴏ ᴜᴘᴅᴀᴛᴇᴅ!</b>",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_photos'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
            )
        elif res.text:
            new_pic = res.text.strip()
            if new_pic and (new_pic.startswith('https://') or new_pic.startswith('http://')):
                await db.update_bot_setting('force_pic', new_pic)
                try:
                    await res.delete()
                except:
                    pass
                await query.message.edit_text(
                    f"<b>✓ ꜰᴏʀᴄᴇ sᴜʙ ᴘʜᴏᴛᴏ ᴜᴘᴅᴀᴛᴇᴅ!</b>\n\n<code>{new_pic}</code>",
                    reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_photos'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
                )
            else:
                await query.message.edit_text(
                    "<b>✗ ɪɴᴠᴀʟɪᴅ ᴜʀʟ!</b>",
                    reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_photos'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
                )
        else:
            await query.message.edit_text(
                "<b>✗ ɪɴᴠᴀʟɪᴅ ɪɴᴘᴜᴛ!</b>",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_photos'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
            )
    except ListenerTimeout:
        await query.message.edit_text(
            "<b>⏰ ᴛɪᴍᴇᴏᴜᴛ!</b>",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_photos'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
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
    
    msg = f"""<b>ᴜᴘᴅᴀᴛᴇ ᴠᴇʀɪꜰʏ ᴘʜᴏᴛᴏ:</b>

<b>ᴄᴜʀʀᴇɴᴛ:</b> <code>{current_pic}</code>

<i>sᴇɴᴅ ᴘʜᴏᴛᴏ ᴜʀʟ ᴏʀ ᴅɪʀᴇᴄᴛʟʏ sᴇɴᴅ ᴘʜᴏᴛᴏ:</i>
<b>ᴇxᴀᴍᴘʟᴇ:</b> <code>https://telegra.ph/file/xyz.jpg</code>

<b>ᴛɪᴍᴇᴏᴜᴛ:</b> 60 seconds"""
    
    await query.message.edit_text(msg)
    
    try:
        res = await client.listen(query.message.chat.id, filters=filters.photo | filters.text, timeout=60)
        
        if res.photo:
            file_id = res.photo.file_id
            await db.update_bot_setting('verify_pic', file_id)
            try:
                await res.delete()
            except:
                pass
            await query.message.edit_text(
                "<b>✓ ᴠᴇʀɪꜰʏ ᴘʜᴏᴛᴏ ᴜᴘᴅᴀᴛᴇᴅ!</b>",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_photos'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
            )
        elif res.text:
            new_pic = res.text.strip()
            if new_pic and (new_pic.startswith('https://') or new_pic.startswith('http://')):
                await db.update_bot_setting('verify_pic', new_pic)
                try:
                    await res.delete()
                except:
                    pass
                await query.message.edit_text(
                    f"<b>✓ ᴠᴇʀɪꜰʏ ᴘʜᴏᴛᴏ ᴜᴘᴅᴀᴛᴇᴅ!</b>\n\n<code>{new_pic}</code>",
                    reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_photos'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
                )
            else:
                await query.message.edit_text(
                    "<b>✗ ɪɴᴠᴀʟɪᴅ ᴜʀʟ!</b>",
                    reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_photos'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
                )
        else:
            await query.message.edit_text(
                "<b>✗ ɪɴᴠᴀʟɪᴅ ɪɴᴘᴜᴛ!</b>",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_photos'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
            )
    except ListenerTimeout:
        await query.message.edit_text(
            "<b>⏰ ᴛɪᴍᴇᴏᴜᴛ!</b>",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_photos'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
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
    
    msg = f"""<b>ᴜᴘᴅᴀᴛᴇ ǫʀ ᴘʜᴏᴛᴏ:</b>

<b>ᴄᴜʀʀᴇɴᴛ:</b> <code>{current_pic}</code>

<i>sᴇɴᴅ ᴘʜᴏᴛᴏ ᴜʀʟ ᴏʀ ᴅɪʀᴇᴄᴛʟʏ sᴇɴᴅ ᴘʜᴏᴛᴏ:</i>
<b>ᴇxᴀᴍᴘʟᴇ:</b> <code>https://telegra.ph/file/xyz.jpg</code>

<b>ᴛɪᴍᴇᴏᴜᴛ:</b> 60 seconds"""
    
    await query.message.edit_text(msg)
    
    try:
        res = await client.listen(query.message.chat.id, filters=filters.photo | filters.text, timeout=60)
        
        if res.photo:
            file_id = res.photo.file_id
            await db.update_bot_setting('qr_pic', file_id)
            try:
                await res.delete()
            except:
                pass
            await query.message.edit_text(
                "<b>✓ ǫʀ ᴘʜᴏᴛᴏ ᴜᴘᴅᴀᴛᴇᴅ!</b>",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_photos'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
            )
        elif res.text:
            new_pic = res.text.strip()
            if new_pic and (new_pic.startswith('https://') or new_pic.startswith('http://')):
                await db.update_bot_setting('qr_pic', new_pic)
                try:
                    await res.delete()
                except:
                    pass
                await query.message.edit_text(
                    f"<b>✓ ǫʀ ᴘʜᴏᴛᴏ ᴜᴘᴅᴀᴛᴇᴅ!</b>\n\n<code>{new_pic}</code>",
                    reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_photos'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
                )
            else:
                await query.message.edit_text(
                    "<b>✗ ɪɴᴠᴀʟɪᴅ ᴜʀʟ!</b>",
                    reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_photos'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
                )
        else:
            await query.message.edit_text(
                "<b>✗ ɪɴᴠᴀʟɪᴅ ɪɴᴘᴜᴛ!</b>",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_photos'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
            )
    except ListenerTimeout:
        await query.message.edit_text(
            "<b>⏰ ᴛɪᴍᴇᴏᴜᴛ!</b>",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_photos'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
        )
