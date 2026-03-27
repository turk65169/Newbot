# @The_Team_kumsal tarafından yasal olarak geliştirildi keyifli kullanımlar #kumsalteam

import os
import random
import asyncio
import re
import time
from pyrogram import filters, types
from KumsalTR import app, db, lang, logger, config

# Active quizzes: {chat_id: {round_data...}}
QUIZ_STATE: dict[int, dict] = {}

SONG_POOL = [
    ("Blok3 - Git", "v_r-5V8-88E"),
    ("Gülden - Mendil", "yOn_8cK7Qsc"),
    ("Mabel Matiz - Sarışın", "XpS9t6U6r3k"),
    ("Semicenk - Pişman Değilim", "WreX7kI5O08"),
    ("Kofn - Bi Tek Ben Anlarım", "692v-W_nC1w"),
    ("Edis - Arıyorum", "XpS96pS9XpS"),
    ("Tarkan - Geççek", "XpS9t6U6r3k"),
    ("Kurtuluş Kuş - Manolya", "XpS9t6U6r3k"),
    ("Hadise - Feryat", "fW_nC1w692v"),
    ("Zeynep Bastık - Lan", "8cK7QscyOn_"),
    ("Uzi - Arasan da", "V8-88Ev_r-5"),
    ("Çakal - İmdat", "5V8-88Ev_r-"),
    ("Motive - 10MG", "XpS9t6U6r3k"),
    ("Gunes - NKBBI", "yOn_8cK7Qsc"),
    ("Derya Uluğ - Yansıma", "WreX7kI5O08"),
    ("Simge - Aşkın Olayım", "1yOn_8cK7Qsc"),
    ("Gülşen - Lolipop", "m-XpS9t6U6r3k"),
    ("Hande Yener - Benden Sonra", "692v-W_nC1w"),
    ("Aleyna Tilki - Take It or Leave It", "V8-88E_r-5"),
    ("The Weeknd - Blinding Lights", "4NRXx6vg8pQ"),
    ("Dua Lipa - Levitating", "TUVcZfQe-Kw"),
    ("Harry Styles - As It Was", "H5v3k_AL8Mc"),
    ("Sia - Unstoppable", "axqC7vK2tC8"),
    ("Rihanna - Diamonds", "lWA2pjMjpDc"),
    ("Imagine Dragons - Believer", "7wtfhZwyrcc"),
    ("Coldplay - Yellow", "yKnkuYpObBw"),
    ("Linkin Park - In the End", "eVTXPUF4Oz4"),
    ("Eminem - Without Me", "YVkUvmDQZHY"),
    ("Lady Gaga - Bad Romance", "qrO4AUmcmwU"),
    ("Adele - Rolling in the Deep", "rYEDA3JcQqw"),
    ("Billie Eilish - Bad Guy", "DyDfg6wuaSA"),
    ("Drake - One Dance", "qL7zrW0A44c"),
    ("Doja Cat - Say So", "pok8H_KF1FA"),
    ("Post Malone - Circles", "wXhTHyIgQ_U")
]

def normalize(text):
    # Remove symbols and lowercase
    return re.sub(r'[^a-zA-Z0-9]', '', text.lower())

async def get_snippet(vid_id):
    path = f"downloads/quiz_{vid_id}.ogg"
    if os.path.exists(path): return path
    
    start = random.randint(30, 90)
    # Using yt-dlp to download directly as ogg
    cmd = [
        "yt-dlp",
        "-x",
        "--audio-format", "vorbis",
        "--id",
        "--postprocessor-args", f"-ss {start} -t 20",
        f"https://www.youtube.com/watch?v={vid_id}",
        "-o", f"downloads/quiz_%(id)s.%(ext)s"
    ]
    
    proc = await asyncio.create_subprocess_exec(*cmd)
    await proc.wait()
    return path if os.path.exists(path) else None

