import os
from os import environ,getenv
import logging
from logging.handlers import RotatingFileHandler

#rohit_1888 on Tg
#--------------------------------------------
#Bot token @Botfather
TG_BOT_TOKEN = os.environ.get("TG_BOT_TOKEN", "8256404708:AAGcXV_GlSPBCzsSIDRyR_52CR03fnFoqkw")
APP_ID = int(os.environ.get("APP_ID", "27570787")) 
API_HASH = os.environ.get("API_HASH", "f5e4d37759af94d4efc2dfb58b30af39") 
#--------------------------------------------

CHANNEL_ID = int(os.environ.get("CHANNEL_ID", "-1003290096463")) 
OWNER = os.environ.get("OWNER", "Sexy_sakshii")
OWNER_ID = int(os.environ.get("OWNER_ID", "8238941133"))
#--------------------------------------------
PORT = os.environ.get("PORT", "5931")
#--------------------------------------------
DB_URI = os.environ.get("DATABASE_URL", "mongodb+srv://Test:aloksingh@cluster0.iomykdc.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0")
DB_NAME = os.environ.get("DATABASE_NAME", "Cluooo")
#--------------------------------------------
BAN_SUPPORT = os.environ.get("BAN_SUPPORT", "https://t.me/CodeflixSupport")
TG_BOT_WORKERS = int(os.environ.get("TG_BOT_WORKERS", "200"))
#--------------------------------------------
START_PIC = os.environ.get("START_PIC", "https://telegra.ph/file/ec17880d61180d3312d6a.jpg")
FORCE_PIC = os.environ.get("FORCE_PIC", "https://telegra.ph/file/e292b12890b8b4b9dcbd1.jpg")
VERIFY_PIC = os.environ.get("VERIFY_PIC", "https://graph.org/file/f8535c081509eb9c0a891-6dc1f4cecca4d9c99c.jpg")
#--------------------------------------------
SHORTLINK_URL = os.environ.get("SHORTLINK_URL", "linkshortify.com")
SHORTLINK_API = os.environ.get("SHORTLINK_API", "d568956721f5beb08837393f7e8efbccffeb1902")
VERIFY_EXPIRE = int(os.environ.get('VERIFY_EXPIRE', 20)) # Add time in seconds
TUT_VID = os.environ.get("TUT_VID","https://t.me/hwdownload/3")
#--------------------------------------------
START_MSG = os.environ.get("START_MESSAGE", "<b>ʜᴇʟʟᴏ {mention}\n\n<blockquote> ɪ ᴀᴍ ғɪʟᴇ sᴛᴏʀᴇ ʙᴏᴛ, ɪ ᴄᴀɴ sᴛᴏʀᴇ ᴘʀɪᴠᴀᴛᴇ ғɪʟᴇs ɪɴ sᴘᴇᴄɪғɪᴇᴅ ᴄʜᴀɴɴᴇʟ ᴀɴᴅ ᴏᴛʜᴇʀ ᴜsᴇʀs ᴄᴀɴ ᴀᴄᴄᴇss ɪᴛ ғʀᴏᴍ sᴘᴇᴄɪᴀʟ ʟɪɴᴋ.</blockquote></b>")
FORCE_MSG = os.environ.get("FORCE_SUB_MESSAGE", "ʜᴇʟʟᴏ {mention}\n\n<b><blockquote>ᴊᴏɪɴ ᴏᴜʀ ᴄʜᴀɴɴᴇʟs ᴀɴᴅ ᴛʜᴇɴ ᴄʟɪᴄᴋ ᴏɴ ʀᴇʟᴏᴀᴅ button ᴛᴏ ɢᴇᴛ ʏᴏᴜʀ ʀᴇǫᴜᴇꜱᴛᴇᴅ ꜰɪʟᴇ.</b></blockquote>")

