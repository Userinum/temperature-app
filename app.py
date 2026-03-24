import streamlit as st
import pandas as pd
import requests
import plotly.express as px

st.set_page_config(page_title="Температуры", layout="wide")

st.title("Анализ температур по городам")

df = pd.read_csv("temperature_data.csv")
df["timestamp"] = pd.to_datetime(df["timestamp"])

city = st.selectbox("Выбери город", df["city"].unique())

df_city = df[df["city"] == city].copy()

df_city["roll_mean"] = df_city["temperature"].rolling(30).mean()
df_city["roll_std"] = df_city["temperature"].rolling(30).std()

df_city["anomaly"] = (
    (df_city["temperature"] > df_city["roll_mean"] + 2 * df_city["roll_std"]) |
    (df_city["temperature"] < df_city["roll_mean"] - 2 * df_city["roll_std"])
)

st.subheader("Температура во времени")

fig = px.line(df_city, x="timestamp", y="temperature", title="Температура")

an = df_city[df_city["anomaly"]]

fig.add_scatter(
    x=an["timestamp"],
    y=an["temperature"],
    mode="markers",
    name="Аномалии"
)

st.plotly_chart(fig, use_container_width=True)

st.subheader("Статистика")

col1, col2 = st.columns(2)

col1.metric("Средняя температура", round(df_city["temperature"].mean(), 2))
col2.metric("Стандартное отклонение", round(df_city["temperature"].std(), 2))

st.subheader("Сезонный профиль")

season_stats = df_city.groupby("season")["temperature"].agg(["mean", "std"]).reset_index()

fig2 = px.bar(season_stats, x="season", y="mean", error_y="std", title="Средняя температура по сезонам")

st.plotly_chart(fig2, use_container_width=True)

st.subheader("Текущая температура")

api_key = st.text_input("Введи API ключ OpenWeatherMap", type="password")

if api_key:
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"
    r = requests.get(url)
    data = r.json()

    if data.get("cod") == 401:
        st.error("Неверный API ключ")
    else:
        temp_now = data["main"]["temp"]
        st.success(f"Сейчас: {temp_now} °C")

        current_season = df_city.iloc[-1]["season"]
        sdata = df_city[df_city["season"] == current_season]

        m = sdata["temperature"].mean()
        s = sdata["temperature"].std()

        if temp_now > m + 2 * s or temp_now < m - 2 * s:
            st.error("Сейчас аномальная температура")
        else:
            st.success("Температура в пределах нормы")