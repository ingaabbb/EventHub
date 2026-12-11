import pandas as pd
from sqlalchemy import text    # SQLAlchemy-ის text() ფუნქცია საშუალებას გვაძლევს, Python-ში დავწეროთ სუფთა SQL მოთხოვნები უსაფრთხოდ, ტექსტური სახით.
from db import db

def get_category_analytics():
    sql_query = text("""
        SELECT 
            c.id AS category_id,
            c.name AS category_name,
            COUNT(e.id) AS total_events,
            ROUND(COALESCE(AVG(e.price), 0), 2) AS avg_price,
            COALESCE(MAX(e.price), 0) AS max_price,
            COALESCE(MIN(e.price), 0) AS min_price,     
            COUNT(CASE WHEN e.price = 0 THEN 1 END) AS free_events_count
        FROM category c
        LEFT JOIN event e ON c.id = e.category_id
        GROUP BY c.id, c.name
        ORDER BY total_events DESC;
    """)

    # COALESCE უზრუნველყოფს, რომ NULL-ით გამოწვეული შეცდომის ნაცვლად დაიწეროს 0

    with db.engine.connect() as connection:
        df = pd.read_sql(sql_query, connection)
        
    return df

def get_category_analytics_dict():
    df = get_category_analytics()
    
    # პროცენტული წილის გამოთვლა Pandas-ში
    total_all_events = df['total_events'].sum()
    if total_all_events > 0:
        df['market_share_%'] = ((df['total_events'] / total_all_events) * 100).round(1)
    else:
        df['market_share_%'] = 0.0

    # DataFrame-ის გადაყვანა HTML-ისთვის მოსახერხებელ ფორმატში
    return df.to_dict(orient='records')