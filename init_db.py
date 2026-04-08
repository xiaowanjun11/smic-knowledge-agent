"""
数据库初始化脚本：创建 SQLite 数据库并填入中芯国际（SMIC）历史财务数据

数据来源：基于公开财报和研究报告整理（近似值，仅供演示）
运行方式：python init_db.py
"""
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "data" / "smic_financial.db"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)


def create_tables(conn: sqlite3.Connection):
    """创建四张维度表"""
    conn.executescript("""
    -- 季度业绩核心指标
    CREATE TABLE IF NOT EXISTS quarterly_results (
        id                      INTEGER PRIMARY KEY AUTOINCREMENT,
        year                    INTEGER NOT NULL,
        quarter                 INTEGER NOT NULL,
        revenue_usd_million     REAL,   -- 季度营收（百万美元）
        gross_profit_usd_million REAL,  -- 毛利润（百万美元）
        gross_margin_pct        REAL,   -- 毛利率（%）
        net_profit_usd_million  REAL,   -- 净利润（百万美元）
        capacity_kwafer_month   REAL,   -- 产能（千片/月，8寸等效）
        utilization_rate_pct    REAL,   -- 产能利用率（%）
        UNIQUE(year, quarter)
    );

    -- 工艺节点收入占比
    CREATE TABLE IF NOT EXISTS technology_breakdown (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        year        INTEGER NOT NULL,
        quarter     INTEGER NOT NULL,
        node        TEXT NOT NULL,   -- 例: '28nm及以下', '40/45nm', '55/65nm', '90nm', '0.15/0.18um'
        revenue_pct REAL,            -- 该节点占季度总收入的比例（%）
        UNIQUE(year, quarter, node)
    );

    -- 区域收入占比
    CREATE TABLE IF NOT EXISTS regional_breakdown (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        year        INTEGER NOT NULL,
        quarter     INTEGER NOT NULL,
        region      TEXT NOT NULL,   -- '中国大陆及香港', '北美', '欧亚'
        revenue_pct REAL,
        UNIQUE(year, quarter, region)
    );

    -- 终端市场收入占比
    CREATE TABLE IF NOT EXISTS market_breakdown (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        year        INTEGER NOT NULL,
        quarter     INTEGER NOT NULL,
        market      TEXT NOT NULL,   -- '消费电子', '通信', '工业与汽车', '计算机', '其他'
        revenue_pct REAL,
        UNIQUE(year, quarter, market)
    );
    """)
    print("数据表创建完成")


def insert_quarterly_results(conn: sqlite3.Connection):
    """
    插入2022-2024年季度核心财务数据
    数据基于公开年报及分析师研报整理，单位：百万美元
    """
    data = [
        # year, quarter, revenue, gross_profit, gross_margin%, net_profit, capacity(K wafer), utilization%
        # 2022年
        (2022, 1, 1842, 578, 40.0, 426, 730, 97.1),
        (2022, 2, 1903, 597, 39.4, 439, 755, 97.6),
        (2022, 3, 1922, 550, 38.9, 460, 760, 92.1),
        (2022, 4, 1623, 375, 32.0, 366, 770, 79.5),
        # 2023年
        (2023, 1, 1462, 205, 20.8, 177, 790, 68.1),
        (2023, 2, 1556, 250, 16.3, 109, 800, 70.5),
        (2023, 3, 1622, 277, 19.8, 144, 810, 77.1),
        (2023, 4, 1678, 277, 16.4, 156, 820, 76.9),
        # 2024年
        (2024, 1, 1752, 312, 13.7,  71, 850, 80.8),
        (2024, 2, 1902, 342, 13.9,  89, 870, 85.2),
        (2024, 3, 2171, 391, 20.5, 209, 890, 90.4),
        (2024, 4, 2208, 354, 22.6,  89, 910, 85.5),
    ]
    conn.executemany(
        """INSERT OR REPLACE INTO quarterly_results
           (year, quarter, revenue_usd_million, gross_profit_usd_million,
            gross_margin_pct, net_profit_usd_million, capacity_kwafer_month, utilization_rate_pct)
           VALUES (?,?,?,?,?,?,?,?)""",
        data
    )
    print(f"季度财务数据插入完成：{len(data)} 条记录")


def insert_technology_breakdown(conn: sqlite3.Connection):
    """插入工艺节点收入占比数据"""
    data = [
        # 2023年
        (2023, 1, '28nm及以下',    15.4), (2023, 1, '40/45nm',   22.3),
        (2023, 1, '55/65nm',       24.1), (2023, 1, '90nm',       12.8),
        (2023, 1, '0.15/0.18um',   25.4),
        (2023, 2, '28nm及以下',    16.2), (2023, 2, '40/45nm',   23.1),
        (2023, 2, '55/65nm',       23.5), (2023, 2, '90nm',       13.1),
        (2023, 2, '0.15/0.18um',   24.1),
        (2023, 3, '28nm及以下',    17.1), (2023, 3, '40/45nm',   23.8),
        (2023, 3, '55/65nm',       22.9), (2023, 3, '90nm',       13.5),
        (2023, 3, '0.15/0.18um',   22.7),
        (2023, 4, '28nm及以下',    17.8), (2023, 4, '40/45nm',   24.2),
        (2023, 4, '55/65nm',       22.1), (2023, 4, '90nm',       13.8),
        (2023, 4, '0.15/0.18um',   22.1),
        # 2024年
        (2024, 1, '28nm及以下',    19.3), (2024, 1, '40/45nm',   25.1),
        (2024, 1, '55/65nm',       21.4), (2024, 1, '90nm',       14.2),
        (2024, 1, '0.15/0.18um',   20.0),
        (2024, 2, '28nm及以下',    21.5), (2024, 2, '40/45nm',   25.8),
        (2024, 2, '55/65nm',       20.7), (2024, 2, '90nm',       13.9),
        (2024, 2, '0.15/0.18um',   18.1),
        (2024, 3, '28nm及以下',    23.4), (2024, 3, '40/45nm',   26.2),
        (2024, 3, '55/65nm',       19.8), (2024, 3, '90nm',       13.4),
        (2024, 3, '0.15/0.18um',   17.2),
        (2024, 4, '28nm及以下',    24.1), (2024, 4, '40/45nm',   26.5),
        (2024, 4, '55/65nm',       19.3), (2024, 4, '90nm',       13.1),
        (2024, 4, '0.15/0.18um',   17.0),
    ]
    conn.executemany(
        "INSERT OR REPLACE INTO technology_breakdown (year, quarter, node, revenue_pct) VALUES (?,?,?,?)",
        data
    )
    print(f"工艺节点数据插入完成：{len(data)} 条记录")


