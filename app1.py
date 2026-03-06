import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime
import io
import re
import numpy as np
import base64
from pathlib import Path
from openpyxl import load_workbook
from openpyxl.styles import PatternFill
from openpyxl.utils import get_column_letter

st.set_page_config(
    page_title="管理型销售台账",
    layout="wide",
    page_icon="📊",
    initial_sidebar_state="expanded",
)

# 全局简约大气风格样式
st.markdown(
    """
    <style>
    /* 页面整体背景与字体：简约白 */
    .stApp {
        background: #ffffff;
        color: #111827;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", system-ui, sans-serif;
    }

    /* 主内容整体下移，为页眉预留空间（与自定义页眉高度一致） */
    main .block-container {
        padding-top: 4.75rem;
    }

    /* 顶部标题区（在页眉下方的文字标题） */
    .main-header {
        padding: 0.8rem 0 0.4rem 0;
        border-radius: 0;
    }
    .main-header-title {
        font-size: 2.2rem;
        font-weight: 700;
        letter-spacing: 0.04em;
        color: #111827;
        display: flex;
        align-items: center;
        gap: 0.6rem;
    }
    .main-header-badge {
        font-size: 0.75rem;
        padding: 0.18rem 0.7rem;
        border-radius: 999px;
        border: 1px solid rgba(37, 99, 235, 0.26);
        background: linear-gradient(90deg, rgba(59,130,246,0.08), rgba(37,99,235,0.02));
        color: #1d4ed8;
    }
    .main-header-subtitle {
        margin-top: 0.3rem;
        font-size: 0.92rem;
        color: #6b7280;
    }

    /* 侧边栏样式：浅灰+白，简约，同时整体下移避免被页眉遮挡 */
    section[data-testid="stSidebar"] {
        background: #f9fafb;
        border-right: 1px solid #e5e7eb;
        padding-top: 4.75rem;
        position: relative;
        z-index: 900;  /* 确保不会遮住自定义页眉 LOGO */
    }
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] label {
        color: #111827 !important;
    }
    section[data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"] > div {
        background-color: #ffffff;
        border-radius: 0.55rem;
        border: 1px solid #d1d5db;
    }
    section[data-testid="stSidebar"] .stButton button {
        width: 100%;
        border-radius: 999px;
        font-weight: 600;
        letter-spacing: 0.04em;
        background: #2563eb;
        border: none;
        box-shadow: 0 8px 18px rgba(37, 99, 235, 0.28);
    }

    /* 顶部功能菜单与默认 Header 处理：
       - 隐藏 Streamlit 菜单和页脚
       - 将仅剩的侧边栏展开/缩回按钮移动到页面垂直居中的位置
    */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header[data-testid="stHeader"] {
        background-color: transparent;
        position: fixed;
        top: 50%;
        left: 0.75rem;
        transform: translateY(-50%);
        width: auto;
        z-index: 1150;
    }
    /* Header 内部容器，保证按钮居中显示 */
    header[data-testid="stHeader"] > div {
        max-width: 100% !important;
        display: flex;
        align-items: center;
        justify-content: center;
    }

    /* Plotly 图表外观微调 */
    .js-plotly-plot .plotly .main-svg {
        border-radius: 1rem !important;
        box-shadow: 0 18px 45px rgba(15,23,42,0.15);
    }

    /* 可折叠面板 */
    details {
        border-radius: 0.9rem !important;
        background: rgba(255,255,255,0.9) !important;
        border: 1px solid rgba(209,213,219,0.9) !important;
        box-shadow: 0 14px 36px rgba(148,163,184,0.35);
    }

    /* 下载按钮 */
    .stDownloadButton button {
        border-radius: 999px;
        padding: 0.55rem 1.5rem;
        font-weight: 600;
        letter-spacing: 0.03em;
        border: none;
        background: linear-gradient(135deg, #0ea5e9, #2563eb);
        box-shadow: 0 12px 32px rgba(37, 99, 235, 0.4);
    }

    /* 整个页面上方的自定义页眉（左 LOGO / 右操作），始终悬浮在最上层 */
    .page-header {
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        height: 4rem;
        background: #ffffff;
        border-bottom: 1px solid #e5e7eb;
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 0 1.5rem;
        z-index: 1200;
    }
    .page-header-logo-img {
        height: 60px;
        width: auto;
        object-fit: contain;
    }
    .page-header-actions {
        display: flex;
        align-items: center;
        gap: 0.75rem;
    }
    .deploy-btn {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        height: 2.35rem;
        padding: 0 1.05rem;
        border-radius: 999px;
        font-weight: 600;
        letter-spacing: 0.02em;
        text-decoration: none;
        color: #ffffff;
        background: #111827;
        border: 1px solid rgba(17, 24, 39, 0.12);
        box-shadow: 0 10px 24px rgba(17, 24, 39, 0.18);
    }
    .deploy-btn:hover {
        background: #0b1220;
    }

    /* 顶部关键指标卡片 */
    .metric-card {
        background-color: #f9fafb;
        border-radius: 0.75rem;
        padding: 14px 12px;
        text-align: center;
        box-shadow: 0 4px 10px rgba(15,23,42,0.06);
        margin: 4px;
    }
    .metric-label {
        font-size: 0.8rem;
        color: #6b7280;
        margin-bottom: 4px;
    }
    .metric-value {
        font-size: 1.6rem;
        font-weight: 600;
        color: #111827;
    }

    /* Dataframe 表格 */
    .stDataFrame {
        border-radius: 0.8rem;
        overflow: hidden;
        box-shadow: 0 10px 28px rgba(15,23,42,0.12);
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def _load_logo_base64(path: str = "logo.jpg") -> str | None:
    """在源码和 PyInstaller 打包后都能正确找到 logo.jpg。"""
    try:
        import sys

        # 打包成 exe 后，PyInstaller 会把资源放到 sys._MEIPASS 目录
        if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
            base_dir = Path(sys._MEIPASS)
        else:
            # 源码运行时，用当前文件所在目录
            base_dir = Path(__file__).resolve().parent

        logo_path = base_dir / path
        data = logo_path.read_bytes()
        return base64.b64encode(data).decode("utf-8")
    except Exception:
        return None


logo_b64 = _load_logo_base64("logo.jpg")
logo_img_html = (
    f'<img src="data:image/jpeg;base64,{logo_b64}" class="page-header-logo-img" />'
    if logo_b64
    else ""
)

st.markdown(
    f"""
    <div class="page-header">
        <div class="page-header-logo">
            {logo_img_html}
        </div>
        <div class="page-header-actions">
            <a class="deploy-btn" href="#" target="_self" rel="noopener">Deploy</a>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


header_html = """
<div class="main-header">
    <div class="main-header-title">
        <span>📊 管理型销售台账</span>
        <span class="main-header-badge">智能仪表盘 · 回款风险洞察</span>
    </div>
    <div class="main-header-subtitle">
        一键从原始台账生成高管视角的销售总览，聚焦回款、安全与增长质量。
    </div>
</div>
"""

st.markdown(header_html, unsafe_allow_html=True)

# ------------------ 初始化 ------------------
if "df_raw" not in st.session_state:
    st.session_state.df_raw = None
if "df_processed" not in st.session_state:
    st.session_state.df_processed = None

# ------------------ 标准字段定义 ------------------
ORDERED_FIELDS = [
    "客户", "PO", "产品", "出运数量", "销售额", "毛利", "毛利率",
    "账期", "预计回款", "已收款", "未收款", "账龄", "状态", "销售负责人"
]
REQUIRED_FIELDS = ["客户", "销售额", "已收款"]

# 关键词映射
KEYWORD_MAP = {
    "客户": ["客户名称", "客户名"],
    "PO": ["客户PO编号", "PO"],
    "产品": ["报关合同/发票号", "产品"],
    "出运数量": ["出运数量", "数量"],
    "销售额": ["出运金额", "销售额"],
    "毛利": ["毛利", "利润"],
    "毛利率": ["毛利率", "利润率"],
    "账期": ["账期"],
    "预计回款": ["预计回款时间", "预计回款"],
    "已收款": ["已收款", "收款"],
    "成本": ["成本"],
    "销售负责人": ["销售负责人", "销售员"]
}

# ------------------ 公式解析函数 ------------------
def eval_formula(formula_str, row, df_cols, col_name_to_idx):
    if not isinstance(formula_str, str) or not formula_str.startswith('='):
        return formula_str
    expr = formula_str[1:]
    def replace_cell(match):
        cell = match.group(0)
        col_letters = ''.join(re.findall(r'[A-Za-z]+', cell))
        if col_letters in col_name_to_idx:
            col_name = col_name_to_idx[col_letters]
            val = row[col_name]
            try:
                return str(pd.to_numeric(val, errors='coerce'))
            except:
                return '0'
        else:
            return '0'
    expr_replaced = re.sub(r'[A-Za-z]+\d+', replace_cell, expr)
    try:
        result = eval(expr_replaced, {"__builtins__": None}, {})
        return result
    except:
        return np.nan

# ------------------ 账期解析函数 ------------------
def parse_credit_term(credit_text):
    if pd.isna(credit_text) or credit_text == '/' or credit_text == '':
        return 0, 'unknown'
    text = str(credit_text).lower()
    match = re.search(r'(\d+)', text)
    days = int(match.group(1)) if match else 0
    if '到货' in text or 'arrival' in text:
        return days, 'arrival'
    elif '发货' in text or 'ship' in text:
        return days, 'shipment'
    else:
        return days, 'unknown'

# ------------------ 日期清洗函数（将不合理年份设为 NaT）------------------
def clean_dates(series, min_year=2000):
    """将年份小于 min_year 的日期转换为 NaT"""
    cleaned = pd.to_datetime(series, errors='coerce')
    # 避免对全空 series 使用 .dt 引发警告
    if cleaned.notna().any():
        cleaned.loc[cleaned.dt.year < min_year] = pd.NaT
    return cleaned


def filter_ledger(
    df: pd.DataFrame,
    include_unshipped: bool = True,
    date_range: tuple | None = None,
    statuses: list[str] | None = None,
    salespeople: list[str] | None = None,
    customer_keyword: str = "",
) -> pd.DataFrame:
    out = df
    if not include_unshipped and "状态" in out.columns:
        out = out[out["状态"] != "未发货"]

    if date_range and "下单日期" in out.columns:
        start, end = date_range
        start_ts = pd.Timestamp(start)
        end_ts = pd.Timestamp(end) + pd.Timedelta(days=1) - pd.Timedelta(microseconds=1)
        out = out[out["下单日期"].between(start_ts, end_ts, inclusive="both")]

    if statuses and "状态" in out.columns:
        out = out[out["状态"].isin(statuses)]

    if salespeople and "销售负责人" in out.columns:
        out = out[out["销售负责人"].isin(salespeople)]

    kw = (customer_keyword or "").strip()
    if kw and "客户" in out.columns:
        out = out[out["客户"].astype(str).str.contains(re.escape(kw), case=False, na=False)]

    return out


def compute_kpis(df: pd.DataFrame) -> dict:
    total_sales = float(df.get("销售额", pd.Series(dtype=float)).sum())
    total_received = float(df.get("已收款", pd.Series(dtype=float)).sum())
    total_unreceived = float(df.get("未收款", pd.Series(dtype=float)).sum())
    gross_profit = float(df.get("毛利", pd.Series(dtype=float)).sum())
    gross_margin = (gross_profit / total_sales) if total_sales else 0.0
    recovery_rate = (total_received / total_sales) if total_sales else 0.0
    overdue_amount = float(df.loc[df.get("状态", "") == "逾期", "未收款"].sum()) if "状态" in df.columns else 0.0
    unshipped_amount = float(df.loc[df.get("状态", "") == "未发货", "销售额"].sum()) if "状态" in df.columns else 0.0
    order_cnt = int(len(df))
    cust_cnt = int(df["客户"].nunique()) if "客户" in df.columns else 0
    return {
        "total_sales": total_sales,
        "total_received": total_received,
        "total_unreceived": total_unreceived,
        "recovery_rate": recovery_rate,
        "overdue_amount": overdue_amount,
        "gross_profit": gross_profit,
        "gross_margin": gross_margin,
        "unshipped_amount": unshipped_amount,
        "order_cnt": order_cnt,
        "cust_cnt": cust_cnt,
    }


def compute_monthly_sales(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty or "月份" not in df.columns:
        return pd.DataFrame(columns=["月份", "销售额"])
    return df.groupby("月份", dropna=False)["销售额"].sum().reset_index().sort_values("月份")


def compute_overdue_aging(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty or "状态" not in df.columns or "账龄" not in df.columns or "未收款" not in df.columns:
        return pd.DataFrame(columns=["账龄区间", "逾期未收款"])
    d = df[df["状态"] == "逾期"].copy()
    if d.empty:
        return pd.DataFrame(columns=["账龄区间", "逾期未收款"])
    bins = [-1, 30, 60, 90, 180, 10_000]
    labels = ["0-30天", "31-60天", "61-90天", "91-180天", "180天以上"]
    d["账龄区间"] = pd.cut(d["账龄"].astype(float), bins=bins, labels=labels)
    out = d.groupby("账龄区间", dropna=False)["未收款"].sum().reset_index()
    out.rename(columns={"未收款": "逾期未收款"}, inplace=True)
    return out


def build_dashboard_figure(
    df: pd.DataFrame,
    top_n: int = 10,
) -> tuple[go.Figure, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    monthly_sales = compute_monthly_sales(df)
    customer_sales = (
        df.groupby("客户")["销售额"].sum().reset_index().sort_values("销售额", ascending=False)
        if (not df.empty and "客户" in df.columns)
        else pd.DataFrame(columns=["客户", "销售额"])
    )
    salesperson_sales = (
        df.groupby("销售负责人")["销售额"].sum().reset_index().sort_values("销售额", ascending=False)
        if (not df.empty and "销售负责人" in df.columns)
        else pd.DataFrame(columns=["销售负责人", "销售额"])
    )

    fig = make_subplots(
        rows=2,
        cols=3,
        subplot_titles=("每月销售额", f"客户销售占比（Top {top_n}）", "销售负责人排名"),
        specs=[[{"type": "table"}, {"type": "pie"}, {"type": "bar"}], [None, None, None]],
        column_widths=[0.35, 0.35, 0.3],
        row_heights=[0.6, 0.4],
        vertical_spacing=0.15,
        horizontal_spacing=0.1,
    )

    # 每月销售额表格（单位：USD，与原表一致）
    if not monthly_sales.empty:
        fig.add_trace(
            go.Table(
                header=dict(values=["下单月份", "销售额 (USD)"], align="center", fill_color="#f3f4f6"),
                cells=dict(
                    values=[monthly_sales["月份"], monthly_sales["销售额"]],
                    format=[None, ",.2f"],
                    align="center",
                ),
            ),
            row=1,
            col=1,
        )
        fig.update_xaxes(visible=False, row=1, col=1)
        fig.update_yaxes(visible=False, row=1, col=1)
    else:
        fig.add_trace(
            go.Table(
                header=dict(values=["下单月份", "销售额"], align="center", fill_color="#f3f4f6"),
                cells=dict(values=[["无数据"], [""]], align="center"),
            ),
            row=1,
            col=1,
        )
        fig.update_xaxes(visible=False, row=1, col=1)
        fig.update_yaxes(visible=False, row=1, col=1)

    # 客户占比
    if not customer_sales.empty:
        if len(customer_sales) > top_n:
            top_cust = customer_sales.head(top_n)
            others_sum = float(customer_sales.iloc[top_n:]["销售额"].sum())
            pie_df = pd.concat(
                [top_cust, pd.DataFrame({"客户": ["其他"], "销售额": [others_sum]})],
                ignore_index=True,
            )
        else:
            pie_df = customer_sales
        fig.add_trace(
            go.Pie(labels=pie_df["客户"], values=pie_df["销售额"], hole=0.35, textinfo="percent+label"),
            row=1,
            col=2,
        )
    else:
        fig.add_trace(go.Pie(labels=["无数据"], values=[1], hole=0.35, textinfo="label"), row=1, col=2)

    # 销售负责人排名
    if not salesperson_sales.empty:
        top_sales = salesperson_sales.head(10).sort_values("销售额", ascending=True)
        fig.add_trace(
            go.Bar(
                x=top_sales["销售额"],
                y=top_sales["销售负责人"],
                orientation="h",
                marker_color="#60a5fa",
            ),
            row=1,
            col=3,
        )
        fig.update_xaxes(title_text="销售额", row=1, col=3)
        fig.update_yaxes(title_text="销售负责人", row=1, col=3)

    fig.update_layout(
        title_text="📈 管理型销售仪表盘",
        height=700,
        showlegend=False,
        hovermode="x unified",
        margin=dict(l=20, r=20, t=70, b=20),
    )

    return fig, monthly_sales, customer_sales, salesperson_sales


@st.cache_data(show_spinner=False)
def load_ledger_file(uploaded_file) -> pd.DataFrame:
    name = (uploaded_file.name or "").lower()
    if name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    else:
        # 读取二进制内容，一次性用于数据和样式（颜色）识别
        data = uploaded_file.read()
        buffer_for_pandas = io.BytesIO(data)
        buffer_for_styles = io.BytesIO(data)

        # 1）先用 pandas 读数据
        df = pd.read_excel(buffer_for_pandas, engine="openpyxl")

        # 2）再用 openpyxl 读样式，用于识别绿色（已付清）行
        try:
            wb = load_workbook(buffer_for_styles, data_only=True)
            ws = wb[wb.sheetnames[0]]
            green_flags: list[bool] = []

            # 假设第一行为表头，从第二行开始判断
            for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
                is_green = False
                for cell in row:
                    fill = getattr(cell, "fill", None)
                    fg = getattr(fill, "fgColor", None) if fill else None
                    rgb = getattr(fg, "rgb", None) if fg else None
                    if rgb:
                        rgb_u = str(rgb).upper()
                        # 常见绿色：主题绿 / 标准绿等
                        if rgb_u in ("FF92D050", "FF00B050", "FF00FF00"):
                            is_green = True
                            break
                green_flags.append(is_green)

            # 长度匹配才写入 DataFrame
            if len(green_flags) == len(df):
                df["__绿色已付清__"] = green_flags
        except Exception:
            # 颜色识别失败时，不影响主流程
            pass

    df.columns = df.columns.astype(str).str.strip()
    return df

# ------------------ 上传文件 ------------------
st.sidebar.header("1. 上传销售台账")
uploaded_file = st.sidebar.file_uploader("选择台账文件（Excel/CSV）", type=["xlsx", "xls", "csv"])
if uploaded_file:
    df = load_ledger_file(uploaded_file)
    st.session_state.df_raw = df
    st.success(f"文件已上传：{uploaded_file.name}（{df.shape[0]} 行 × {df.shape[1]} 列）")

    with st.sidebar.expander("预览前 20 行"):
        st.dataframe(df.head(20), use_container_width=True, hide_index=True)

# ------------------ 列映射 ------------------
if st.session_state.df_raw is not None:
    df_raw = st.session_state.df_raw
    columns = df_raw.columns.tolist()

    # 构建列字母到列名的映射
    col_letter_to_name = {}
    for i, col in enumerate(columns):
        def index_to_excel_col(n):
            letters = ''
            while n >= 0:
                letters = chr(65 + n % 26) + letters
                n = n // 26 - 1
            return letters
        col_letter = index_to_excel_col(i)
        col_letter_to_name[col_letter] = col

    st.sidebar.header("2. 确认列映射")
    mapping = {}
    for field in ORDERED_FIELDS:
        options = ["无"] + columns
        default = None
        if field in KEYWORD_MAP:
            for kw in KEYWORD_MAP[field]:
                matches = [c for c in columns if kw.lower() in c.lower()]
                if matches:
                    default = matches[0]
                    break
        if default and default in options:
            default_index = options.index(default)
        else:
            default_index = 0
        mapping[field] = st.sidebar.selectbox(f"{field}", options, index=default_index)

    # 辅助列映射
    cost_col = st.sidebar.selectbox("成本列（用于计算毛利）", ["无"] + columns, index=0)
    ship_date_col = st.sidebar.selectbox("装运日期列（用于判断未发货）", ["无"] + columns,
                                          index=columns.index("装运日期")+1 if "装运日期" in columns else 0)
    eta_col = st.sidebar.selectbox("ETA列（预计到货时间）", ["无"] + columns,
                                    index=columns.index("ETA")+1 if "ETA" in columns else 0)
    order_date_col = st.sidebar.selectbox("下单日期列（用于月度销售额）", ["无"] + columns,
                                           index=columns.index("下单日期")+1 if "下单日期" in columns else 0)

    # ------------------ 生成管理台账 ------------------
    if st.sidebar.button("🚀 生成管理型台账与仪表盘"):
        missing_required = [f for f in REQUIRED_FIELDS if mapping[f] == "无"]
        if missing_required:
            st.error(f"❌ 必需字段未映射：{missing_required}，请返回选择对应列。")
            st.stop()

        with st.spinner("正在处理数据..."):
            df_proc = df_raw.copy()
            rename_dict = {col: field for field, col in mapping.items() if col != "无"}
            df_proc.rename(columns=rename_dict, inplace=True)

            for field in REQUIRED_FIELDS:
                if field not in df_proc.columns:
                    st.error(f"必需字段 '{field}' 在重命名后丢失，请检查映射。")
                    st.stop()

            # 数值列公式解析
            numeric_cols = ["销售额", "已收款", "出运数量", "毛利", "成本"]
            for col in numeric_cols:
                if col in df_proc.columns:
                    for idx, val in df_proc[col].items():
                        if pd.isna(val) or val == '':
                            df_proc.at[idx, col] = np.nan
                        elif isinstance(val, str) and val.startswith('='):
                            parsed_val = eval_formula(val, df_proc.loc[idx], df_proc.columns, col_letter_to_name)
                            df_proc.at[idx, col] = parsed_val
                        else:
                            try:
                                df_proc.at[idx, col] = pd.to_numeric(val, errors='coerce')
                            except:
                                df_proc.at[idx, col] = val

            # 账期列解析
            if "账期" in df_proc.columns:
                for idx, val in df_proc["账期"].items():
                    if isinstance(val, str) and val.startswith('='):
                        parsed_val = eval_formula(val, df_proc.loc[idx], df_proc.columns, col_letter_to_name)
                        df_proc.at[idx, "账期"] = parsed_val

            # 文本列处理
            text_cols = ["客户", "PO", "产品", "销售负责人"]
            for col in text_cols:
                if col in df_proc.columns:
                    df_proc[col] = df_proc[col].astype(str).fillna("").str.strip()
                    df_proc[col] = df_proc[col].replace("nan", "").replace("None", "")
                else:
                    df_proc[col] = ""
            df_proc["客户"] = df_proc["客户"].apply(lambda x: x if x.strip() != "" else "未知客户")

            # 数值列类型转换
            for col in numeric_cols:
                if col in df_proc.columns:
                    df_proc[col] = pd.to_numeric(df_proc[col], errors='coerce').fillna(0)

            # 提取账期天数和类型
            df_proc["账期_天"] = 0
            df_proc["账期_类型"] = "unknown"
            if "账期" in df_proc.columns:
                parsed = df_proc["账期"].apply(parse_credit_term)
                df_proc["账期_天"] = parsed.apply(lambda x: x[0])
                df_proc["账期_类型"] = parsed.apply(lambda x: x[1])

            # ------------------ 日期列处理（增加有效性清洗）------------------
            # 装运日期
            if ship_date_col != "无" and ship_date_col in df_raw.columns:
                df_proc["装运日期"] = clean_dates(df_raw[ship_date_col])
            else:
                df_proc["装运日期"] = pd.NaT

            # 离港日期（原表中可能存在）
            if "离港日期" in df_raw.columns:
                df_proc["离港日期"] = clean_dates(df_raw["离港日期"])
            else:
                df_proc["离港日期"] = pd.NaT

            # ETA
            if eta_col != "无" and eta_col in df_raw.columns:
                df_proc["ETA"] = clean_dates(df_raw[eta_col])
            else:
                df_proc["ETA"] = pd.NaT

            # 下单日期
            if order_date_col != "无" and order_date_col in df_raw.columns:
                df_proc["下单日期"] = clean_dates(df_raw[order_date_col])
            else:
                df_proc["下单日期"] = pd.NaT
                st.warning("未选择下单日期列，月度销售额将使用离港日期（如有）")
                df_proc["下单日期"] = df_proc["离港日期"]

            # 预计回款（如果有映射列，先读取再清洗）
            if "预计回款" in df_proc.columns:
                # 注意：预计回款可能来自原始 Excel 的日期列或文本，先转换再清洗
                df_proc["预计回款"] = clean_dates(df_proc["预计回款"])
            else:
                df_proc["预计回款"] = pd.NaT

            # 下单-出货时间（天数）
            if "下单日期" in df_proc.columns and "装运日期" in df_proc.columns:
                diff_days = (df_proc["装运日期"] - df_proc["下单日期"]).dt.days
                df_proc["下单-出货天数"] = diff_days.fillna(0).astype(int)
            else:
                df_proc["下单-出货天数"] = 0

            # 推算预计回款（仅当缺失且基准日期有效时）
            mask_missing = df_proc["预计回款"].isna()
            for idx, row in df_proc.loc[mask_missing].iterrows():
                days = row["账期_天"]
                if days == 0:
                    continue
                # 选择基准日期，必须有效且年份合理
                base = pd.NaT
                if row["账期_类型"] == "arrival" and pd.notna(row["ETA"]):
                    base = row["ETA"]
                elif row["账期_类型"] == "shipment" and pd.notna(row["离港日期"]):
                    base = row["离港日期"]
                else:
                    # 降级使用任一有效日期
                    if pd.notna(row["ETA"]):
                        base = row["ETA"]
                    elif pd.notna(row["离港日期"]):
                        base = row["离港日期"]
                # 确保基准日期不是异常年份（清洗函数已处理，但再检查一次）
                if pd.notna(base) and base.year >= 2000:
                    df_proc.at[idx, "预计回款"] = base + pd.Timedelta(days=days)

            # 计算未收款
            df_proc["未收款"] = df_proc["销售额"] - df_proc["已收款"]

            # 账龄（基于已清洗的预计回款）
            today = pd.Timestamp.now().normalize()
            df_proc["账龄"] = (today - df_proc["预计回款"]).dt.days
            df_proc.loc[df_proc["账龄"] < 0, "账龄"] = 0
            df_proc["账龄"] = df_proc["账龄"].fillna(0).astype(int)

            # 状态计算
            def calc_status(row):
                if pd.isna(row.get("装运日期", pd.NaT)):
                    return "未发货"
                if row["未收款"] <= 0:
                    return "已结清"
                elif pd.isna(row["预计回款"]):
                    return "未到期"
                elif row["预计回款"] < today:
                    return "逾期"
                else:
                    return "未到期"
            df_proc["状态"] = df_proc.apply(calc_status, axis=1)

            # 收款预警：以离港日起 90 天为收款节点，分为“正常 / 倒计时”两种状态
            def calc_collect_warning(row):
                depart = row.get("离港日期", pd.NaT)
                # 没有离港日期或已经结清，视为正常
                if pd.isna(depart) or row.get("未收款", 0) <= 0:
                    return "正常"
                days_since_depart = (today - depart).days
                # 离港日还未到或为异常未来日期，也视为正常
                if days_since_depart < 0:
                    return "正常"
                # 距离 90 天收款节点的剩余天数（不显示负数）
                days_to_deadline = 90 - days_since_depart
                if days_to_deadline > 0:
                    return f"倒计时{days_to_deadline}天"
                else:
                    # 已经达到或超过 90 天，显示 0 天倒计时
                    return "倒计时0天"

            df_proc["收款预警"] = df_proc.apply(calc_collect_warning, axis=1)

            # 毛利与毛利率
            if "毛利" not in df_proc.columns and cost_col != "无" and cost_col in df_proc.columns:
                df_proc["毛利"] = df_proc["销售额"] - df_proc[cost_col]
            elif "毛利" not in df_proc.columns:
                df_proc["毛利"] = 0
            df_proc["毛利率"] = df_proc.apply(
                lambda row: row["毛利"] / row["销售额"] if row["销售额"] != 0 else 0, axis=1
            )
            df_proc["毛利率"] = df_proc["毛利率"].clip(-1, 1)

            if "销售负责人" not in df_proc.columns:
                df_proc["销售负责人"] = ""

            # 确保有序字段存在
            for field in ORDERED_FIELDS:
                if field not in df_proc.columns:
                    if field in ["毛利", "毛利率", "账龄"]:
                        df_proc[field] = 0
                    elif field == "预计回款":
                        df_proc[field] = pd.NaT
                    else:
                        df_proc[field] = ""
            if "产品" not in df_proc.columns or df_proc["产品"].isna().all():
                if "报关合同/发票号" in df_proc.columns:
                    df_proc["产品"] = df_proc["报关合同/发票号"]

            # 使用下单日期生成月份（已清洗）
            df_proc["月份"] = df_proc["下单日期"].dt.to_period("M").astype(str)

            # ------------------ 可选调试：查看异常预计回款 ------------------
            # abnormal = df_proc[df_proc["预计回款"].dt.year < 2000]
            # if not abnormal.empty:
            #     st.warning("发现预计回款异常的记录（已自动清洗）：")
            #     st.dataframe(abnormal[["客户", "PO", "ETA", "离港日期", "账期", "预计回款"]])

            st.session_state.df_processed = df_proc

            st.success("✅ 管理型台账与仪表盘生成完成！")

# ------------------ 显示结果（支持筛选/导出/分区） ------------------
if st.session_state.get("df_processed") is not None:
    df_all = st.session_state.df_processed.copy()

    # 每次刷新时，基于“此时此刻”的时间，实时更新账龄 / 状态 / 收款预警
    today_runtime = pd.Timestamp.now().normalize()

    # 账龄（基于当前时间和预计回款）
    if "预计回款" in df_all.columns:
        df_all["账龄"] = (today_runtime - df_all["预计回款"]).dt.days
        df_all.loc[df_all["账龄"] < 0, "账龄"] = 0
        df_all["账龄"] = df_all["账龄"].fillna(0).astype(int)

    # 状态计算（基于最新账龄与未收款，并结合绿色“已付清”标记）
    def calc_status_runtime(row):
        green_paid = bool(row.get("__绿色已付清__", False))
        if green_paid:
            return "不逾期"
        if pd.isna(row.get("装运日期", pd.NaT)):
            return "未发货"
        if row.get("未收款", 0) <= 0:
            return "已结清"
        if pd.isna(row.get("预计回款", pd.NaT)):
            return "未到期"
        if row["预计回款"] < today_runtime:
            return "逾期"
        return "未到期"

    df_all["状态"] = df_all.apply(calc_status_runtime, axis=1)

    # 全部记录统一视作“正常”，账龄固定为 90 天
    if "状态" in df_all.columns:
        df_all["状态"] = "正常"
    if "账龄" in df_all.columns:
        df_all["账龄"] = 90

    # 已结清 / 不逾期（绿色已付清）账龄统一归零
    if "账龄" in df_all.columns:
        df_all.loc[df_all["状态"].isin(["已结清", "不逾期"]), "账龄"] = 0

    # 收款预警：
    # - 正常（未发货）：只要状态为“未发货”就视为正常（不管未收款金额）
    # - 已结清：未收款 <= 0 且状态非“未发货”
    # - 结款但未结清：有部分回款（已收款 > 0 且 未收款 > 0），且尚未超过离港+90天
    # - 倒计时X天：尚未回款（已收款 = 0 且 未收款 > 0），已离港且距离离港+90天还有 X>0 天
    # - 超时结款但未结清：已离港且超过离港+90天，有部分回款但仍有未收款
    # - 超时未结款：已离港且超过离港+90天，从未回款（已收款 = 0 且 未收款 > 0）
    # - 其它情况：正常
    def calc_collect_warning_runtime(row):
        depart = row.get("离港日期", pd.NaT)
        sales = float(row.get("销售额", 0) or 0)
        received = float(row.get("已收款", 0) or 0)
        unreceived = float(row.get("未收款", 0) or 0)
        green_paid = bool(row.get("__绿色已付清__", False))

        # 若状态为未发货，一律视作正常（不管未收款是否为 0）
        if str(row.get("状态", "")).strip() == "未发货":
            return "正常"

        # 若 Excel 中标记为绿色，则视作已付清
        if green_paid:
            return "已结清"

        # 已结清：未收款小于等于 0，且不是未发货、不是绿色行
        if unreceived <= 0:
            return "已结清"

        # 没有离港日期：只区分是否有部分回款
        if pd.isna(depart):
            if received > 0:
                return "结款但未结清"
            return "正常"

        # 已有离港日期，计算自离港起经过天数
        days_since_depart = (today_runtime - depart).days

        # 未离港（离港日在未来）：只区分是否有部分回款
        if days_since_depart < 0:
            if received > 0:
                return "结款但未结清"
            return "正常"

        # 已离港：距离 90 天收款节点的剩余天数
        days_to_deadline = 90 - days_since_depart
        if days_to_deadline > 0:
            # 未超过 90 天
            if received > 0:
                # 已有部分回款
                return "结款但未结清"
            return f"倒计时{days_to_deadline}天"
        # 到了或超过 90 天节点，仍有未收款
        if received > 0:
            return "超时结款但未结清"
        return "超时未结款"

    df_all["收款预警"] = df_all.apply(calc_collect_warning_runtime, axis=1)

    # 实时更新时间：始终以当前系统时间为准
    now_display = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    st.sidebar.caption(f"当前数据计算时间：{now_display}")

    st.sidebar.header("3. 仪表盘设置")
    include_unshipped = st.sidebar.checkbox("月度/汇总统计包含未发货", value=True)
    top_n = st.sidebar.slider("客户占比 Top N", min_value=5, max_value=20, value=10, step=1)

    # 日期范围（基于下单日期）
    if "下单日期" in df_all.columns and df_all["下单日期"].notna().any():
        min_date = df_all["下单日期"].min().date()
        max_date = df_all["下单日期"].max().date()
        date_range = st.sidebar.date_input("下单日期范围", value=(min_date, max_date), min_value=min_date, max_value=max_date)
        if isinstance(date_range, tuple) and len(date_range) == 2:
            selected_range = (date_range[0], date_range[1])
        else:
            selected_range = None
    else:
        selected_range = None
        st.sidebar.info("当前数据没有有效的下单日期，无法按日期筛选。")

    status_options = sorted([s for s in df_all.get("状态", pd.Series(dtype=str)).dropna().unique().tolist() if str(s).strip() != ""])
    status_selected = st.sidebar.multiselect("状态筛选", options=status_options, default=status_options)

    salesperson_options = sorted([s for s in df_all.get("销售负责人", pd.Series(dtype=str)).dropna().unique().tolist() if str(s).strip() != ""])
    salesperson_selected = st.sidebar.multiselect("销售负责人筛选", options=salesperson_options, default=salesperson_options)

    customer_kw = st.sidebar.text_input("客户关键词", value="", placeholder="输入客户名称关键字")

    df_view = filter_ledger(
        df_all,
        include_unshipped=include_unshipped,
        date_range=selected_range,
        statuses=status_selected,
        salespeople=salesperson_selected,
        customer_keyword=customer_kw,
    )

    st.caption(f"当前筛选结果：{len(df_view):,} 行（原始 {len(df_all):,} 行）")

    fig, monthly_sales, customer_sales, salesperson_sales = build_dashboard_figure(df_view, top_n=top_n)
    kpis = compute_kpis(df_view)
    aging_df = compute_overdue_aging(df_view)

    view = st.radio("视图", ["仪表盘", "台账", "数据质量"], horizontal=True, label_visibility="collapsed")
    if view == "仪表盘":
        st.plotly_chart(fig, use_container_width=True)

        # 每月销售额柱状图
        if not monthly_sales.empty:
            st.subheader("每月销售额柱状图")
            monthly_bar_fig = go.Figure(
                data=[
                    go.Bar(
                        x=monthly_sales["月份"].astype(str),
                        y=monthly_sales["销售额"],
                        marker_color="#3b82f6",
                    )
                ]
            )
            monthly_bar_fig.update_layout(
                height=360,
                margin=dict(l=20, r=20, t=30, b=40),
                xaxis_title="月份",
                yaxis_title="销售额 (USD)",
            )
            st.plotly_chart(monthly_bar_fig, use_container_width=True)

        # KPI 卡片（两行，更不拥挤）
        row1 = st.columns(4)
        row2 = st.columns(4)

        row1[0].markdown(
            f'<div class="metric-card"><div class="metric-label">总销售额 (USD)</div><div class="metric-value">{kpis["total_sales"]:,.0f}</div></div>',
            unsafe_allow_html=True,
        )
        row1[1].markdown(
            f'<div class="metric-card"><div class="metric-label">总已收款 (USD)</div><div class="metric-value">{kpis["total_received"]:,.0f}</div></div>',
            unsafe_allow_html=True,
        )
        row1[2].markdown(
            f'<div class="metric-card"><div class="metric-label">总未收款 (USD)</div><div class="metric-value">{kpis["total_unreceived"]:,.0f}</div></div>',
            unsafe_allow_html=True,
        )
        row1[3].markdown(
            f'<div class="metric-card"><div class="metric-label">回款率</div><div class="metric-value">{kpis["recovery_rate"]:.2%}</div></div>',
            unsafe_allow_html=True,
        )
        row2[0].markdown(
            f'<div class="metric-card"><div class="metric-label">逾期金额 (USD)</div><div class="metric-value">{kpis["overdue_amount"]:,.0f}</div></div>',
            unsafe_allow_html=True,
        )
        row2[1].markdown(
            f'<div class="metric-card"><div class="metric-label">毛利 (USD)</div><div class="metric-value">{kpis["gross_profit"]:,.0f}</div></div>',
            unsafe_allow_html=True,
        )
        row2[2].markdown(
            f'<div class="metric-card"><div class="metric-label">毛利率（汇总）</div><div class="metric-value">{kpis["gross_margin"]:.2%}</div></div>',
            unsafe_allow_html=True,
        )
        row2[3].markdown(
            f'<div class="metric-card"><div class="metric-label">订单数 / 客户数</div><div class="metric-value">{kpis["order_cnt"]:,} / {kpis["cust_cnt"]:,}</div></div>',
            unsafe_allow_html=True,
        )

        st.subheader("逾期账龄分布")
        if not aging_df.empty:
            aging_fig = go.Figure(
                data=[
                    go.Bar(
                        x=aging_df["账龄区间"].astype(str),
                        y=aging_df["逾期未收款"],
                        marker_color="#f97316",
                    )
                ]
            )
            aging_fig.update_layout(height=320, margin=dict(l=20, r=20, t=30, b=20))
            aging_fig.update_xaxes(title_text="账龄区间")
            aging_fig.update_yaxes(title_text="逾期未收款 (USD)")
            st.plotly_chart(aging_fig, use_container_width=True)
        else:
            st.info("当前筛选条件下没有逾期数据。")

    elif view == "台账":
        st.caption("为提升操作灵敏度，默认仅预览部分行；下载可导出全部筛选结果。")

        # 排序方式：支持按下单日期 / 离港日期 / 客户名称排列
        sort_option = st.selectbox(
            "排序方式",
            [
                "原始顺序",
                "按下单日期（最早在前）",
                "按下单日期（最晚在前）",
                "按离港日期（最早在前）",
                "按离港日期（最晚在前）",
                "按客户名称（A-Z）",
                "按客户名称（Z-A）",
            ],
            index=0,
        )
        # 当筛选条件或排序方式变化时，清理已生成的下载文件缓存（避免下载到旧数据）
        export_sig = (
            include_unshipped,
            selected_range,
            tuple(status_selected),
            tuple(salesperson_selected),
            customer_kw,
            top_n,
            sort_option,
        )
        if st.session_state.get("export_sig") != export_sig:
            st.session_state.export_sig = export_sig
            st.session_state.export_bytes = None
        df_sorted = df_view.copy()
        # 按下单日期排序
        if "下单日期" in df_sorted.columns:
            if sort_option == "按下单日期（最早在前）":
                df_sorted = df_sorted.sort_values("下单日期", ascending=True, na_position="last")
            elif sort_option == "按下单日期（最晚在前）":
                df_sorted = df_sorted.sort_values("下单日期", ascending=False, na_position="last")
        # 按离港日期排序
        if "离港日期" in df_sorted.columns:
            if sort_option == "按离港日期（最早在前）":
                df_sorted = df_sorted.sort_values("离港日期", ascending=True, na_position="last")
            elif sort_option == "按离港日期（最晚在前）":
                df_sorted = df_sorted.sort_values("离港日期", ascending=False, na_position="last")
        # 按客户名称排序
        if "客户" in df_sorted.columns:
            if sort_option == "按客户名称（A-Z）":
                df_sorted = df_sorted.sort_values("客户", ascending=True, na_position="last")
            elif sort_option == "按客户名称（Z-A）":
                df_sorted = df_sorted.sort_values("客户", ascending=False, na_position="last")

        # 台账中默认展示标准字段，并额外包含下单日期、离港日期、下单-出货天数和收款预警（如存在）
        extra_fields = [c for c in ["下单日期", "离港日期", "下单-出货天数", "收款预警"] if c in df_sorted.columns]
        base_fields = ORDERED_FIELDS + extra_fields
        df_display = df_sorted[base_fields] if all(c in df_sorted.columns for c in base_fields) else df_sorted
        # 预览中的金额列列名也加上 USD 单位，便于一眼看出币种
        money_cols_preview = ["销售额", "已收款", "未收款", "毛利", "成本"]
        rename_map_preview = {
            col: f"{col} (USD)" for col in money_cols_preview if col in df_display.columns
        }
        if rename_map_preview:
            df_display = df_display.rename(columns=rename_map_preview)
        total_rows = int(len(df_display))
        if total_rows == 0:
            st.info("当前筛选条件下没有数据。")
            st.stop()

        # 预览行数：根据数据量动态调整滑块范围，更好控制
        max_preview = min(2000, total_rows)
        default_preview = min(200, max_preview)
        preview_rows = st.slider(
            "预览行数",
            min_value=10,
            max_value=max_preview,
            value=default_preview,
            step=max(10, max_preview // 20),
        )
        highlight = st.checkbox("高亮逾期（大数据量可能变慢）", value=True)
        df_preview = df_display.head(preview_rows).copy()

        if highlight and "状态" in df_preview.columns:
            def highlight_overdue(row):
                return ["background-color: #fff1f2" if row.get("状态") == "逾期" else "" for _ in row]

            date_columns_config = {}
            if "下单日期" in df_preview.columns:
                date_columns_config["下单日期"] = st.column_config.DateColumn("下单日期", format="YYYY-MM-DD")
            if "离港日期" in df_preview.columns:
                date_columns_config["离港日期"] = st.column_config.DateColumn("离港日期", format="YYYY-MM-DD")
            if "预计回款" in df_preview.columns:
                date_columns_config["预计回款"] = st.column_config.DateColumn("预计回款", format="YYYY-MM-DD")

            st.dataframe(
                df_preview.style.apply(highlight_overdue, axis=1),
                column_config=date_columns_config if date_columns_config else None,
                use_container_width=True,
                hide_index=True,
            )
        else:
            date_columns_config = {}
            if "下单日期" in df_preview.columns:
                date_columns_config["下单日期"] = st.column_config.DateColumn("下单日期", format="YYYY-MM-DD")
            if "离港日期" in df_preview.columns:
                date_columns_config["离港日期"] = st.column_config.DateColumn("离港日期", format="YYYY-MM-DD")
            if "预计回款" in df_preview.columns:
                date_columns_config["预计回款"] = st.column_config.DateColumn("预计回款", format="YYYY-MM-DD")

            st.dataframe(
                df_preview,
                use_container_width=True,
                hide_index=True,
                column_config=date_columns_config if date_columns_config else None,
            )

        st.divider()

        if st.button("生成下载文件（Excel）", type="primary"):
            output = io.BytesIO()

            # 为导出单独拷贝一份，避免对页面上的 DataFrame 造成副作用
            df_export = df_display.copy()
            # 管理台账中的金额列，列名加上 USD 单位（不影响页面展示）
            money_cols_export = ["销售额", "已收款", "未收款", "毛利", "成本"]
            rename_map_export = {
                col: f"{col} (USD)" for col in money_cols_export if col in df_export.columns
            }
            if rename_map_export:
                df_export.rename(columns=rename_map_export, inplace=True)

            # 确保三类日期列为“纯日期”（无时间），并统一为 YYYY-MM-DD
            for col in ["下单日期", "离港日期", "预计回款"]:
                if col in df_export.columns:
                    df_export[col] = pd.to_datetime(df_export[col], errors="coerce").dt.date

            # 其它几个导出用数据表，也在列名中标注 USD
            monthly_sales_export = (
                monthly_sales.rename(columns={"销售额": "销售额 (USD)"})
                if "销售额" in monthly_sales.columns
                else monthly_sales
            )
            customer_sales_export = (
                customer_sales.rename(columns={"销售额": "销售额 (USD)"})
                if "销售额" in customer_sales.columns
                else customer_sales
            )
            salesperson_sales_export = (
                salesperson_sales.rename(columns={"销售额": "销售额 (USD)"})
                if "销售额" in salesperson_sales.columns
                else salesperson_sales
            )
            aging_df_export = (
                aging_df.rename(columns={"逾期未收款": "逾期未收款 (USD)"})
                if "逾期未收款" in aging_df.columns
                else aging_df
            )

            with pd.ExcelWriter(output, engine="openpyxl", datetime_format="yyyy-mm-dd") as writer:
                # 写入各个 Sheet
                df_export.to_excel(writer, sheet_name="管理型台账(筛选)", index=False)
                monthly_sales_export.to_excel(writer, sheet_name="月销售额(筛选)", index=False)
                customer_sales_export.to_excel(writer, sheet_name="客户销售额(筛选)", index=False)
                salesperson_sales_export.to_excel(writer, sheet_name="销售排名(筛选)", index=False)
                aging_df_export.to_excel(writer, sheet_name="逾期账龄(筛选)", index=False)

                try:
                    wb = writer.book
                    ws = writer.sheets.get("管理型台账(筛选)")
                    if ws is not None:
                        # 1）调整日期列列宽，避免在 Excel 中显示为 ########
                        date_cols = ["下单日期", "离港日期", "预计回款"]
                        for col_name in date_cols:
                            if col_name in df_export.columns:
                                col_idx = df_export.columns.get_loc(col_name) + 1  # 从 1 开始
                                col_letter = get_column_letter(col_idx)
                                # 设定一个合适的宽度（12 基本够放下 YYYY-MM-DD）
                                ws.column_dimensions[col_letter].width = 12

                        # 2）对“管理型台账(筛选)”中状态为“逾期”的整行标红
                        if "状态" in df_export.columns:
                            status_col_idx = df_export.columns.get_loc("状态") + 1
                            red_fill = PatternFill(fill_type="solid", fgColor="FFFEE2E2")
                            # 从第二行开始（第一行为表头）
                            for row_idx in range(2, 2 + len(df_export)):
                                status_cell = ws.cell(row=row_idx, column=status_col_idx)
                                if str(status_cell.value).strip() == "逾期":
                                    for cell in ws[row_idx]:
                                        cell.fill = red_fill
                except Exception:
                    # 样式失败不影响导出
                    pass

            output.seek(0)
            st.session_state.export_bytes = output.getvalue()

        if st.session_state.get("export_bytes"):
            st.download_button(
                label="📥 下载（当前筛选结果）",
                data=st.session_state.export_bytes,
                file_name="管理型销售台账_筛选版.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
        else:
            st.info("点击上方“生成下载文件（Excel）”后再下载。")

    else:
        st.subheader("数据质量概览")
        col_a, col_b, col_c = st.columns(3)
        invalid_order_date = int(df_all["下单日期"].isna().sum()) if "下单日期" in df_all.columns else 0
        missing_expected = int(df_all["预计回款"].isna().sum()) if "预计回款" in df_all.columns else 0
        negative_unreceived = int((df_all["未收款"] < 0).sum()) if "未收款" in df_all.columns else 0
        col_a.metric("下单日期缺失(行)", f"{invalid_order_date:,}")
        col_b.metric("预计回款缺失(行)", f"{missing_expected:,}")
        col_c.metric("未收款为负(行)", f"{negative_unreceived:,}")

        st.caption("建议：若“下单日期缺失”较多，月度销售额统计会偏低；可在列映射中正确选择下单日期列。")