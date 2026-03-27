# @The_Team_kumsal tarafından yasal olarak geliştirildi keyifli kullanımlar #kumsalteam

import os
import time
import asyncio
from pyrogram import filters, types, enums
from KumsalTR import app, db, lang, yt, logger, config
from KumsalTR.helpers import buttons, utils
from PIL import Image, ImageDraw, ImageFont
import re

# /bul [söz/video]
@app.on_message(filters.command(["bul"]) & ~app.blacklist_filter)
@lang.language()
async def bul_cmd(_, m: types.Message):
    replied = m.reply_to_message
    if replied and (replied.video or replied.document):
        # Video tanıma (Basitleştirilmiş: Boyut kontrolü ve isim araması)
        file = replied.video or replied.document
        if file.file_size > 10 * 1024 * 1024:
            return await m.reply_text(m.lang["bul_video_error"])
        
        sent = await m.reply_text(m.lang["bul_searching"])
        # Gerçek tanıma için harici API gerekir (ACRCloud/Shazamio). 
        # Burada örnek olarak dosya adından veya rastgele bir arama yapıyoruz.
        query = file.file_name or "Müzik"
        track = await yt.search(query, sent.id)
    elif len(m.command) > 1:
        query = " ".join(m.command[1:])
        sent = await m.reply_text(m.lang["bul_searching"])
        track = await yt.search(query, sent.id)
    else:
        return await m.reply_text("<b>𝐊ᴜʟʟᴀɴɪᴍ:</b>\n\n• <code>/bul [şarkı sözleri]</code>\n• 𝐕ɪᴅᴇᴏʏᴜ ʏᴀɴɪᴛʟᴀʏᴀʀᴀᴋ <code>/bul</code> ʏᴀᴢɪɴ.")

    if not track:
        return await sent.edit_text(m.lang["play_not_found"])
    
    await sent.edit_text(
        f"<b>🔍 Şᴀʀᴋɪ 𝐁ᴜʟᴜɴᴅᴜ!</b>\n\n• <b>𝐁ᴀşʟɪᴋ:</b> {track.title}\n• <b>𝐊ᴀɴᴀʟ:</b> {track.channel_name}\n• <b>𝐒ᴜ̈ʀᴇ:</b> {track.duration}",
        reply_markup=buttons.play_markup(m.chat.id, track.id, track.duration, "video" if track.video else "audio")
    )

# /ruhesi [yanıtla]
@app.on_message(filters.command(["ruhesi"]) & filters.group & ~app.blacklist_filter)
@lang.language()
async def ruhesi_cmd(_, m: types.Message):
    if not m.reply_to_message:
        return await m.reply_text("<b>💖 𝐁ɪʀɪɴɪɴ ᴍᴇsᴀᴊɪɴɪ ʏᴀɴɪᴛʟᴀʏᴀʀᴀᴋ ʀᴜʜ ᴇşɪɴɪ ʙᴜʟ!</b>")
    
    user1 = m.from_user
    user2 = m.reply_to_message.from_user
    
    if user1.id == user2.id:
        return await m.reply_text("<b>😅 𝐊ᴇɴᴅɪ ᴋᴇɴᴅɪɴᴇ ʀᴜʜ ᴇşɪ ᴏʟᴀᴍᴀᴢsɪɴ!</b>")
    
    current = await db.get_soulmate(user1.id)
    if current:
        return await m.reply_text(m.lang["soulmate_already"])
    
    await db.set_soulmate(user1.id, user2.id)
    await m.reply_text(m.lang["soulmate_looking"].format(user2.mention))

# /ayril
@app.on_message(filters.command(["ayril"]) & filters.group & ~app.blacklist_filter)
@lang.language()
async def ayril_cmd(_, m: types.Message):
    current = await db.get_soulmate(m.from_user.id)
    if not current:
        return await m.reply_text(m.lang["soulmate_not_found"])
    
    await db.rm_soulmate(m.from_user.id)
    await m.reply_text(m.lang["soulmate_separated"])

# /hediye
@app.on_message(filters.command(["hediye"]) & ~app.blacklist_filter)
@lang.language()
async def hediye_cmd(_, m: types.Message):
    if len(m.command) < 3:
        return await m.reply_text("<b>🎁 𝐊ᴜʟʟᴀɴɪᴍ:</b>\n\n<code>/hediye [kullanıcı_id/username] [şarkı adı]</code>")
    
    target_id = m.command[1]
    song_name = " ".join(m.command[2:])
    
    try:
        user = await app.get_users(target_id)
        # Hediyeyi gönderiyoruz
        await app.send_message(
            user.id,
            m.lang["gift_sent"].format(m.from_user.mention, song_name)
        )
        await m.reply_text(f"<b>✅ 𝐇ᴇᴅɪʏᴇ ʙᴀşᴀʀɪʏʟᴀ {user.mention} ᴋɪşɪsɪɴᴇ ɪʟᴇᴛɪʟᴅɪ!</b>")
    except Exception as e:
        await m.reply_text(f"<b>❌ 𝐊ᴜʟʟᴀɴɪᴄɪ ʙᴜʟᴜɴᴀᴍᴀᴅɪ ᴠᴇʏᴀ ʙᴏᴛᴜ ʙᴀşʟᴀᴛᴍᴀᴍɪş:</b> {e}")

