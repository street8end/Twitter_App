import streamlit as st
import pandas as pd
import plotly.express as px
from textblob import TextBlob

# Налаштування сторінки
st.set_page_config(page_title="Twitter / X Аналітика", layout="wide")
st.title("📊 Веб-додаток: Аналіз Twitter / X-аккаунтів")

# 1. Завантаження даних
st.header("1. Завантаження даних")
st.markdown("Завантажте файл `csv` з історією твітів. Файл обов'язково має містити колонки: **date**, **text**, **likes**, **retweets**.")

uploaded_file = st.file_uploader("Оберіть CSV файл", type="csv")

if uploaded_file is not None:
    # Читаємо датафрейм
    df = pd.read_csv(uploaded_file)
    st.write("Попередній перегляд завантажених даних:")
    st.dataframe(df.head())

    # Перевірка наявності необхідних колонок
    required_cols = ['date', 'text', 'likes', 'retweets']
    if all(col in df.columns for col in required_cols):
        # Перетворення колонки з датою
        df['date'] = pd.to_datetime(df['date'], errors='coerce')
        
        # 2. Обчислення активності та engagement
        st.header("2. Активність користувача та Engagement")
        
        total_tweets = len(df)
        total_likes = df['likes'].sum()
        total_retweets = df['retweets'].sum()
        # Engagement рахуємо як суму лайків та ретвітів поділену на кількість твітів
        avg_engagement = (total_likes + total_retweets) / total_tweets if total_tweets > 0 else 0
        
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Всього твітів", total_tweets)
        col2.metric("Всього лайків", total_likes)
        col3.metric("Всього ретвітів", total_retweets)
        col4.metric("Середній Engagement", round(avg_engagement, 2))

        # 3. Візуалізація динаміки публікацій
        st.header("3. Динаміка публікацій")
        
        # Групуємо кількість твітів по днях
        daily_tweets = df.groupby(df['date'].dt.date).size().reset_index(name='tweet_count')
        
        fig_line = px.line(
            daily_tweets, 
            x='date', 
            y='tweet_count', 
            title='Кількість публікацій по днях',
            labels={'date': 'Дата', 'tweet_count': 'Кількість твітів'},
            markers=True
        )
        st.plotly_chart(fig_line, use_container_width=True)

        # 4. Елементарний Sentiment Analysis
        st.header("4. Sentiment Analysis (Аналіз тональності)")
        
        # Функція для визначення тональності за допомогою TextBlob
        def get_sentiment(text):
            analysis = TextBlob(str(text))
            polarity = analysis.sentiment.polarity
            if polarity > 0.05:
                return 'Позитивний 😃'
            elif polarity < -0.05:
                return 'Негативний 😠'
            else:
                return 'Нейтральний 😐'

        # Застосовуємо функцію до колонки text
        df['sentiment'] = df['text'].apply(get_sentiment)
        
        # Підрахунок кількості кожного з настроїв
        sentiment_counts = df['sentiment'].value_counts().reset_index()
        sentiment_counts.columns = ['sentiment', 'count']
        
        # Побудова кругової діаграми
        fig_pie = px.pie(
            sentiment_counts, 
            names='sentiment', 
            values='count', 
            title='Розподіл тональності твітів',
            color='sentiment',
            color_discrete_map={
                'Позитивний 😃': 'green',
                'Нейтральний 😐': 'gray',
                'Негативний 😠': 'red'
            }
        )
        
        col_pie, col_table = st.columns(2)
        with col_pie:
            st.plotly_chart(fig_pie, use_container_width=True)
            
        with col_table:
            st.write("Приклади оцінки тексту:")
            st.dataframe(df[['text', 'sentiment']].head(10))

    else:
        st.error(f"Помилка: У вашому CSV файлі відсутні необхідні колонки. Очікуються: {', '.join(required_cols)}")
else:
    st.info("Будь ласка, завантажте файл для початку аналізу. ⬆️")