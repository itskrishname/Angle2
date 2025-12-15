from pyrogram import Client, filters
from pyrogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from config import OWNER_ID
from database.database import db

#===============================================================#

@Client.on_callback_query(filters.regex("^settings$"), group=0)
async def settings_main(client: Client, query: CallbackQuery):
    user_id = query.from_user.id
    
    # Check if admin
    admin_ids = await db.get_all_admins()
    if user_id != OWNER_ID and user_id not in admin_ids:
        return await query.answer('✗ ᴏɴʟʏ ᴀᴅᴍɪɴs ᴄᴀɴ ᴜsᴇ ᴛʜɪs!', show_alert=True)
    
    await query.answer()
    
    # Get current settings
    all_channels = await db.show_channels()
    total_fsub = len(all_channels)
    
    # Count request-enabled channels
    request_enabled = 0
    for ch_id in all_channels:
        mode = await db.get_channel_mode(ch_id)
        if mode == "on":
            request_enabled += 1
    
    admin_ids = await db.get_all_admins()
    total_admins = len(admin_ids)
    
    auto_del_timer = await db.get_del_timer()
    
    # Get settings from DB
    settings_data = await db.get_bot_settings()
    protect_status = "✓ ᴛʀᴜᴇ" if settings_data.get('protect_content', True) else "✗ ꜰᴀʟsᴇ"
    shortner_url = settings_data.get('shortner_url', 'ɴᴏᴛ sᴇᴛ')
    tutorial_link = settings_data.get('tutorial_link', 'ɴᴏᴛ sᴇᴛ')
    
    msg = f"""<blockquote>✦ sᴇᴛᴛɪɴɢs ᴏғ @{client.username}</blockquote>

›› **ꜰsᴜʙ ᴄʜᴀɴɴᴇʟs:** `{total_fsub}` (ʀᴇǫᴜᴇsᴛ: {request_enabled})
›› **ᴀᴜᴛᴏ ᴅᴇʟᴇᴛᴇ ᴛɪᴍᴇʀ:** `{auto_del_timer}` seconds
›› **ᴘʀᴏᴛᴇᴄᴛ ᴄᴏɴᴛᴇɴᴛ:** `{protect_status}`
›› **ᴀᴅᴍɪɴs:** `{total_admins}`
›› **sʜᴏʀᴛɴᴇʀ ᴜʀʟ:** `{shortner_url}`
›› **ᴛᴜᴛᴏʀɪᴀʟ ʟɪɴᴋ:** `{tutorial_link}`

__ᴜsᴇ ᴛʜᴇ ʙᴜᴛᴛᴏɴs ʙᴇʟᴏᴡ ᴛᴏ ᴍᴀɴᴀɢᴇ ʏᴏᴜʀ ʙᴏᴛ sᴇᴛᴛɪɴɢs!__
"""
    
    reply_markup = InlineKeyboardMarkup([
        [InlineKeyboardButton('ꜰsᴜʙ ᴄʜᴀɴɴᴇʟs', 'settings_fsub'), InlineKeyboardButton('ᴀᴅᴍɪɴs', 'settings_admins')],
        [InlineKeyboardButton('ᴀᴜᴛᴏ ᴅᴇʟᴇᴛᴇ', 'settings_auto_del'), InlineKeyboardButton('ᴘʜᴏᴛᴏs', 'settings_photos')],
        [InlineKeyboardButton('ʜᴏᴍᴇ', 'start'), InlineKeyboardButton('›› ɴᴇxᴛ', 'settings_page_2')]
    ])
    
    await query.message.edit_text(msg, reply_markup=reply_markup)

#===============================================================#

