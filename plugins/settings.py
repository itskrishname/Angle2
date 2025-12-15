from pyrogram import Client, filters
from pyrogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from pyrogram.errors.pyromod import ListenerTimeout
from config import OWNER_ID
from database.database import db
import asyncio

#===============================================================#

@Client.on_callback_query(filters.regex("^settings$"), group=0)
async def settings_main(client: Client, query: CallbackQuery):
    user_id = query.from_user.id
    
    admin_ids = await db.get_all_admins()
    if user_id != OWNER_ID and user_id not in admin_ids:
        return await query.answer('✗ ᴏɴʟʏ ᴀᴅᴍɪɴs ᴄᴀɴ ᴜsᴇ ᴛʜɪs!', show_alert=True)
    
    await query.answer()
    
    all_channels = await db.show_channels()
    total_fsub = len(all_channels)
    
    request_enabled = 0
    for ch_id in all_channels:
        mode = await db.get_channel_mode(ch_id)
        if mode == "on":
            request_enabled += 1
    
    admin_ids = await db.get_all_admins()
    total_admins = len(admin_ids)
    
    ban_users = await db.get_ban_users()
    total_banned = len(ban_users)
    
    auto_del_timer = await db.get_del_timer()
    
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
    
    admin_ids = await db.get_all_admins()
    if user_id != OWNER_ID and user_id not in admin_ids:
        return await query.answer('✗ ᴏɴʟʏ ᴀᴅᴍɪɴs ᴄᴀɴ ᴜsᴇ ᴛʜɪs!', show_alert=True)
    
    await query.answer()
    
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

<i>ᴄʟɪᴄᴋ ʙᴇʟᴏᴡ ᴛᴏ ᴍᴀɴᴀɢᴇ ᴀᴅᴍɪɴs!</i>"""
    
    reply_markup = InlineKeyboardMarkup([
        [InlineKeyboardButton('➕ ᴀᴅᴅ ᴀᴅᴍɪɴ', callback_data='add_admin_prompt')],
        [InlineKeyboardButton('➖ ʀᴇᴍᴏᴠᴇ ᴀᴅᴍɪɴ', callback_data='remove_admin_prompt')],
        [InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]
    ])
    
    await query.message.edit_text(msg, reply_markup=reply_markup)

#===============================================================#

@Client.on_callback_query(filters.regex("^add_admin_prompt$"), group=0)
async def add_admin_prompt(client: Client, query: CallbackQuery):
    user_id = query.from_user.id
    if user_id != OWNER_ID:
        return await query.answer('✗ ᴏɴʟʏ ᴏᴡɴᴇʀ ᴄᴀɴ ᴜsᴇ ᴛʜɪs!', show_alert=True)
    
    await query.answer()
    
    msg = """<b>➕ ᴀᴅᴅ ɴᴇᴡ ᴀᴅᴍɪɴ</b>

<i>sᴇɴᴅ ᴀᴅᴍɪɴ ᴜsᴇʀ ID(s):</i>

<b>ꜰᴏʀᴍᴀᴛ:</b>
• sɪɴɢʟᴇ: <code>1234567890</code>
• ᴍᴜʟᴛɪᴘʟᴇ: <code>1234567890 9876543210</code>

<b>ᴛɪᴍᴇᴏᴜᴛ:</b> 60 seconds"""
    
    await query.message.edit_text(msg)
    
    try:
        res = await client.listen(query.message.chat.id, filters=filters.text, timeout=60)
        admin_ids = await db.get_all_admins()
        new_admins = res.text.strip().split()
        
        added = []
        errors = []
        
        for aid in new_admins:
            try:
                aid_int = int(aid)
                if len(str(aid_int)) == 10:
                    if aid_int not in admin_ids:
                        await db.add_admin(aid_int)
                        added.append(aid_int)
                    else:
                        errors.append(f"<code>{aid_int}</code> - ᴀʟʀᴇᴀᴅʏ ᴀᴅᴍɪɴ")
                else:
                    errors.append(f"<code>{aid}</code> - ɪɴᴠᴀʟɪᴅ ʟᴇɴɢᴛʜ")
            except:
                errors.append(f"<code>{aid}</code> - ɪɴᴠᴀʟɪᴅ ID")
        
        try:
            await res.delete()
        except:
            pass
        
        result = "<b>✅ ᴀᴅᴅᴇᴅ ᴀᴅᴍɪɴs:</b>\n"
        if added:
            result += "\n".join([f"• <code>{a}</code>" for a in added])
        else:
            result += "<i>ɴᴏɴᴇ</i>"
        
        if errors:
            result += "\n\n<b>❌ ᴇʀʀᴏʀs:</b>\n" + "\n".join([f"• {e}" for e in errors])
        
        await query.message.edit_text(
            result,
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_admins'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
        )
    except ListenerTimeout:
        await query.message.edit_text(
            "<b>⏰ ᴛɪᴍᴇᴏᴜᴛ! ʀᴇᴛᴜʀɴɪɴɢ ᴛᴏ sᴇᴛᴛɪɴɢs...</b>"
        )
        await asyncio.sleep(2)
        await settings_admins(client, query)

#===============================================================#

@Client.on_callback_query(filters.regex("^remove_admin_prompt$"), group=0)
async def remove_admin_prompt(client: Client, query: CallbackQuery):
    user_id = query.from_user.id
    if user_id != OWNER_ID:
        return await query.answer('✗ ᴏɴʟʏ ᴏᴡɴᴇʀ ᴄᴀɴ ᴜsᴇ ᴛʜɪs!', show_alert=True)
    
    await query.answer()
    
    msg = """<b>➖ ʀᴇᴍᴏᴠᴇ ᴀᴅᴍɪɴ</b>