def insert_regional_breakdown(conn: sqlite3.Connection):
    """插入区域收入占比数据"""
    data = [
        # 2023年
        (2023, 1, '中国大陆及香港', 74.8), (2023, 1, '北美', 14.5), (2023, 1, '欧亚', 10.7),
        (2023, 2, '中国大陆及香港', 75.2), (2023, 2, '北美', 14.1), (2023, 2, '欧亚', 10.7),
        (2023, 3, '中国大陆及香港', 76.1), (2023, 3, '北美', 13.8), (2023, 3, '欧亚', 10.1),
        (2023, 4, '中国大陆及香港', 77.3), (2023, 4, '北美', 13.2), (2023, 4, '欧亚',  9.5),
        # 2024年
        (2024, 1, '中国大陆及香港', 79.2), (2024, 1, '北美', 12.1), (2024, 1, '欧亚',  8.7),
        (2024, 2, '中国大陆及香港', 80.5), (2024, 2, '北美', 11.8), (2024, 2, '欧亚',  7.7),
        (2024, 3, '中国大陆及香港', 81.3), (2024, 3, '北美', 11.2), (2024, 3, '欧亚',  7.5),
        (2024, 4, '中国大陆及香港', 82.1), (2024, 4, '北美', 10.8), (2024, 4, '欧亚',  7.1),
    ]
    conn.executemany(
        "INSERT OR REPLACE INTO regional_breakdown (year, quarter, region, revenue_pct) VALUES (?,?,?,?)",
        data
    )
    print(f"区域收入数据插入完成：{len(data)} 条记录")


def insert_market_breakdown(conn: sqlite3.Connection):
    """插入终端市场收入占比数据"""
    data = [
        # 2023年
        (2023, 1, '消费电子', 33.2), (2023, 1, '通信',    28.1),
        (2023, 1, '工业与汽车', 18.5), (2023, 1, '计算机', 12.7), (2023, 1, '其他', 7.5),
        (2023, 2, '消费电子', 34.1), (2023, 2, '通信',    27.8),
        (2023, 2, '工业与汽车', 18.2), (2023, 2, '计算机', 12.5), (2023, 2, '其他', 7.4),
        (2023, 3, '消费电子', 35.2), (2023, 3, '通信',    27.3),
        (2023, 3, '工业与汽车', 17.9), (2023, 3, '计算机', 12.3), (2023, 3, '其他', 7.3),
        (2023, 4, '消费电子', 34.8), (2023, 4, '通信',    27.5),
        (2023, 4, '工业与汽车', 18.1), (2023, 4, '计算机', 12.4), (2023, 4, '其他', 7.2),
        # 2024年
        (2024, 1, '消费电子', 33.5), (2024, 1, '通信',    29.2),
        (2024, 1, '工业与汽车', 17.3), (2024, 1, '计算机', 12.8), (2024, 1, '其他', 7.2),
        (2024, 2, '消费电子', 32.8), (2024, 2, '通信',    30.1),
        (2024, 2, '工业与汽车', 17.5), (2024, 2, '计算机', 12.5), (2024, 2, '其他', 7.1),
        (2024, 3, '消费电子', 32.1), (2024, 3, '通信',    31.3),
        (2024, 3, '工业与汽车', 17.8), (2024, 3, '计算机', 11.8), (2024, 3, '其他', 7.0),
        (2024, 4, '消费电子', 31.5), (2024, 4, '通信',    32.1),
        (2024, 4, '工业与汽车', 18.2), (2024, 4, '计算机', 11.4), (2024, 4, '其他', 6.8),
    ]
    conn.executemany(
        "INSERT OR REPLACE INTO market_breakdown (year, quarter, market, revenue_pct) VALUES (?,?,?,?)",
        data
    )
    print(f"终端市场数据插入完成：{len(data)} 条记录")


def main():
    print(f"初始化数据库：{DB_PATH}")
    conn = sqlite3.connect(str(DB_PATH))
    try:
        create_tables(conn)
        insert_quarterly_results(conn)
        insert_technology_breakdown(conn)
        insert_regional_breakdown(conn)
        insert_market_breakdown(conn)
        conn.commit()
        print("\n数据库初始化成功！")
        # 验证数据
        cursor = conn.execute("SELECT COUNT(*) FROM quarterly_results")
        print(f"季度财务记录数：{cursor.fetchone()[0]}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
