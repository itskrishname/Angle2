from pyrogram import Client, filters
from pyrogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from pyrogram.errors.pyromod import ListenerTimeout
from config import OWNER_ID
from database.database import db
import requests
import random
import string

#===============================================================#

def generate_random_alphanumeric():
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for _ in range(8))

#===============================================================#

@Client.on_callback_query(filters.regex("^settings_shortner$"), group=0)
async def settings_shortner(client: Client, query: CallbackQuery):
    user_id = query.from_user.id
    admin_ids = await db.get_all_admins()
    if user_id != OWNER_ID and user_id not in admin_ids:
        return await query.answer('✗ ᴏɴʟʏ ᴀᴅᴍɪɴs ᴄᴀɴ ᴜsᴇ ᴛʜɪs!', show_alert=True)
    
    await query.answer()
    
    # Get current settings
    settings_data = await db.get_bot_settings()
    short_url = settings_data.get('shortner_url', 'ɴᴏᴛ sᴇᴛ')
    short_api = settings_data.get('shortner_api', 'ɴᴏᴛ sᴇᴛ')
    tutorial_link = settings_data.get('tutorial_link', 'ɴᴏᴛ sᴇᴛ')
    shortner_enabled = settings_data.get('shortner_enabled', True)
    
    # Check if working (only if enabled)
    if shortner_enabled and short_url != 'ɴᴏᴛ sᴇᴛ' and short_api != 'ɴᴏᴛ sᴇᴛ':
        try:
            test_response = requests.get(f"https://{short_url}/api?api={short_api}&url=https://google.com&alias=test", timeout=5)
            status = "✓ ᴡᴏʀᴋɪɴɢ" if test_response.status_code == 200 else "✗ ɴᴏᴛ ᴡᴏʀᴋɪɴɢ"
        except:
            status = "✗ ɴᴏᴛ ᴡᴏʀᴋɪɴɢ"
    else:
        status = "✗ ᴅɪsᴀʙʟᴇᴅ" if not shortner_enabled else "✗ ɴᴏᴛ ᴄᴏɴғɪɢᴜʀᴇᴅ"
    
    enabled_text = "✓ ᴇɴᴀʙʟᴇᴅ" if shortner_enabled else "✗ ᴅɪsᴀʙʟᴇᴅ"
    toggle_text = "✗ ᴅɪsᴀʙʟᴇ" if shortner_enabled else "✓ ᴇɴᴀʙʟᴇ"
    
    # Show only first 30 chars of API for security
    display_api = short_api if short_api == 'ɴᴏᴛ sᴇᴛ' else f"{short_api[:30]}..." if len(short_api) > 30 else short_api
    
    msg = f"""<b>✦ sʜᴏʀᴛɴᴇʀ sᴇᴛᴛɪɴɢs</b>

<b>ᴄᴜʀʀᴇɴᴛ sᴇᴛᴛɪɴɢs:</b>
• <b>sᴛᴀᴛᴜs:</b> {enabled_text}
• <b>ᴜʀʟ:</b> <code>{short_url}</code>
• <b>ᴀᴘɪ:</b> <code>{display_api}</code>
• <b>ᴛᴜᴛᴏʀɪᴀʟ:</b> <code>{tutorial_link}</code>
• <b>ᴀᴘɪ sᴛᴀᴛᴜs:</b> {status}

<i>ᴜsᴇ ᴛʜᴇ ʙᴜᴛᴛᴏɴs ʙᴇʟᴏᴡ ᴛᴏ ᴍᴀɴᴀɢᴇ sᴇᴛᴛɪɴɢs!</i>"""
    
    reply_markup = InlineKeyboardMarkup([
        [InlineKeyboardButton(f'• {toggle_text} •', callback_data='toggle_shortner')],
        [InlineKeyboardButton('• ᴜᴘᴅᴀᴛᴇ ᴜʀʟ & ᴀᴘɪ •', callback_data='update_shortner')],
        [InlineKeyboardButton('• sᴇᴛ ᴛᴜᴛᴏʀɪᴀʟ •', callback_data='set_tutorial')],
        [InlineKeyboardButton('• ᴛᴇsᴛ sʜᴏʀᴛɴᴇʀ •', callback_data='test_shortner')],
        [InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_page_2'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]
    ])
    
    await query.message.edit_text(msg, reply_markup=reply_markup)

#===============================================================#

@Client.on_callback_query(filters.regex("^toggle_shortner$"), group=0)
async def toggle_shortner(client: Client, query: CallbackQuery):
    user_id = query.from_user.id
    if user_id != OWNER_ID:
        return await query.answer('✗ ᴏɴʟʏ ᴏᴡɴᴇʀ ᴄᴀɴ ᴜsᴇ ᴛʜɪs!', show_alert=True)
    
    # Toggle status
    settings_data = await db.get_bot_settings()
    current_status = settings_data.get('shortner_enabled', True)
    new_status = not current_status
    
    # Update in database
    await db.update_bot_setting('shortner_enabled', new_status)
    
    status_text = "ᴇɴᴀʙʟᴇᴅ" if new_status else "ᴅɪsᴀʙʟᴇᴅ"
    await query.answer(f"✓ sʜᴏʀᴛɴᴇʀ {status_text}!")
    
    # Refresh page
    await settings_shortner(client, query)

#===============================================================#

@Client.on_callback_query(filters.regex("^update_shortner$"), group=0)
async def update_shortner(client: Client, query: CallbackQuery):
    user_id = query.from_user.id
    if user_id != OWNER_ID:
        return await query.answer('✗ ᴏɴʟʏ ᴏᴡɴᴇʀ ᴄᴀɴ ᴜsᴇ ᴛʜɪs!', show_alert=True)
    
    await query.answer()
    
    settings_data = await db.get_bot_settings()
    current_url = settings_data.get('shortner_url', 'ɴᴏᴛ sᴇᴛ')
    current_api = settings_data.get('shortner_api', 'ɴᴏᴛ sᴇᴛ')
    
    msg = f"""<b>ᴜᴘᴅᴀᴛᴇ sʜᴏʀᴛɴᴇʀ sᴇᴛᴛɪɴɢs:</b>

<b>ᴄᴜʀʀᴇɴᴛ:</b>
• <b>ᴜʀʟ:</b> <code>{current_url}</code>
• <b>ᴀᴘɪ:</b> <code>{current_api[:20]}...</code>

<i>sᴇɴᴅ ɴᴇᴡ sᴇᴛᴛɪɴɢs ɪɴ ᴛʜɪs ꜰᴏʀᴍᴀᴛ:</i>

<b>ꜰᴏʀᴍᴀᴛ:</b> <code>url api</code>
<b>ᴇxᴀᴍᴘʟᴇ:</b> <code>linkshortify.com d568956721f5beb08837393f</code>

<b>ᴛɪᴍᴇᴏᴜᴛ:</b> 60 seconds"""
    
    await query.message.edit_text(msg)
    
    try:
        res = await client.listen(query.message.chat.id, filters=filters.text, timeout=60)
        response_text = res.text.strip()
        
        # Parse: url api
        parts = response_text.split(maxsplit=1)
        if len(parts) >= 2:
            new_url = parts[0].replace('https://', '').replace('http://', '').replace('/', '')
            new_api = parts[1].strip()
            
            if new_url and '.' in new_url and new_api and len(new_api) > 10:
                # Update settings
                await db.update_bot_setting('shortner_url', new_url)
                await db.update_bot_setting('shortner_api', new_api)
                
                try:
                    await res.delete()
                except:
                    pass
                
                await query.message.edit_text(
                    f"<b>✓ sʜᴏʀᴛɴᴇʀ ᴜᴘᴅᴀᴛᴇᴅ!</b>\n\n<b>ɴᴇᴡ ᴜʀʟ:</b> <code>{new_url}</code>\n<b>ɴᴇᴡ ᴀᴘɪ:</b> <code>{new_api[:20]}...</code>",
                    reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_shortner'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
                )
            else:
                await query.message.edit_text(
                    "<b>✗ ɪɴᴠᴀʟɪᴅ ꜰᴏʀᴍᴀᴛ!</b>",
                    reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_shortner'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
                )
        else:
            await query.message.edit_text(
                "<b>✗ ɪɴᴠᴀʟɪᴅ ꜰᴏʀᴍᴀᴛ! ᴜsᴇ:</b> <code>url api</code>",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_shortner'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
            )
    except ListenerTimeout:
        await query.message.edit_text(
            "<b>⏰ ᴛɪᴍᴇᴏᴜᴛ! ᴛʀʏ ᴀɢᴀɪɴ.</b>",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_shortner'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
        )

#===============================================================#

@Client.on_callback_query(filters.regex("^set_tutorial$"), group=0)
async def set_tutorial(client: Client, query: CallbackQuery):
    user_id = query.from_user.id
    if user_id != OWNER_ID:
        return await query.answer('✗ ᴏɴʟʏ ᴏᴡɴᴇʀ ᴄᴀɴ ᴜsᴇ ᴛʜɪs!', show_alert=True)
    
    await query.answer()
    
    settings_data = await db.get_bot_settings()
    current_tutorial = settings_data.get('tutorial_link', 'ɴᴏᴛ sᴇᴛ')
    
    msg = f"""<b>sᴇᴛ ᴛᴜᴛᴏʀɪᴀʟ ʟɪɴᴋ:</b>

<b>ᴄᴜʀʀᴇɴᴛ:</b> <code>{current_tutorial}</code>

<i>sᴇɴᴅ ɴᴇᴡ ᴛᴜᴛᴏʀɪᴀʟ ʟɪɴᴋ:</i>
<b>ᴇxᴀᴍᴘʟᴇ:</b> <code>https://t.me/example/123</code>

<b>ᴛɪᴍᴇᴏᴜᴛ:</b> 60 seconds"""
    
    await query.message.edit_text(msg)
    
    try:
        res = await client.listen(query.message.chat.id, filters=filters.text, timeout=60)
        new_tutorial = res.text.strip()
        
        if new_tutorial and (new_tutorial.startswith('https://') or new_tutorial.startswith('http://')):
            await db.update_bot_setting('tutorial_link', new_tutorial)
            
            try:
                await res.delete()
            except:
                pass
            
            await query.message.edit_text(
                f"<b>✓ ᴛᴜᴛᴏʀɪᴀʟ ʟɪɴᴋ ᴜᴘᴅᴀᴛᴇᴅ!</b>\n\n<code>{new_tutorial}</code>",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_shortner'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
            )
        else:
            await query.message.edit_text(
                "<b>✗ ɪɴᴠᴀʟɪᴅ ʟɪɴᴋ!</b>",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_shortner'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
            )
    except ListenerTimeout:
        await query.message.edit_text(
            "<b>⏰ ᴛɪᴍᴇᴏᴜᴛ!</b>",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_shortner'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
        )

#===============================================================#

@Client.on_callback_query(filters.regex("^test_shortner$"), group=0)
async def test_shortner(client: Client, query: CallbackQuery):
    user_id = query.from_user.id
    admin_ids = await db.get_all_admins()
    if user_id != OWNER_ID and user_id not in admin_ids:
        return await query.answer('✗ ᴏɴʟʏ ᴀᴅᴍɪɴs ᴄᴀɴ ᴜsᴇ ᴛʜɪs!', show_alert=True)
    
    await query.answer()
    await query.message.edit_text("<b>🔄 ᴛᴇsᴛɪɴɢ sʜᴏʀᴛɴᴇʀ...</b>")
    
    settings_data = await db.get_bot_settings()
    short_url = settings_data.get('shortner_url', '')
    short_api = settings_data.get('shortner_api', '')
    
    try:
        test_url = "https://google.com"
        alias = generate_random_alphanumeric()
        api_url = f"https://{short_url}/api?api={short_api}&url={test_url}&alias={alias}"
        
        response = requests.get(api_url, timeout=10)
        rjson = response.json()
        
        if rjson.get("status") == "success" and response.status_code == 200:
            short_link = rjson.get("shortenedUrl", "")
            msg = f"""<b>✅ sʜᴏʀᴛɴᴇʀ ᴡᴏʀᴋɪɴɢ!</b>

<b>ᴛᴇsᴛ ᴜʀʟ:</b> <code>{test_url}</code>
<b>sʜᴏʀᴛ ᴜʀʟ:</b> <code>{short_link}</code>
<b>sᴛᴀᴛᴜs:</b> <code>{rjson.get('status')}</code>"""
        else:
            msg = f"""<b>❌ sʜᴏʀᴛɴᴇʀ ꜰᴀɪʟᴇᴅ!</b>

<b>sᴛᴀᴛᴜs ᴄᴏᴅᴇ:</b> <code>{response.status_code}</code>
<b>ʀᴇsᴘᴏɴsᴇ:</b> <code>{rjson}</code>"""
    except Exception as e:
        msg = f"<b>❌ ᴇʀʀᴏʀ:</b> <code>{str(e)}</code>"
    
    reply_markup = InlineKeyboardMarkup([[InlineKeyboardButton('‹ ʙᴀᴄᴋ', callback_data='settings_shortner'), InlineKeyboardButton('✗ ᴄʟᴏsᴇ', callback_data='close')]])
    await query.message.edit_text(msg, reply_markup=reply_markup)
