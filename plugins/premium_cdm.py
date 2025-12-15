from pyrogram import Client, filters
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from bot import Bot
from config import *
from helper_func import admin
from database.database import *
from database.db_premium import *
from database.premium_database import (
    add_super_premium,
    remove_super_premium,
    is_super_premium_user,
    check_super_premium_plan,
    super_premium_collection
)
from pytz import timezone
from datetime import datetime


# ==================== REGULAR PREMIUM COMMANDS ====================

@Bot.on_message(filters.command('myplan') & filters.private)
async def check_plan(client: Client, message: Message):
    user_id = message.from_user.id
    
    # Check Super Premium first (priority)
    super_status = await check_super_premium_plan(user_id)
    if "active" in super_status.lower():
        await message.reply(
            f"🌟 **SUPER PREMIUM STATUS** 🌟\n\n"
            f"{super_status}\n\n"
            f"🎁 Your Benefits:\n"
            f"✅ No verification required\n"
            f"✅ Can forward protected files\n"
            f"✅ No ads\n"
            f"✅ Priority support"
        )
        return
    
    # Check Regular Premium
    status_message = await check_user_plan(user_id)
    if "active" in status_message.lower():
        await message.reply(
            f"⭐ **PREMIUM STATUS** ⭐\n\n"
            f"{status_message}\n\n"
            f"✅ No verification required\n"
            f"✅ Ad-free experience"
        )
    else:
        await message.reply(
            f"{status_message}\n\n"
            f"💡 Upgrade to Premium for better experience!\n"
            f"Use /commands to see premium options"
        )


@Bot.on_message(filters.command('addpremium') & filters.private & admin)
async def add_premium_user_command(client, msg):
    if len(msg.command) != 4:
        await msg.reply_text(
            "Usage: /addpremium <user_id> <time_value> <time_unit>\n\n"
            "Time Units:\n"
            "s - seconds\n"
            "m - minutes\n"
            "h - hours\n"
            "d - days\n"
            "y - years\n\n"
            "Examples:\n"
            "/addpremium 123456789 30 m → 30 minutes\n"
            "/addpremium 123456789 2 h → 2 hours\n"
            "/addpremium 123456789 1 d → 1 day\n"
            "/addpremium 123456789 1 y → 1 year"
        )
        return

    try:
        user_id = int(msg.command[1])
        time_value = int(msg.command[2])
        time_unit = msg.command[3].lower()

        expiration_time = await add_premium(user_id, time_value, time_unit)

        await msg.reply_text(
            f"✅ User `{user_id}` added as a premium user for {time_value} {time_unit}.\n"
            f"Expiration Time: `{expiration_time}`"
        )

        await client.send_message(
            chat_id=user_id,
            text=(
                f"🎉 Premium Activated!\n\n"
                f"You have received premium access for `{time_value} {time_unit}`.\n"
                f"Expires on: `{expiration_time}`"
            ),
        )

    except ValueError:
        await msg.reply_text("❌ Invalid input. Please ensure user ID and time value are numbers.")
    except Exception as e:
        await msg.reply_text(f"⚠️ An error occurred: `{str(e)}`")


@Bot.on_message(filters.command('remove_premium') & filters.private & admin)
async def pre_remove_user(client: Client, msg: Message):
    if len(msg.command) != 2:
        await msg.reply_text("Usage: /remove_premium <user_id>")
        return
    try:
        user_id = int(msg.command[1])
        await remove_premium(user_id)
        await msg.reply_text(f"✅ User {user_id} has been removed from premium.")
        
        try:
            await client.send_message(
                chat_id=user_id,
                text="⚠️ Your premium subscription has been revoked."
            )
        except:
            pass
    except ValueError:
        await msg.reply_text("❌ User ID must be an integer or not available in database.")


