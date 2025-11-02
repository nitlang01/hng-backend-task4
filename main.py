from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from datetime import datetime, timedelta
from utils import schedule_task
from database import SessionLocal, init_db
from models import FocusSession
import asyncio

app = FastAPI(title="FocusMate AI", description="Telex-integrated productivity focus bot")

init_db()

@app.get("/")
def health_check():
    return {"status": "FocusMate AI is running"}

@app.post("/a2a/webhook")
async def handle_telex_webhook(request: Request):
    try:
        data = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail='Invalid or empty JSON body')
    
    message = data.get("message", {})
    event = data.get("event")

    if event != "message_created" or not message:
        raise HTTPException(status_code=400, detail="Invalid Telex webhook event")

    text = message.get("text", "").lower().strip()
    user = message.get("author", {}).get("name", "User")
    user_id = message.get("author", {}).get("id")
    channel_id = message.get("channel_id")

    db = SessionLocal()

    if text.startswith("/focus start"):
        parts = text.split(" ", 3)
        if len(parts) < 3:
            return JSONResponse({"text": "Usage: /focus start <minutes> <task>"}, status_code=200)

        try:
            duration = int(parts[2])
            if duration <= 0 or duration > 240:
                return JSONResponse({"text": "Duration must be between 1 and 240 minutes."}, status_code=200)
        except ValueError:
            return JSONResponse({"text": "Invalid duration. Please use a number."}, status_code=200)

        task = parts[3] if len(parts) > 3 else "Unnamed task"
        start_time = datetime.utcnow()
        end_time = start_time + timedelta(minutes=duration)

        session = FocusSession(
            user_id=user_id,
            task=task,
            duration=duration,
            start_time=start_time,
            end_time=end_time,
            completed=False,
        )
        db.add(session)
        db.commit()

        # Schedule mid-session and end-session reminders
        asyncio.create_task(schedule_task(duration // 2, f"⏳ Halfway, {user}! Keep going on '{task}'!", channel_id))
        asyncio.create_task(schedule_task(duration, f"🎉 Great job, {user}! You completed '{task}' in {duration} mins!", channel_id))

        return JSONResponse({
            "text": f"Focus session started for {duration} minutes on '{task}'. I'll check in halfway!"
        }, status_code=200)

    elif text.startswith("/focus stop"):
        last_session = db.query(FocusSession).filter_by(user_id=user_id, completed=False).order_by(FocusSession.start_time.desc()).first()
        if not last_session:
            return JSONResponse({"text": "No active focus session found."}, status_code=200)

        last_session.completed = True
        db.commit()
        return JSONResponse({"text": f"✅ Session '{last_session.task}' stopped manually."}, status_code=200)

    elif text.startswith("/focus stats"):
        today = datetime.utcnow().date()
        sessions = db.query(FocusSession).filter(FocusSession.user_id == user_id).all()
        total_time = sum(s.duration for s in sessions if s.completed)
        return JSONResponse({"text": f"📊 You've completed {len(sessions)} sessions today, totaling {total_time} minutes."}, status_code=200)

    else:
        return JSONResponse({
            "text": "Hi! I'm FocusMate AI 🤖\nCommands:\n/focus start <minutes> <task>\n/focus stop\n/focus stats"
        }, status_code=200)
