import streamlit as st
import calendar
from datetime import datetime, timedelta
import dateparser
import re
from utils.speech_utils import listen_command, speak
from utils.nlp_utils import process_command

from utils.db import init_db, add_task, get_all_tasks

init_db()

st.session_state["tasks"] = {}
all_tasks_db = get_all_tasks()
for t in all_tasks_db:
    date_str = t.task_date.strftime("%Y-%m-%d") if t.task_date else "unspecified"
    if date_str not in st.session_state["tasks"]:
        st.session_state["tasks"][date_str] = []
    st.session_state["tasks"][date_str].append(t.task_text)


st.set_page_config(page_title="🎤 Voice To-Do Assistant", layout="wide")


st.title("🎤 Voice To-Do Assistant")
st.write("Click the button and speak your task or ask about your schedule.")

if st.button("🎙️ Speak Now"):
    command = listen_command()
    st.write(f"👉 You said: {command}")
    
    result = process_command(command)

    if result["type"] == "add":
        date_str = result["date"] or None
        task_date_db = datetime.strptime(date_str, "%Y-%m-%d") if date_str else None

        # Add to DB
        add_task(result["task"], task_date_db)

        # Add to session for display
        display_date = date_str or "unspecified"
        if display_date not in st.session_state["tasks"]:
            st.session_state["tasks"][display_date] = []
        st.session_state["tasks"][display_date].append(result["task"])

        response = f"✅ Task added for {display_date}"
        st.success(response)
        speak(response)

    elif result["type"] == "query":
        date_str = result["date"]
        keyword = result.get("keyword")

        if date_str and date_str in st.session_state["tasks"]:
            tasks = st.session_state["tasks"][date_str]
            response = f"📅 On {date_str}, you have: " + ", ".join(tasks)

        elif keyword:
            found = []
            keyword_lower = keyword.lower()
            for d, tasks in st.session_state["tasks"].items():
                for t in tasks:
                    if keyword_lower in t.lower():
                        found.append(f"{t} on {d}")
            if found:
                response = "I found: " + "; ".join(found)
            else:
                response = f"No tasks found related to '{keyword}'."
        else:
            response = "No tasks found for that request."

        st.info(response)
        speak(response)

    else:
        st.warning("I didn't understand. Please try again.")
        speak("I didn't understand. Please try again.")


st.subheader("🗓️ Calendar View")

if st.session_state["tasks"]:
    all_dates = sorted(st.session_state["tasks"].keys())
    displayed_weeks = set()

    for date_str in all_dates:
        current_day = datetime.strptime(date_str, "%Y-%m-%d") if date_str != "unspecified" else None
        if not current_day:
            continue
        year, week_num, _ = current_day.isocalendar()
        if (year, week_num) in displayed_weeks:
            continue
        displayed_weeks.add((year, week_num))
        week_start = current_day - timedelta(days=current_day.weekday())  # Monday

        cols = st.columns(7)
        for i in range(7):
            day = week_start + timedelta(days=i)
            day_str = day.strftime("%Y-%m-%d")
            weekday_name = day.strftime("%a")
            
            with cols[i]:
                if day.date() == datetime.today().date():
                    st.markdown(f"**{weekday_name} ({day.day}) - Today**")
                else:
                    st.markdown(f"**{weekday_name} ({day.day})**")
                
                if day_str in st.session_state["tasks"]:
                    for t in st.session_state["tasks"][day_str]:
                        st.markdown(
                            f"""
                            <div style="
                                background-color:#1e293b;
                                color:white;
                                padding:8px;
                                border-radius:8px;
                                margin-bottom:5px;
                                font-size:14px;
                            ">
                            {t}
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
else:
    st.write("No tasks yet. Speak to add some tasks!")
