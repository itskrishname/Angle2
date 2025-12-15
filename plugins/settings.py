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
    
    # Get ban user count
    ban_users = await db.get_ban_users()
    total_banned = len(ban_users)
    
    auto_del_timer = await db.get_del_timer()
    
    # Get settings from DB
    settings_data = await db.get_bot_settings()
    protect_status = "✓ ᴛʀᴜᴇ" if settings_data.get('protect_content', True) else "✗ ꜰᴀʟsᴇ"
    shortner_url = settings_data.get('shortner_url', 'ɴᴏᴛ sᴇᴛ')
    tutorial_link = settings_data.get('tutorial_link', 'ɴᴏᴛ sᴇᴛ')
    
    msg = f"""<b>✦ sᴇᴛᴛɪɴɢs ᴏғ @{client.username}</b>

<b>ᴄᴜʀʀᴇɴᴛ sᴛᴀᴛs:</b>
• <b>ꜰsᴜʙ ᴄʜᴀɴɴᴇʟs:</b> <code>{total_fsub}</code> (ʀᴇǫᴜᴇsᴛ: {request_enabled})
• <b>ᴀᴜᴛᴏ ᴅᴇʟᴇᴛᴇ ᴛɪᴍᴇʀ:</b> <code>{auto_del_timer}</code> seconds
• <b>ᴘʀᴏᴛᴇᴄᴛ ᴄᴏɴᴛᴇɴᴛ:</b> <code>{protect_status}</code>
• <b>ᴀᴅᴍɪɴs:</b> <code>{total_admins}</code>
• <b>ʙᴀɴɴᴇᴅ ᴜsᴇʀs:</b> <code>{total_banned}</code>
• <b>sʜᴏʀᴛɴᴇʀ ᴜʀʟ:</b> <code>{shortner_url}</code>
• <b>ᴛᴜᴛᴏʀɪᴀʟ ʟɪɴᴋ:</b> <code>{tutorial_link}</code>

<i>ᴜsᴇ ᴛʜᴇ ʙᴜᴛᴛᴏɴs ʙᴇʟᴏᴡ ᴛᴏ ᴍᴀɴᴀɢᴇ ʏᴏᴜʀ ʙᴏᴛ sᴇᴛᴛɪɴɢs!</i>"""
    
    reply_markup = InlineKeyboardMarkup([
        [InlineKeyboardButton('ꜰsᴜʙ ᴄʜᴀɴɴᴇʟs', callback_data='settings_fsub'), InlineKeyboardButton('ᴀᴅᴍɪɴs', callback_data='settings_admins')],
        [InlineKeyboardButton('ʙᴀɴ ᴜsᴇʀs', callback_data='settings_bans'), InlineKeyboardButton('ᴀᴜᴛᴏ ᴅᴇʟᴇᴛᴇ', callback_data='settings_auto_del')],
        [InlineKeyboardButton('ᴘʜᴏᴛᴏs', callback_data='settings_photos'), InlineKeyboardButton('›› ɴᴇxᴛ', callback_data='settings_page_2')],
        [InlineKeyboardButton('ʜᴏᴍᴇ', callback_data='start'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]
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
    
    msg = f"""<b>✦ sᴇᴛᴛɪɴɢs ᴘᴀɢᴇ 2</b>

<b>ᴀᴅᴠᴀɴᴄᴇᴅ sᴇᴛᴛɪɴɢs:</b>
• <b>ᴘʀᴏᴛᴇᴄᴛ ᴄᴏɴᴛᴇɴᴛ:</b> <code>{protect_status}</code>
• <b>sʜᴏʀᴛɴᴇʀ sᴛᴀᴛᴜs:</b> <code>{shortner_enabled}</code>

<i>ᴄʟɪᴄᴋ ʙᴇʟᴏᴡ ᴛᴏ ᴍᴀɴᴀɢᴇ ᴀᴅᴠᴀɴᴄᴇᴅ sᴇᴛᴛɪɴɢs!</i>"""
    
    reply_markup = InlineKeyboardMarkup([
        [InlineKeyboardButton('ᴘʀᴏᴛᴇᴄᴛ ᴄᴏɴᴛᴇɴᴛ', callback_data='settings_protect'), InlineKeyboardButton('sʜᴏʀᴛɴᴇʀ', callback_data='settings_shortner')],
        [InlineKeyboardButton('ᴍᴇssᴀɢᴇs', callback_data='settings_messages'), InlineKeyboardButton('ᴘʜᴏᴛᴏs', callback_data='settings_photos')],
        [InlineKeyboardButton('‹ ᴘʀᴇᴠ', callback_data='settings'), InlineKeyboardButton('ʜᴏᴍᴇ', callback_data='start'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]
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
                channel_list.append(f"• <code>{chat.title}</code> (<code>{ch_id}</code>) - {request_status}")
            except:
                channel_list.append(f"• <code>{ch_id}</code> - ᴜɴᴀᴠᴀɪʟᴀʙʟᴇ")
        
        channels_display = "\n".join(channel_list)
    else:
        channels_display = "<i>ɴᴏ ꜰᴏʀᴄᴇ sᴜʙsᴄʀɪᴘᴛɪᴏɴ ᴄʜᴀɴɴᴇʟs ᴄᴏɴғɪɢᴜʀᴇᴅ</i>"
    
    msg = f"""<b>✦ ꜰᴏʀᴄᴇ sᴜʙsᴄʀɪᴘᴛɪᴏɴ sᴇᴛᴛɪɴɢs</b>

<b>ᴄᴏɴғɪɢᴜʀᴇᴅ ᴄʜᴀɴɴᴇʟs:</b>
{channels_display}

<i>ᴜsᴇ /addchnl ᴛᴏ ᴀᴅᴅ ɴᴇᴡ ᴄʜᴀɴɴᴇʟs
ᴜsᴇ /delchnl ᴛᴏ ʀᴇᴍᴏᴠᴇ ᴄʜᴀɴɴᴇʟs
ᴜsᴇ /fsub_mode ᴛᴏ ᴛᴏɢɢʟᴇ ʀᴇǫᴜᴇsᴛ ᴍᴏᴅᴇ</i>"""
    
    reply_markup = InlineKeyboardMarkup([
        [InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]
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
        admin_list = "\n".join([f"• <code>{admin_id}</code>" for admin_id in admin_ids])
    else:
        admin_list = "<i>ɴᴏ ᴀᴅᴍɪɴs ᴀᴅᴅᴇᴅ</i>"
    
    msg = f"""<b>✦ ᴀᴅᴍɪɴ ᴍᴀɴᴀɢᴇᴍᴇɴᴛ</b>

<b>ᴄᴜʀʀᴇɴᴛ ᴀᴅᴍɪɴs:</b> <code>{len(admin_ids)}</code>

{admin_list}

<i>ᴜsᴇ /add_admin ᴛᴏ ᴀᴅᴅ ɴᴇᴡ ᴀᴅᴍɪɴs
ᴜsᴇ /deladmin ᴛᴏ ʀᴇᴍᴏᴠᴇ ᴀᴅᴍɪɴs
ᴜsᴇ /admins ᴛᴏ ᴠɪᴇᴡ ᴀʟʟ ᴀᴅᴍɪɴs</i>"""
    
    reply_markup = InlineKeyboardMarkup([
        [InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]
    ])
    
    await query.message.edit_text(msg, reply_markup=reply_markup)

#===============================================================#

@Client.on_callback_query(filters.regex("^settings_bans$"), group=0)
async def settings_bans(client: Client, query: CallbackQuery):
    user_id = query.from_user.id
    admin_ids = await db.get_all_admins()
    if user_id != OWNER_ID and user_id not in admin_ids:
        return await query.answer('✗ ᴏɴʟʏ ᴀᴅᴍɪɴs ᴄᴀɴ ᴜsᴇ ᴛʜɪs!', show_alert=True)
    
    await query.answer()
    
    ban_users = await db.get_ban_users()
    
    if ban_users:
        # Show only first 10 banned users
        ban_list = "\n".join([f"• <code>{ban_id}</code>" for ban_id in list(ban_users)[:10]])
        if len(ban_users) > 10:
            ban_list += f"\n\n<i>... and {len(ban_users) - 10} more</i>"
    else:
        ban_list = "<i>ɴᴏ ʙᴀɴɴᴇᴅ ᴜsᴇʀs</i>"
    
    msg = f"""<b>✦ ʙᴀɴ ᴜsᴇʀ ᴍᴀɴᴀɢᴇᴍᴇɴᴛ</b>

<b>ᴛᴏᴛᴀʟ ʙᴀɴɴᴇᴅ:</b> <code>{len(ban_users)}</code>

<b>ʙᴀɴɴᴇᴅ ᴜsᴇʀs:</b>
{ban_list}

<i>ᴜsᴇ /ban ᴛᴏ ʙᴀɴ ᴜsᴇʀs
ᴜsᴇ /unban ᴛᴏ ᴜɴʙᴀɴ ᴜsᴇʀs
ᴜsᴇ /banlist ᴛᴏ ᴠɪᴇᴡ ᴀʟʟ ʙᴀɴɴᴇᴅ ᴜsᴇʀs</i>"""
    
    reply_markup = InlineKeyboardMarkup([
        [InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]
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
    
    msg = f"""<b>✦ ᴀᴜᴛᴏ ᴅᴇʟᴇᴛᴇ sᴇᴛᴛɪɴɢs</b>

<b>ᴄᴜʀʀᴇɴᴛ ᴛɪᴍᴇʀ:</b> <code>{current_timer}</code> seconds

<i>ᴜsᴇ /dlt_time &lt;seconds&gt; ᴛᴏ ᴜᴘᴅᴀᴛᴇ
ᴜsᴇ /check_dlt_time ᴛᴏ ᴄʜᴇᴄᴋ ᴄᴜʀʀᴇɴᴛ ᴛɪᴍᴇʀ</i>

<b>ᴇxᴀᴍᴘʟᴇ:</b> <code>/dlt_time 300</code> (5 minutes)"""
    
    reply_markup = InlineKeyboardMarkup([
        [InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]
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
    
    msg = f"""<b>✦ ᴘʀᴏᴛᴇᴄᴛ ᴄᴏɴᴛᴇɴᴛ sᴇᴛᴛɪɴɢs</b>

<b>ᴄᴜʀʀᴇɴᴛ sᴛᴀᴛᴜs:</b> {status_text}

<b>ɴᴏᴛᴇ:</b> 
• sᴜᴘᴇʀ ᴘʀᴇᴍɪᴜᴍ ᴜsᴇʀs ᴄᴀɴ ᴀʟᴡᴀʏs ꜰᴏʀᴡᴀʀᴅ ꜰɪʟᴇs
• ʀᴇɢᴜʟᴀʀ ᴜsᴇʀs ᴡɪʟʟ ʙᴇ ʀᴇsᴛʀɪᴄᴛᴇᴅ ɪꜰ ᴇɴᴀʙʟᴇᴅ"""
    
    reply_markup = InlineKeyboardMarkup([
        [InlineKeyboardButton(f'• {toggle_text} •', callback_data='toggle_protect')],
        [InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_page_2'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]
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