@Client.on_callback_query(filters.regex("^settings_page_2$"), group=0)
async def settings_page_2(client: Client, query: CallbackQuery):
    user_id = query.from_user.id
    
    # Check if admin
    admin_ids = await db.get_all_admins()
    if user_id != OWNER_ID and user_id not in admin_ids:
        return await query.answer('✗ ᴏɴʟʏ ᴀᴅᴍɪɴs ᴄᴀɴ ᴜsᴇ ᴛʜɪs!', show_alert=True)
    
    await query.answer()
    
    # Get settings
    settings_data = await db.get_bot_settings()
    protect_status = "✓ ᴛʀᴜᴇ" if settings_data.get('protect_content', True) else "✗ ꜰᴀʟsᴇ"
    shortner_enabled = "✓ ᴏɴ" if settings_data.get('shortner_enabled', True) else "✗ ᴏꜰꜰ"
    
    msg = f"""<blockquote>✦ sᴇᴛᴛɪɴɢs ᴘᴀɢᴇ 2</blockquote>

›› **ᴘʀᴏᴛᴇᴄᴛ ᴄᴏɴᴛᴇɴᴛ:** `{protect_status}`
›› **sʜᴏʀᴛɴᴇʀ sᴛᴀᴛᴜs:** `{shortner_enabled}`

__ᴄʟɪᴄᴋ ʙᴇʟᴏᴡ ᴛᴏ ᴍᴀɴᴀɢᴇ ᴀᴅᴠᴀɴᴄᴇᴅ sᴇᴛᴛɪɴɢs!__
"""
    
    reply_markup = InlineKeyboardMarkup([
        [InlineKeyboardButton('ᴘʀᴏᴛᴇᴄᴛ ᴄᴏɴᴛᴇɴᴛ', 'settings_protect'), InlineKeyboardButton('sʜᴏʀᴛɴᴇʀ', 'settings_shortner')],
        [InlineKeyboardButton('ᴍᴇssᴀɢᴇs', 'settings_messages'), InlineKeyboardButton('ᴘʜᴏᴛᴏs', 'settings_photos')],
        [InlineKeyboardButton('‹ ᴘʀᴇᴠ', 'settings'), InlineKeyboardButton('ʜᴏᴍᴇ', 'start')]
    ])
    
    await query.message.edit_text(msg, reply_markup=reply_markup)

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
                channel_list.append(f"• `{chat.title}` (`{ch_id}`) - {request_status}")
            except:
                channel_list.append(f"• `{ch_id}` - ᴜɴᴀᴠᴀɪʟᴀʙʟᴇ")
        
        channels_display = "\n".join(channel_list)
    else:
        channels_display = "_ɴᴏ ꜰᴏʀᴄᴇ sᴜʙsᴄʀɪᴘᴛɪᴏɴ ᴄʜᴀɴɴᴇʟs ᴄᴏɴғɪɢᴜʀᴇᴅ_"
    
    msg = f"""<blockquote>✦ ꜰᴏʀᴄᴇ sᴜʙsᴄʀɪᴘᴛɪᴏɴ sᴇᴛᴛɪɴɢs</blockquote>

›› **ᴄᴏɴғɪɢᴜʀᴇᴅ ᴄʜᴀɴɴᴇʟs:**
{channels_display}

__ᴜsᴇ /addchnl ᴛᴏ ᴀᴅᴅ ɴᴇᴡ ᴄʜᴀɴɴᴇʟs__
__ᴜsᴇ /delchnl ᴛᴏ ʀᴇᴍᴏᴠᴇ ᴄʜᴀɴɴᴇʟs__
__ᴜsᴇ /fsub_mode ᴛᴏ ᴛᴏɢɢʟᴇ ʀᴇǫᴜᴇsᴛ ᴍᴏᴅᴇ__
"""
    
    reply_markup = InlineKeyboardMarkup([
        [InlineKeyboardButton('‹ ʙᴀᴄᴋ', 'settings')]
    ])
    
    await query.message.edit_text(msg, reply_markup=reply_markup)

#===============================================================#

@Client.on_callback_query(filters.regex("^settings_admins$"), group=0)
async def settings_admins(client: Client, query: CallbackQuery):
    user_id = query.from_user.id
    if user_id != OWNER_ID:
        return await query.answer('✗ ᴏɴʟʏ ᴏᴡɴᴇʀ ᴄᴀɴ ᴜsᴇ ᴛʜɪs!', show_alert=True)
    
    await query.answer()
    
    admin_ids = await db.get_all_admins()
    
    if admin_ids:
        admin_list = "\n".join([f"• `{admin_id}`" for admin_id in admin_ids])
    else:
        admin_list = "_ɴᴏ ᴀᴅᴍɪɴs ᴀᴅᴅᴇᴅ_"
    
    msg = f"""<blockquote>✦ ᴀᴅᴍɪɴ ᴍᴀɴᴀɢᴇᴍᴇɴᴛ</blockquote>

›› **ᴄᴜʀʀᴇɴᴛ ᴀᴅᴍɪɴs:** `{len(admin_ids)}`

{admin_list}

__ᴜsᴇ /add_admin ᴛᴏ ᴀᴅᴅ ɴᴇᴡ ᴀᴅᴍɪɴs__
__ᴜsᴇ /deladmin ᴛᴏ ʀᴇᴍᴏᴠᴇ ᴀᴅᴍɪɴs__
"""
    
    reply_markup = InlineKeyboardMarkup([
        [InlineKeyboardButton('‹ ʙᴀᴄᴋ', 'settings')]
    ])
    
    await query.message.edit_text(msg, reply_markup=reply_markup)

#===============================================================#