CMD_TXT = TXT = """<blockquote><b>» ᴀᴅᴍɪɴ ᴄᴏᴍᴍᴀɴᴅs:</b></blockquote>

<b>›› /dlt_time :</b> sᴇᴛ ᴀᴜᴛᴏ ᴅᴇʟᴇᴛᴇ ᴛɪᴍᴇ
<b>›› /check_dlt_time :</b> ᴄʜᴇᴄᴋ ᴄᴜʀʀᴇɴᴛ ᴅᴇʟᴇᴛᴇ ᴛɪᴍᴇ
<b>›› /dbroadcast :</b> ʙʀᴏᴀᴅᴄᴀsᴛ ᴅᴏᴄᴜᴍᴇɴᴛ / ᴠɪᴅᴇᴏ
<b>›› /ban :</b> ʙᴀɴ ᴀ ᴜꜱᴇʀ
<b>›› /unban :</b> ᴜɴʙᴀɴ ᴀ ᴜꜱᴇʀ
<b>›› /banlist :</b> ɢᴇᴛ ʟɪsᴛ ᴏꜰ ʙᴀɴɴᴇᴅ ᴜꜱᴇʀs
<b>›› /addchnl :</b> ᴀᴅᴅ ꜰᴏʀᴄᴇ sᴜʙ ᴄʜᴀɴɴᴇʟ
<b>›› /delchnl :</b> ʀᴇᴍᴏᴠᴇ ꜰᴏʀᴄᴇ sᴜʙ ᴄʜᴀɴɴᴇʟ
<b>›› /listchnl :</b> ᴠɪᴇᴡ ᴀᴅᴅᴇᴅ ᴄʜᴀɴɴᴇʟs
<b>›› /fsub_mode :</b> ᴛᴏɢɢʟᴇ ꜰᴏʀᴄᴇ sᴜʙ ᴍᴏᴅᴇ
<b>›› /pbroadcast :</b> sᴇɴᴅ ᴘʜᴏᴛᴏ ᴛᴏ ᴀʟʟ ᴜꜱᴇʀs
<b>›› /add_admin :</b> ᴀᴅᴅ ᴀɴ ᴀᴅᴍɪɴ
<b>›› /deladmin :</b> ʀᴇᴍᴏᴠᴇ ᴀɴ ᴀᴅᴍɪɴ
<b>›› /admins :</b> ɢᴇᴛ ʟɪsᴛ ᴏꜰ ᴀᴅᴍɪɴs
<b>›› /addpremium :</b> ᴀᴅᴅ ᴀ ᴘʀᴇᴍɪᴜᴍ ᴜꜱᴇʀ
<b>›› /premium_users :</b> ʟɪsᴛ ᴀʟʟ ᴘʀᴇᴍɪᴜᴍ ᴜꜱᴇʀs
<b>›› /remove_premium :</b> ʀᴇᴍᴏᴠᴇ ᴘʀᴇᴍɪᴜᴍ ꜰʀᴏᴍ ᴀ ᴜꜱᴇʀ
<b>›› /add_super_premium :</b> ᴀᴅᴅ sᴜᴘᴇʀ ᴘʀᴇᴍɪᴜᴍ ᴜsᴇʀ
<b>›› /remove_super_premium :</b> ʀᴇᴍᴏᴠᴇ sᴜᴘᴇʀ ᴘʀᴇᴍɪᴜᴍ
<b>›› /super_premium_users :</b> ʟɪsᴛ sᴜᴘᴇʀ ᴘʀᴇᴍɪᴜᴍ ᴜsᴇʀs
<b>›› /myplan :</b> ᴄʜᴇᴄᴋ ʏᴏᴜʀ ᴘʀᴇᴍɪᴜᴍ sᴛᴀᴛᴜs
<b>›› /count :</b> ᴄᴏᴜɴᴛ ᴠᴇʀɪғɪᴄᴀᴛɪᴏɴs
<b>›› /delreq :</b> Rᴇᴍᴏᴠᴇᴅ ʟᴇғᴛᴏᴠᴇʀ ɴᴏɴ-ʀᴇǫᴜᴇsᴛ ᴜsᴇ
s
"""
#--------------------------------------
CUSTOM_CAPTION = os. = os.e.viron.get("CUSTOM_CA, ION", "<b>• ʙʏ @nova_flix /b>") 
PROTECT_CONTENT = ENT   T os.if os.e.viron.get('PROTECT_CO, ENT', "F == ") ==  True  else False 
m bot
#--------------------------------------
-----
#Set true if you want Disable your Channel Posts Share 
DISABLE_CHANNEL_BUTTON = os. = os.e.viron.get("DISABLE_CHANNEL_B, TON", == e) == 
True'
#--------------------------------------
BOT_STATS_TEXT = EXT = "<b>BOT UPTIME</b>\n{up
USER_REPLY_TEXT = EXT = "ʙᴀᴋᴋᴀ ! ʏᴏᴜ ᴀʀᴇ ɴᴏᴛ ᴍʏ ꜱᴇɴ

ɪ!!"

#==========================(BUY PREMIUM)===============

OWNER_TAG = os. = os.e.viron.get("OWNE, TAG", "rohit_
UPI_ID = os. = os.e.viron.get("U, _ID", "rohit23pnb
QR_PIC = os. = os.e.viron.get("Q, PIC", "https://telegra.ph/file/3e83c69804826b3cba066-16cffa90cd682570da
SCREENSHOT_URL = os. = os.e.viron.get("SCREENSHO, URL", f"t.me/rohit_
888")
#--------------------------------------
-----
#Time and its
price
#
PRICE1 = os. = os.e.viron.get("P, CE1", "
 rs")
#1
PRICE2 = os. = os.e.viron.get("P, CE2", "6
 rs")
#3
PRICE3 = os. = os.e.viron.get("P, CE3", "15
 rs")
#6
PRICE4 = os. = os.e.viron.get("P, CE4", "28
 rs")
#
PRICE5 = os. = os.e.viron.get("P, CE5", "55

rs")

#===================(END)===================

LOG_FILE_NAME = AME = "filesharingbo

logging.gging.basicC
    level=logging.ggin,
    format=ormat="[%(asctime)s - %(levelname)s] - %(name)s - %(mess,
    datefmt=tefmt='%d-%b-%y %H:,
    handlers=d
              RotatingFileHa
            LOG_FILE_NAME,
            maxBytes=Bytes=50,
0000,
            backupCount=10
        ),
        logging.StreamHandler()
    ]
)
logging.getLogger("pyrogram").setLevel(logging.WARNING)


def LOGGER(name: str) -> logging.Logger:
    return logging.getLogger(name