<i>sᴇɴᴅ ᴀᴅᴍɪɴ ᴜsᴇʀ ID(s) ᴛᴏ ʀᴇᴍᴏᴠᴇ:</i>

<b>ꜰᴏʀᴍᴀᴛ:</b>
• sɪɴɢʟᴇ: <code>1234567890</code>
• ᴍᴜʟᴛɪᴘʟᴇ: <code>1234567890 9876543210</code>
• ᴀʟʟ: <code>all</code>

<b>ᴛɪᴍᴇᴏᴜᴛ:</b> 60 seconds"""
    
    await query.message.edit_text(msg)
    
    try:
        res = await client.listen(query.message.chat.id, filters=filters.text, timeout=60)
        admin_ids = await db.get_all_admins()
        input_text = res.text.strip()
        
        removed = []
        errors = []
        
        if input_text.lower() == "all":
            if admin_ids:
                for aid in admin_ids:
                    await db.del_admin(aid)
                    removed.append(aid)
            else:
                errors.append("ɴᴏ ᴀᴅᴍɪɴs ᴛᴏ ʀᴇᴍᴏᴠᴇ")
        else:
            remove_admins = input_text.split()
            for aid in remove_admins:
                try:
                    aid_int = int(aid)
                    if aid_int in admin_ids:
                        await db.del_admin(aid_int)
                        removed.append(aid_int)
                    else:
                        errors.append(f"<code>{aid_int}</code> - ɴᴏᴛ ᴀɴ ᴀᴅᴍɪɴ")
                except:
                    errors.append(f"<code>{aid}</code> - ɪɴᴠᴀʟɪᴅ ID")
        
        try:
            await res.delete()
        except:
            pass
        
        result = "<b>✅ ʀᴇᴍᴏᴠᴇᴅ ᴀᴅᴍɪɴs:</b>\n"
        if removed:
            result += "\n".join([f"• <code>{r}</code>" for r in removed])
        else:
            result += "<i>ɴᴏɴᴇ</i>"
        
        if errors:
            result += "\n\n<b>❌ ᴇʀʀᴏʀs:</b>\n" + "\n".join([f"• {e}" for e in errors])
        
        await query.message.edit_text(
            result,
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_admins'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
        )
    except ListenerTimeout:
        await query.message.edit_text(
            "<b>⏰ ᴛɪᴍᴇᴏᴜᴛ! ʀᴇᴛᴜʀɴɪɴɢ ᴛᴏ sᴇᴛᴛɪɴɢs...</b>"
        )
        await asyncio.sleep(2)
        await settings_admins(client, query)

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
        ban_list = "\n".join([f"• <code>{ban_id}</code>" for ban_id in list(ban_users)[:10]])
        if len(ban_users) > 10:
            ban_list += f"\n\n<i>... and {len(ban_users) - 10} more</i>"
    else:
        ban_list = "<i>ɴᴏ ʙᴀɴɴᴇᴅ ᴜsᴇʀs</i>"
    
    msg = f"""<b>✦ ʙᴀɴ ᴜsᴇʀ ᴍᴀɴᴀɢᴇᴍᴇɴᴛ</b>

<b>ᴛᴏᴛᴀʟ ʙᴀɴɴᴇᴅ:</b> <code>{len(ban_users)}</code>

<b>ʙᴀɴɴᴇᴅ ᴜsᴇʀs:</b>
{ban_list}

