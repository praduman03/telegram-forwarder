from telethon import TelegramClient, events
from telethon.tl.types import MessageMediaPhoto, MessageMediaDocument
from dotenv import load_dotenv
from datetime import timedelta
import os, asyncio, random, datetime, time, traceback

load_dotenv()
api_id = int(os.getenv("API_ID"))
api_hash = os.getenv("API_HASH")

SOURCE_NAME = "Alpha OTA Batch - CDS 1 2026"
TARGET_NAME = "First Supersonics"

client = TelegramClient("forwarder_session", api_id, api_hash)


async def get_chat_by_name(name: str):
    async for dialog in client.iter_dialogs():
        if dialog.name.strip().lower() == name.strip().lower():
            print(f"✅ Found '{name}' → ID: {dialog.id} | Type: {type(dialog.entity).__name__}")
            return dialog.entity
    raise ValueError(f"❌ Chat named '{name}' not found. Make sure you have access to it.")


async def describe_message(event):
    msg = event.message
    if msg.media:
        if isinstance(msg.media, MessageMediaPhoto):
            return "📸 Photo"
        elif isinstance(msg.media, MessageMediaDocument):
            mime = msg.file.mime_type if msg.file else "document"
            return f"📎 {mime}"
    elif msg.message:
        return "💬 Text"
    else:
        return "❓ Unknown"


async def run_forwarder():
    await client.connect()
    if not await client.is_user_authorized():
        print("🔐 Not logged in — starting fresh login...")
        await client.start()
    else:
        print("✅ Already logged in.")

    source = await get_chat_by_name(SOURCE_NAME)
    target = await get_chat_by_name(TARGET_NAME)
    print(f"🚀 Forwarding messages from '{SOURCE_NAME}' → '{TARGET_NAME}'\n")

    @client.on(events.NewMessage(chats=source))
    async def handler(event):
        try:
            msg_type = await describe_message(event)
            msg_date_ist = event.message.date + timedelta(hours=5, minutes=30)
            delay = random.uniform(2, 6)
            await asyncio.sleep(delay)
            await client.forward_messages(target, event.message)
            print(f"[{msg_date_ist}] ✅ Forwarded {msg_type} (ID {event.id}) after {delay:.2f}s delay")
        except Exception as e:
            print(f"⚠️ Error forwarding message {event.id}: {e}")

    await client.run_until_disconnected()


async def main():
    retry_count = 0
    while True:
        try:
            await run_forwarder()
        except KeyboardInterrupt:
            print("🛑 Manually stopped by user.")
            break
        except Exception as e:
            retry_count += 1
            print(f"\n🚨 Error occurred (attempt {retry_count}): {e}")
            traceback.print_exc()
            print("⏳ Waiting 10 seconds before retrying...\n")
            await asyncio.sleep(10)
        finally:
            if client.is_connected():
                await client.disconnect()
            print("🔁 Restarting forwarder...\n")


if __name__ == "__main__":
    asyncio.run(main())