@Bot.on_message(filters.command('premium_users') & filters.private & admin)
async def list_premium_users_command(client, message):
    ist = timezone("Asia/Kolkata")
    premium_users_cursor = collection.find({})
    premium_user_list = ['⭐ Active Premium Users:\n']
    current_time = datetime.now(ist)

    async for user in premium_users_cursor:
        user_id = user["user_id"]
        expiration_timestamp = user["expiration_timestamp"]

        try:
            expiration_time = datetime.fromisoformat(expiration_timestamp).astimezone(ist)
            remaining_time = expiration_time - current_time

            if remaining_time.total_seconds() <= 0:
                await collection.delete_one({"user_id": user_id})
                continue

            user_info = await client.get_users(user_id)
            username = user_info.username if user_info.username else "No Username"
            first_name = user_info.first_name
            mention = user_info.mention

            days, hours, minutes, seconds = (
                remaining_time.days,
                remaining_time.seconds // 3600,
                (remaining_time.seconds // 60) % 60,
                remaining_time.seconds % 60,
            )
            expiry_info = f"{days}d {hours}h {minutes}m {seconds}s left"

            premium_user_list.append(
                f"\nUserID: <code>{user_id}</code>\n"
                f"User: @{username}\n"
                f"Name: {mention}\n"
                f"Expiry: {expiry_info}"
            )
        except Exception as e:
            premium_user_list.append(
                f"\nUserID: <code>{user_id}</code>\n"
                f"Error: Unable to fetch user details"
            )

    if len(premium_user_list) == 1:
        await message.reply_text("I found 0 active premium users in my DB")
    else:
        await message.reply_text("\n".join(premium_user_list), parse_mode=None)


# ==================== SUPER PREMIUM COMMANDS ====================

@Bot.on_message(filters.command('add_super_premium') & filters.private & admin)
async def add_super_premium_user_command(client, msg):
    if len(msg.command) != 4:
        await msg.reply_text(
            "🌟 **SUPER PREMIUM** 🌟\n\n"
            "Usage: /add_super_premium <user_id> <time_value> <time_unit>\n\n"
            "Time Units: s, m, h, d, y\n\n"
            "Examples:\n"
            "/add_super_premium 123456789 30 d → 30 days\n"
            "/add_super_premium 123456789 1 y → 1 year\n\n"
            "✨ Super Premium Benefits:\n"
            "• No verification\n"
            "• Can forward protected files\n"
            "• Ad-free experience\n"
            "• Priority support"
        )
        return

    try:
        user_id = int(msg.command[1])
        time_value = int(msg.command[2])
        time_unit = msg.command[3].lower()

        expiration_time = await add_super_premium(user_id, time_value, time_unit)

        await msg.reply_text(
            f"✅ **SUPER PREMIUM ACTIVATED**\n\n"
            f"User: `{user_id}`\n"
            f"Duration: {time_value} {time_unit}\n"
            f"Expires: `{expiration_time}`\n\n"
            f"🎁 Benefits Unlocked:\n"
            f"✅ No verification required\n"
            f"✅ Can forward protected files\n"
            f"✅ No advertisements\n"
            f"✅ Priority support"
        )

        try:
            await client.send_message(
                chat_id=user_id,
                text=(
                    f"🌟 **SUPER PREMIUM ACTIVATED!** 🌟\n\n"
                    f"Congratulations! You now have Super Premium access.\n\n"
                    f"📅 Duration: `{time_value} {time_unit}`\n"
                    f"⏰ Expires: `{expiration_time}`\n\n"
                    f"🎁 Your Exclusive Benefits:\n"
                    f"✅ Skip all verification\n"
                    f"✅ Forward any file (even protected)\n"
                    f"✅ Zero advertisements\n"
                    f"✅ VIP support\n\n"
                    f"Thank you for upgrading! 💎"
                ),
            )
        except:
            pass

    except ValueError:
        await msg.reply_text("❌ Invalid input. User ID and time value must be numbers.")
    except Exception as e:
        await msg.reply_text(f"⚠️ Error: `{str(e)}`")


@Bot.on_message(filters.command('remove_super_premium') & filters.private & admin)
async def remove_super_premium_user(client: Client, msg: Message):
    if len(msg.command) != 2:
        await msg.reply_text("Usage: /remove_super_premium <user_id>")
        return
    
    try:
        user_id = int(msg.command[1])
        
        # Check if user exists
        if not await is_super_premium_user(user_id):
            await msg.reply_text(f"❌ User {user_id} is not a super premium member.")
            return
        
        await remove_super_premium(user_id)
        await msg.reply_text(f"✅ User `{user_id}` removed from Super Premium.")
        
        try:
            await client.send_message(
                chat_id=user_id,
                text=(
                    "⚠️ **SUPER PREMIUM REVOKED**\n\n"
                    "Your Super Premium subscription has been cancelled.\n\n"
                    "Contact admin for more information."
                )
            )
        except:
            pass
            
    except ValueError:
        await msg.reply_text("❌ Invalid user ID")
    except Exception as e:
        await msg.reply_text(f"⚠️ Error: `{str(e)}`")


@Bot.on_message(filters.command('super_premium_users') & filters.private & admin)
async def list_super_premium_users_command(client, message):
    ist = timezone("Asia/Kolkata")
    super_premium_users_cursor = super_premium_collection.find({})
    super_premium_user_list = ['🌟 **SUPER PREMIUM USERS** 🌟\n']
    current_time = datetime.now(ist)
    count = 0

    async for user in super_premium_users_cursor:
        user_id = user["user_id"]
        expiration_timestamp = user["expiration_timestamp"]

        try:
            expiration_time = datetime.fromisoformat(expiration_timestamp).astimezone(ist)
            remaining_time = expiration_time - current_time

            if remaining_time.total_seconds() <= 0:
                await super_premium_collection.delete_one({"user_id": user_id})
                continue

            count += 1
            user_info = await client.get_users(user_id)
            username = user_info.username if user_info.username else "No Username"
            mention = user_info.mention

            days, hours, minutes, seconds = (
                remaining_time.days,
                remaining_time.seconds // 3600,
                (remaining_time.seconds // 60) % 60,
                remaining_time.seconds % 60,
            )
            expiry_info = f"{days}d {hours}h {minutes}m {seconds}s"

            super_premium_user_list.append(
                f"\n{count}. UserID: <code>{user_id}</code>\n"
                f"   User: @{username}\n"
                f"   Name: {mention}\n"
                f"   ⏰ Expiry: {expiry_info} left"
            )
        except Exception as e:
            count += 1
            super_premium_user_list.append(
                f"\n{count}. UserID: <code>{user_id}</code> - Error fetching details"
            )

    if len(super_premium_user_list) == 1:
        await message.reply_text("No active super premium users found in database.")
    else:
        footer = f"\n\n📊 Total: {count} Super Premium Users"
        await message.reply_text("\n".join(super_premium_user_list) + footer)


# ==================== UTILITY COMMANDS ====================

@Bot.on_message(filters.command("count") & filters.private & admin)
async def total_verify_count_cmd(client, message: Message):
    total = await db.get_total_verify_count()
    await message.reply_text(f"📊 Tᴏᴛᴀʟ ᴠᴇʀɪғɪᴇᴅ ᴛᴏᴋᴇɴs ᴛᴏᴅᴀʏ: <b>{total}</b>")


@Bot.on_message(filters.command('commands') & filters.private & admin)
async def bcmd(bot: Bot, message: Message):        
    reply_markup = InlineKeyboardMarkup([[InlineKeyboardButton("• ᴄʟᴏsᴇ •", callback_data="close")]])
    await message.reply(text=CMD_TXT, reply_markup=reply_markup, quote=True)