<i>ᴄʟɪᴄᴋ ʙᴇʟᴏᴡ ᴛᴏ ᴍᴀɴᴀɢᴇ ʙᴀɴɴᴇᴅ ᴜsᴇʀs!</i>"""
    
    reply_markup = InlineKeyboardMarkup([
        [InlineKeyboardButton('🚫 ʙᴀɴ ᴜsᴇʀ', callback_data='ban_user_prompt')],
        [InlineKeyboardButton('✅ ᴜɴʙᴀɴ ᴜsᴇʀ', callback_data='unban_user_prompt')],
        [InlineKeyboardButton('📋 ᴠɪᴇᴡ ᴀʟʟ', callback_data='view_all_bans')],
        [InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]
    ])
    
    await query.message.edit_text(msg, reply_markup=reply_markup)

#===============================================================#

@Client.on_callback_query(filters.regex("^ban_user_prompt$"), group=0)
async def ban_user_prompt(client: Client, query: CallbackQuery):
    user_id = query.from_user.id
    admin_ids = await db.get_all_admins()
    if user_id != OWNER_ID and user_id not in admin_ids:
        return await query.answer('✗ ᴏɴʟʏ ᴀᴅᴍɪɴs ᴄᴀɴ ᴜsᴇ ᴛʜɪs!', show_alert=True)
    
    await query.answer()
    
    msg = """<b>🚫 ʙᴀɴ ᴜsᴇʀ</b>

<i>sᴇɴᴅ ᴜsᴇʀ ID(s) ᴛᴏ ʙᴀɴ:</i>

<b>ꜰᴏʀᴍᴀᴛ:</b>
• sɪɴɢʟᴇ: <code>1234567890</code>
• ᴍᴜʟᴛɪᴘʟᴇ: <code>1234567890 9876543210</code>

<b>ᴛɪᴍᴇᴏᴜᴛ:</b> 60 seconds"""
    
    await query.message.edit_text(msg)
    
    try:
        res = await client.listen(query.message.chat.id, filters=filters.text, timeout=60)
        ban_users = await db.get_ban_users()
        all_admins = await db.get_all_admins()
        new_bans = res.text.strip().split()
        
        banned = []
        errors = []
        
        for bid in new_bans:
            try:
                bid_int = int(bid)
                
                if bid_int == OWNER_ID or bid_int in all_admins:
                    errors.append(f"<code>{bid_int}</code> - ᴄᴀɴɴᴏᴛ ʙᴀɴ ᴀᴅᴍɪɴ/ᴏᴡɴᴇʀ")
                elif len(str(bid_int)) == 10:
                    if bid_int not in ban_users:
                        await db.add_ban_user(bid_int)
                        banned.append(bid_int)
                    else:
                        errors.append(f"<code>{bid_int}</code> - ᴀʟʀᴇᴀᴅʏ ʙᴀɴɴᴇᴅ")
                else:
                    errors.append(f"<code>{bid}</code> - ɪɴᴠᴀʟɪᴅ ʟᴇɴɢᴛʜ")
            except:
                errors.append(f"<code>{bid}</code> - ɪɴᴠᴀʟɪᴅ ID")
        
        try:
            await res.delete()
        except:
            pass
        
        result = "<b>✅ ʙᴀɴɴᴇᴅ ᴜsᴇʀs:</b>\n"
        if banned:
            result += "\n".join([f"• <code>{b}</code>" for b in banned])
        else:
            result += "<i>ɴᴏɴᴇ</i>"
        
        if errors:
            result += "\n\n<b>❌ ᴇʀʀᴏʀs:</b>\n" + "\n".join([f"• {e}" for e in errors])
        
        await query.message.edit_text(
            result,
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_bans'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
        )
    except ListenerTimeout:
        await query.message.edit_text(
            "<b>⏰ ᴛɪᴍᴇᴏᴜᴛ! ʀᴇᴛᴜʀɴɪɴɢ ᴛᴏ sᴇᴛᴛɪɴɢs...</b>"
        )
        await asyncio.sleep(2)
        await settings_bans(client, query)

#===============================================================#

@Client.on_callback_query(filters.regex("^unban_user_prompt$"), group=0)
async def unban_user_prompt(client: Client, query: CallbackQuery):
    user_id = query.from_user.id
    admin_ids = await db.get_all_admins()
    if user_id != OWNER_ID and user_id not in admin_ids:
        return await query.answer('✗ ᴏɴʟʏ ᴀᴅᴍɪɴs ᴄᴀɴ ᴜsᴇ ᴛʜɪs!', show_alert=True)
    
    await query.answer()
    
    msg = """<b>✅ ᴜɴʙᴀɴ ᴜsᴇʀ</b>