@app.on_message(filters.command(["yarisma"]) & filters.group & ~app.blacklist_filter)
@lang.language()
async def start_quiz_cmd(_, m: types.Message):
    chat_id = m.chat.id
    if chat_id in QUIZ_STATE:
        return await m.reply_text(m.lang["quiz_started_already"])
    
    QUIZ_STATE[chat_id] = {
        "round": 0,
        "wrong_rounds": 0,
        "scores": {},
        "answer": None,
        "winner_found": asyncio.Event(),
        "active": True
    }
    
    asyncio.create_task(quiz_loop(chat_id, m.lang))

async def quiz_loop(chat_id, _lang):
    state = QUIZ_STATE.get(chat_id)
    if not state: return

    while state["active"]:
        state["round"] += 1
        state["winner_found"].clear()
        
        if state["wrong_rounds"] >= 4:
            await app.send_message(chat_id, _lang["quiz_inactive"].format(4))
            break

        # Pick a song
        name, vid = random.choice(SONG_POOL)
        state["answer"] = name
        
        await app.send_message(chat_id, _lang["quiz_round"].format(state["round"], 30))
        snippet = await get_snippet(vid)
        
        if not snippet:
            await asyncio.sleep(2)
            continue
        
        await app.send_voice(chat_id, snippet)
        
        # Wait for winner or timeout
        try:
            await asyncio.wait_for(state["winner_found"].wait(), timeout=30)
            # Someone won!
            state["wrong_rounds"] = 0
        except asyncio.TimeoutError:
            # Nobody won
            state["wrong_rounds"] += 1
            await app.send_message(chat_id, _lang["quiz_timeout"].format(name))
        
        if snippet and os.path.exists(snippet):
            os.remove(snippet)
            
        await asyncio.sleep(5) # Delay between rounds

    # Final results
    await end_quiz_logic(chat_id, _lang)

async def end_quiz_logic(chat_id, _lang):
    state = QUIZ_STATE.get(chat_id)
    if not state: return
    
    scores_dict = state["scores"]
    results_text = "<b>𝐊𝐈̇𝐌𝐒𝐄 𝐏𝐔𝐀𝐍 𝐀𝐋𝐀𝐌𝐀𝐃𝐈!</b>"
    
    if scores_dict:
        sorted_sc = sorted(scores_dict.items(), key=lambda x: x[1][1], reverse=True)
        results_text = ""
        for i, (uid, (mention, pts)) in enumerate(sorted_sc, 1):
            results_text += f"{i}. {mention} ({pts} Puan)\n"
            
    await app.send_message(chat_id, _lang["quiz_final"].format(results_text))
    QUIZ_STATE.pop(chat_id, None)

@app.on_message(filters.text & filters.group & ~app.blacklist_filter, group=10)
async def quiz_answer_hndlr(_, m: types.Message):
    chat_id = m.chat.id
    if chat_id not in QUIZ_STATE: return
    
    state = QUIZ_STATE[chat_id]
    if not state.get("answer"): return
    
    guess = normalize(m.text)
    answer = normalize(state["answer"])
    
    if len(guess) < 3: return # Ignore short guesses
    
    if answer in guess or guess in answer:
        # Correct!
        uid = m.from_user.id
        if uid not in state["scores"]:
            state["scores"][uid] = [m.from_user.mention, 0]
        
        state["scores"][uid][1] += 10
        await db.add_quiz_score(uid, 10)
        
        await m.reply_text(m.lang["quiz_winner"].format(m.from_user.mention, 10))
        state["answer"] = None # Avoid double scoring
        state["winner_found"].set()

@app.on_message(filters.command(["son", "bitir"]) & filters.group & ~app.blacklist_filter)
@lang.language()
async def stop_quiz_cmd(_, m: types.Message):
    chat_id = m.chat.id
    if chat_id in QUIZ_STATE:
        QUIZ_STATE[chat_id]["active"] = False
        QUIZ_STATE[chat_id]["winner_found"].set() # Break wait
        await m.reply_text("<b>🛑 𝐘𝐀𝐑𝐈𝐒̧𝐌𝐀 𝐃𝐔𝐑𝐃𝐔𝐑𝐔𝐋𝐃𝐔.</b>")
    
    from KumsalTR import anon
    await anon.stop(chat_id)
