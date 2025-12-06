import sqlite3

def analyze_services():
    """Анализ услуг по прибыльности"""
    
    query = """
    WITH three_months AS (
        SELECT DATE('now', '-3 months') as start_date
    ),
    service_stats AS (
        SELECT 
            s.name as услуга,
            COUNT(vs.id) as использований,
            SUM(vs.price_at_visit * vs.quantity) as доход,
            ROUND((SUM(vs.price_at_visit * vs.quantity) / NULLIF(COUNT(vs.id), 0)), 2) as доход_за_раз
        FROM services s
        JOIN visit_services vs ON s.id = vs.service_id
        JOIN visits v ON vs.visit_id = v.id
        WHERE v.scheduled_datetime >= (SELECT start_date FROM three_months)
          AND v.status = 'completed'
        GROUP BY s.id, s.name
        HAVING использований > 0
    ),
    ranked_services AS (
        SELECT *,
            PERCENT_RANK() OVER (ORDER BY доход) as процентиль,
            AVG(доход_за_раз) OVER () as средний_доход_за_раз
        FROM service_stats
    )
    SELECT * FROM ranked_services
    ORDER BY доход DESC;
    """
    
    try:
        conn = sqlite3.connect('instance/vetclinic.db')
        cursor = conn.cursor()
        cursor.execute(query)
        rows = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        
        if not rows:
            print("Нет данных")
            return
        
        profitable = []
        average = []
        unprofitable = []
        
        for row in rows:
            data = dict(zip(columns, row))
            
            # КРИТЕРИИ:
            # 1. Процентиль дохода (топ 30% = выгодные)
            # 2. Доход за раз (выше среднего = выгодные)
            # 3. Количество использований (частота)
            
            # Выгодные: топ 30% И доход за раз выше среднего
            if data['процентиль'] >= 0.7 and data['доход_за_раз'] >= data['средний_доход_за_раз']:
                profitable.append(data)
            # Не выгодные: нижние 30% ИЛИ доход за раз низкий
            elif data['процентиль'] < 0.3 or data['доход_за_раз'] < data['средний_доход_за_раз'] * 0.5:
                unprofitable.append(data)
            # Средние: все остальные
            else:
                average.append(data)
        
        # Вывод результатов
        print("ВЫГОДНЫЕ УСЛУГИ:")
        for service in profitable:
            print(f"  {service['услуга']} - {service['доход']:.2f}")
        
        print("\nСРЕДНИЕ УСЛУГИ:")
        for service in average[:10]:  # первые 10
            print(f"  {service['услуга']} - {service['доход']:.2f}")
        
        print("\nНЕ ВЫГОДНЫЕ УСЛУГИ:")
        for service in unprofitable[:10]:  # первые 10
            print(f"  {service['услуга']} - {service['доход']:.2f}")
        
        cursor.close()
        conn.close()
        
    except sqlite3.Error as e:
        print(f"Ошибка: {e}")

if __name__ == "__main__":
    analyze_services()