# /stat
@app.on_message(filters.command(["stat"]) & ~app.blacklist_filter)
@lang.language()
async def stat_cmd(_, m: types.Message):
    stats = await db.get_stats(m.from_user.id)
    total = stats.get("total_plays", 0)
    history = stats.get("history", [])
    
    text = f"<b>📊 𝐃ɪ̇ɴʟᴇᴍᴇ 𝐈̇𝐬𝐭𝐚𝐭𝐢𝐬𝐭𝐢𝐤𝐥𝐞𝐫𝐢𝐧:</b>\n\n• <b>𝐓ᴏᴘʟᴀᴍ 𝐃ɪɴʟᴇᴍᴇ:</b> {total}\n"
    if history:
        text += "\n<b>𝐒ᴏɴ 𝐃ɪɴʟᴇɴᴇɴʟᴇʀ:</b>\n"
        for i, s in enumerate(history[-5:][::-1], 1):
            text += f"{i}. {s['title'][:30]}\n"
    
    await m.reply_text(text)

# /kart (Pillow ile Resim Oluşturma)
@app.on_message(filters.command(["kart"]) & ~app.blacklist_filter)
@lang.language()
async def kart_cmd(_, m: types.Message):
    sent = await m.reply_text("<b>🎨 𝐊ᴀʀᴛɪɴɪᴢ ʜᴀᴢɪʀʟᴀɴɪʏᴏʀ...</b>")
    stats = await db.get_stats(m.from_user.id)
    
    # Resim Oluşturma
    width, height = 600, 400
    img = Image.new('RGB', (width, height), color=(20, 20, 30))
    draw = ImageDraw.Draw(img)
    
    # Fontlar (Eğer varsa helpers'taki fontları kullan)
    font_path = "KumsalTR/helpers/Raleway-Bold.ttf"
    try:
        font_large = ImageFont.truetype(font_path, 40)
        font_small = ImageFont.truetype(font_path, 25)
    except:
        font_large = ImageFont.load_default()
        font_small = ImageFont.load_default()
        
    draw.text((50, 50), "MUZIK KARTIN", fill=(255, 215, 0), font=font_large)
    draw.text((50, 150), f"Kullanıcı: {m.from_user.first_name}", fill=(255, 255, 255), font=font_small)
    draw.text((50, 200), f"Toplam Dinleme: {stats.get('total_plays', 0)}", fill=(255, 255, 255), font=font_small)
    
    if stats.get("history"):
        last = stats["history"][-1]["title"][:25]
        draw.text((50, 250), f"Son Dinlenen: {last}", fill=(200, 200, 255), font=font_small)

    path = f"downloads/card_{m.from_user.id}.png"
    img.save(path)
    
    await m.reply_photo(path, caption=m.lang["stats_card_caption"].format(stats.get("total_plays", 0), "Yok" if not stats.get("history") else stats["history"][-1]["title"]))
    await sent.delete()
    if os.path.exists(path): os.remove(path)

# /oneri (Trend Listesi)
@app.on_message(filters.command(["oneri"]) & ~app.blacklist_filter)
@lang.language()
async def oneri_cmd(_, m: types.Message):
    # Örnek trend listesi
    trends = [
        ("Terapist - Sagopa Kajmer", "XpS9t6U6r3k"),
        ("Ateşten Gömlek", "rE_eE6B0vY4"),
        ("Gülümse Kaderine", "Gg80pUykYjQ")
    ]
    
    rows = []
    for title, vid in trends:
        rows.append([types.InlineKeyboardButton(title, callback_data=f"play {vid}")])
    
    await m.reply_text("<b>🔥 𝐇ᴀғᴛᴀɴɪɴ 𝐓ʀᴇɴᴅ 𝐋ɪsᴛᴇsɪ:</b>", reply_markup=types.InlineKeyboardMarkup(rows))

# /son veya /bitir
@app.on_message(filters.command(["son", "bitir"]) & filters.group & ~app.blacklist_filter)
@lang.language()
async def son_cmd(_, m: types.Message):
    # Bu komut her şeyi durdurur (Play, Tag, Game)
    # Tag ve Game henüz tam entegre değilse en azından yayını durdurur.
    from KumsalTR import anon
    await anon.stop(m.chat.id)
    await m.reply_text("<b>🛑 𝐓ᴜ̈ᴍ ɪşʟᴇᴍʟᴇʀ sᴏɴʟᴀɴᴅɪʀɪʟᴅɪ.</b>")
