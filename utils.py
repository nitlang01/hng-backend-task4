import asyncio

async def schedule_task(delay_minutes: int, message: str, channel_id: str):
    await asyncio.sleep(delay_minutes * 60)
    print(f"[FocusMate] Message to {channel_id}: {message}")
   