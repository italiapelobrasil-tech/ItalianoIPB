import os
from telegram import Update, Voice
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import openai
from gtts import gTTS

# Coloque suas chaves
TELEGRAM_TOKEN = ""
OPENAI_API_KEY = ""
openai.api_key = OPENAI_API_KEY

# Iniciar o bot
app = Application.builder().token(TELEGRAM_TOKEN).build()

# Função para iniciar
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Ciao! 🎙️ Mandami un audio o un testo in italiano!")

# Função para quando mandam áudio
async def audio_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    file = await update.message.voice.get_file()
    file_path = "audio.ogg"
    await file.download_to_drive(file_path)

    # Transcreve com Whisper
    with open(file_path, "rb") as f:
        transcript = openai.Audio.transcriptions.create(model="whisper-1", file=f)

    user_text = transcript.text

    # Gera resposta em italiano
    response = openai.ChatCompletion.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": f"Rispondi in italiano come un insegnante: {user_text}"}]
    )
    reply_text = response.choices[0].message["content"]

    # Converte resposta em áudio
    tts = gTTS(reply_text, lang="it")
    tts.save("reply.mp3")

    await update.message.reply_audio(audio=open("reply.mp3", "rb"), caption=reply_text)

# Função para mensagens de texto
async def text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text

    response = openai.ChatCompletion.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": f"Rispondi in italiano come un insegnante: {user_text}"}]
    )
    reply_text = response.choices[0].message["content"]

    # Responde em texto
    await update.message.reply_text(reply_text)

    # E também em áudio
    tts = gTTS(reply_text, lang="it")
    tts.save("reply.mp3")
    await update.message.reply_audio(audio=open("reply.mp3", "rb"))

# Handlers
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.VOICE, audio_handler))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_handler))

print("Bot rodando...")
app.run_polling()