@Client.on_callback_query(filters.regex("^settings_auto_del$"), group=0)
async def settings_auto_del(client: Client, query: CallbackQuery):
    user_id = query.from_user.id
    admin_ids = await db.get_all_admins()
    if user_id != OWNER_ID and user_id not in admin_ids:
        return await query.answer('✗ ᴏɴʟʏ ᴀᴅᴍɪɴs ᴄᴀɴ ᴜsᴇ ᴛʜɪs!', show_alert=True)
    
    await query.answer()
    
    current_timer = await db.get_del_timer()
    
    msg = f"""<blockquote>✦ ᴀᴜᴛᴏ ᴅᴇʟᴇᴛᴇ sᴇᴛᴛɪɴɢs</blockquote>

›› **ᴄᴜʀʀᴇɴᴛ ᴛɪᴍᴇʀ:** `{current_timer}` seconds

__ᴜsᴇ /dlt_time <seconds> ᴛᴏ ᴜᴘᴅᴀᴛᴇ__
__ᴜsᴇ /check_dlt_time ᴛᴏ ᴄʜᴇᴄᴋ ᴄᴜʀʀᴇɴᴛ ᴛɪᴍᴇʀ__

**ᴇxᴀᴍᴘʟᴇ:** `/dlt_time 300` (5 minutes)
"""
    
    reply_markup = InlineKeyboardMarkup([
        [InlineKeyboardButton('‹ ʙᴀᴄᴋ', 'settings')]
    ])
    
    await query.message.edit_text(msg, reply_markup=reply_markup)

#===============================================================#

@Client.on_callback_query(filters.regex("^settings_protect$"), group=0)
async def settings_protect(client: Client, query: CallbackQuery):
    user_id = query.from_user.id
    if user_id != OWNER_ID:
        return await query.answer('✗ ᴏɴʟʏ ᴏᴡɴᴇʀ ᴄᴀɴ ᴜsᴇ ᴛʜɪs!', show_alert=True)
    
    await query.answer()
    
    # Get current status
    settings_data = await db.get_bot_settings()
    current_status = settings_data.get('protect_content', True)
    
    status_text = "✓ ᴇɴᴀʙʟᴇᴅ" if current_status else "✗ ᴅɪsᴀʙʟᴇᴅ"
    toggle_text = "✗ ᴅɪsᴀʙʟᴇ" if current_status else "✓ ᴇɴᴀʙʟᴇ"
    
    msg = f"""<blockquote>✦ ᴘʀᴏᴛᴇᴄᴛ ᴄᴏɴᴛᴇɴᴛ sᴇᴛᴛɪɴɢs</blockquote>

›› **ᴄᴜʀʀᴇɴᴛ sᴛᴀᴛᴜs:** {status_text}

**ɴᴏᴛᴇ:** 
• sᴜᴘᴇʀ ᴘʀᴇᴍɪᴜᴍ ᴜsᴇʀs ᴄᴀɴ ᴀʟᴡᴀʏs ꜰᴏʀᴡᴀʀᴅ ꜰɪʟᴇs
• ʀᴇɢᴜʟᴀʀ ᴜsᴇʀs ᴡɪʟʟ ʙᴇ ʀᴇsᴛʀɪᴄᴛᴇᴅ ɪꜰ ᴇɴᴀʙʟᴇᴅ
"""
    
    reply_markup = InlineKeyboardMarkup([
        [InlineKeyboardButton(f'• {toggle_text} •', 'toggle_protect')],
        [InlineKeyboardButton('‹ ʙᴀᴄᴋ', 'settings_page_2')]
    ])
    
    await query.message.edit_text(msg, reply_markup=reply_markup)

#===============================================================#

@Client.on_callback_query(filters.regex("^toggle_protect$"), group=0)
async def toggle_protect(client: Client, query: CallbackQuery):
    user_id = query.from_user.id
    if user_id != OWNER_ID:
        return await query.answer('✗ ᴏɴʟʏ ᴏᴡɴᴇʀ ᴄᴀɴ ᴜsᴇ ᴛʜɪs!', show_alert=True)
    
    # Toggle status
    settings_data = await db.get_bot_settings()
    current_status = settings_data.get('protect_content', True)
    new_status = not current_status
    
    # Update in database
    await db.update_bot_setting('protect_content', new_status)
    
    status_text = "ᴇɴᴀʙʟᴇᴅ" if new_status else "ᴅɪsᴀʙʟᴇᴅ"
    await query.answer(f"✓ ᴘʀᴏᴛᴇᴄᴛ ᴄᴏɴᴛᴇɴᴛ {status_text}!")
    
    # Refresh the page
    await settings_protect(client, query)