<i>sᴇɴᴅ ᴜsᴇʀ ID(s) ᴛᴏ ᴜɴʙᴀɴ:</i>

<b>ꜰᴏʀᴍᴀᴛ:</b>
• sɪɴɢʟᴇ: <code>1234567890</code>
• ᴍᴜʟᴛɪᴘʟᴇ: <code>1234567890 9876543210</code>
• ᴀʟʟ: <code>all</code>

<b>ᴛɪᴍᴇᴏᴜᴛ:</b> 60 seconds"""
    
    await query.message.edit_text(msg)
    
    try:
        res = await client.listen(query.message.chat.id, filters=filters.text, timeout=60)
        ban_users = await db.get_ban_users()
        input_text = res.text.strip()
        
        unbanned = []
        errors = []
        
        if input_text.lower() == "all":
            if ban_users:
                for bid in ban_users:
                    await db.del_ban_user(bid)
                    unbanned.append(bid)
            else:
                errors.append("ɴᴏ ʙᴀɴɴᴇᴅ ᴜsᴇʀs")
        else:
            unban_ids = input_text.split()
            for bid in unban_ids:
                try:
                    bid_int = int(bid)
                    if bid_int in ban_users:
                        await db.del_ban_user(bid_int)
                        unbanned.append(bid_int)
                    else:
                        errors.append(f"<code>{bid_int}</code> - ɴᴏᴛ ʙᴀɴɴᴇᴅ")
                except:
                    errors.append(f"<code>{bid}</code> - ɪɴᴠᴀʟɪᴅ ID")
        
        try:
            await res.delete()
        except:
            pass
        
        result = "<b>✅ ᴜɴʙᴀɴɴᴇᴅ ᴜsᴇʀs:</b>\n"
        if unbanned:
            result += "\n".join([f"• <code>{u}</code>" for u in unbanned])
        else:
            result += "<i>ɴᴏɴᴇ</i>"
        
        if errors:
            result += "\n\n<b>❌ ᴇʀʀᴏʀs:</b>\n" + "\n".join([f"• {e}" for e in errors])
        
        await query.message.edit_text(
            result,
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_bans'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
        )
    except ListenerTimeout:
        await query.message.edit_text(
            "<b>⏰ ᴛɪᴍᴇᴏᴜᴛ! ʀᴇᴛᴜʀɴɪɴɢ ᴛᴏ sᴇᴛᴛɪɴɢs...</b>"
        )
        await asyncio.sleep(2)
        await settings_bans(client, query)

#===============================================================#

@Client.on_callback_query(filters.regex("^view_all_bans$"), group=0)
async def view_all_bans(client: Client, query: CallbackQuery):
    user_id = query.from_user.id
    admin_ids = await db.get_all_admins()
    if user_id != OWNER_ID and user_id not in admin_ids:
        return await query.answer('✗ ᴏɴʟʏ ᴀᴅᴍɪɴs ᴄᴀɴ ᴜsᴇ ᴛʜɪs!', show_alert=True)
    
    await query.answer()
    await query.message.edit_text("<b>⏳ ʟᴏᴀᴅɪɴɢ ʙᴀɴ ʟɪsᴛ...</b>")
    
    ban_users = await db.get_ban_users()
    
    if not ban_users:
        return await query.message.edit_text(
            "<b>✅ ɴᴏ ʙᴀɴɴᴇᴅ ᴜsᴇʀs</b>",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_bans'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
        )
    
    result = f"<b>🚫 ᴛᴏᴛᴀʟ ʙᴀɴɴᴇᴅ: {len(ban_users)}</b>\n\n"
    for bid in ban_users:
        try:
            user = await client.get_users(bid)
            user_link = f'<a href="tg://user?id={bid}">{user.first_name}</a>'
            result += f"• {user_link} - <code>{bid}</code>\n"
        except:
            result += f"• <code>{bid}</code>\n"
    
    await query.message.edit_text(
        result,
        disable_web_page_preview=True,
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_bans'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
    )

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
    
    settings_data = await db.get_bot_settings()
    current_status = settings_data.get('protect_content', True)
    new_status = not current_status
    
    await db.update_bot_setting('protect_content', new_status)
    
    status_text = "ᴇɴᴀʙʟᴇᴅ" if new_status else "ᴅɪsᴀʙʟᴇᴅ"
    await query.answer(f"✓ ᴘʀᴏᴛᴇᴄᴛ ᴄᴏɴᴛᴇɴᴛ {status_text}!")
    
    await settings_protect(client, query)
