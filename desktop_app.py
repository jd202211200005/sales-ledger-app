import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


class LedgerDesktopApp(tk.Tk):
    """
    一个不依赖浏览器的本地桌面版本：
    - 选择 Excel/CSV 销售台账
    - 简单映射【客户 / 销售额 / 已收款】三列
    - 计算并展示核心指标
    - 预览前若干行数据
    """

    def __init__(self) -> None:
        super().__init__()
        self.title("管理型销售台账（桌面版）")
        self.geometry("960x640")

        # Data
        self.df_raw: pd.DataFrame | None = None
        self.df_mapped: pd.DataFrame | None = None

        # UI
        self._build_layout()

    # ---------------- UI 构建 ----------------
    def _build_layout(self) -> None:
        # 顶部工具条
        top_frame = ttk.Frame(self, padding=10)
        top_frame.pack(side=tk.TOP, fill=tk.X)

        btn_open = ttk.Button(top_frame, text="选择台账文件（Excel / CSV）", command=self.open_file)
        btn_open.pack(side=tk.LEFT)

        self.file_label = ttk.Label(top_frame, text="未选择文件", foreground="#6b7280")
        self.file_label.pack(side=tk.LEFT, padx=12)

        # 中部：左侧字段映射，右侧 KPI
        middle_frame = ttk.Frame(self, padding=(10, 0))
        middle_frame.pack(side=tk.TOP, fill=tk.X)

        mapping_frame = ttk.Labelframe(middle_frame, text="字段映射（必选）", padding=10)
        mapping_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)

        kpi_frame = ttk.Labelframe(middle_frame, text="核心指标", padding=10)
        kpi_frame.pack(side=tk.RIGHT, fill=tk.X, expand=True)

        # 映射区
        self.col_var_customer = tk.StringVar()
        self.col_var_sales = tk.StringVar()
        self.col_var_received = tk.StringVar()
        self.col_var_order_date = tk.StringVar()

        ttk.Label(mapping_frame, text="客户列：").grid(row=0, column=0, sticky="w", pady=4)
        ttk.Label(mapping_frame, text="销售额列：").grid(row=1, column=0, sticky="w", pady=4)
        ttk.Label(mapping_frame, text="已收款列：").grid(row=2, column=0, sticky="w", pady=4)
        ttk.Label(mapping_frame, text="下单/日期列：").grid(row=3, column=0, sticky="w", pady=4)

        self.combo_customer = ttk.Combobox(mapping_frame, textvariable=self.col_var_customer, state="readonly", width=30)
        self.combo_sales = ttk.Combobox(mapping_frame, textvariable=self.col_var_sales, state="readonly", width=30)
        self.combo_received = ttk.Combobox(mapping_frame, textvariable=self.col_var_received, state="readonly", width=30)
        self.combo_order_date = ttk.Combobox(mapping_frame, textvariable=self.col_var_order_date, state="readonly", width=30)

        self.combo_customer.grid(row=0, column=1, sticky="w", pady=4)
        self.combo_sales.grid(row=1, column=1, sticky="w", pady=4)
        self.combo_received.grid(row=2, column=1, sticky="w", pady=4)
        self.combo_order_date.grid(row=3, column=1, sticky="w", pady=4)

        btn_run = ttk.Button(mapping_frame, text="生成管理台账", command=self.process_ledger)
        btn_run.grid(row=4, column=0, columnspan=2, pady=(10, 0), sticky="we")

        btn_chart = ttk.Button(mapping_frame, text="查看每月销售额柱状图", command=self.show_monthly_sales_chart)
        btn_chart.grid(row=5, column=0, columnspan=2, pady=(6, 0), sticky="we")

        # KPI 区
        self.kpi_total_sales = ttk.Label(kpi_frame, text="总销售额：-", font=("Segoe UI", 11, "bold"))
        self.kpi_total_received = ttk.Label(kpi_frame, text="总已收款：-", font=("Segoe UI", 11, "bold"))
        self.kpi_total_unreceived = ttk.Label(kpi_frame, text="总未收款：-", font=("Segoe UI", 11, "bold"))
        self.kpi_recovery_rate = ttk.Label(kpi_frame, text="回款率：-", font=("Segoe UI", 11, "bold"))

        self.kpi_total_sales.pack(anchor="w", pady=2)
        self.kpi_total_received.pack(anchor="w", pady=2)
        self.kpi_total_unreceived.pack(anchor="w", pady=2)
        self.kpi_recovery_rate.pack(anchor="w", pady=2)

        # 下方：数据预览表
        table_frame = ttk.Labelframe(self, text="数据预览（前 200 行）", padding=10)
        table_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=(8, 10))

        self.tree = ttk.Treeview(table_frame, columns=(), show="headings")
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar_x = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        scrollbar_y = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(xscrollcommand=scrollbar_x.set, yscrollcommand=scrollbar_y.set)

        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)

    # ---------------- 文件与数据处理 ----------------
    def open_file(self) -> None:
        file_path = filedialog.askopenfilename(
            title="选择销售台账文件",
            filetypes=[
                ("Excel 文件", "*.xlsx *.xls"),
                ("CSV 文件", "*.csv"),
                ("所有文件", "*.*"),
            ],
        )
        if not file_path:
            return

        path = Path(file_path)
        try:
            if path.suffix.lower() == ".csv":
                df = pd.read_csv(path)
            else:
                df = pd.read_excel(path)
        except Exception as exc:
            messagebox.showerror("读取失败", f"无法读取文件：{exc}")
            return

        # 清理列名
        df.columns = df.columns.astype(str).str.strip()
        self.df_raw = df
        self.df_mapped = None

        self.file_label.config(text=f"已加载：{path.name}（{df.shape[0]} 行 × {df.shape[1]} 列）")

        # 初始化字段映射下拉框
        cols = list(df.columns)
        self._init_mapping_combos(cols)

        # 用原始数据刷新预览
        self._refresh_table(df)

        # 清空 KPI
        self._reset_kpis()

    def _init_mapping_combos(self, columns: list[str]) -> None:
        """根据列名初始化映射下拉框，并做简单的中文关键词匹配。"""

        def guess(patterns: list[str]) -> str:
            for p in patterns:
                for c in columns:
                    if p.lower() in c.lower():
                        return c
            return columns[0] if columns else ""

        self.combo_customer["values"] = columns
        self.combo_sales["values"] = columns
        self.combo_received["values"] = columns
        self.combo_order_date["values"] = columns

        self.col_var_customer.set(guess(["客户", "客户名称"]))
        self.col_var_sales.set(guess(["销售额", "金额", "出运金额"]))
        self.col_var_received.set(guess(["已收款", "收款", "回款"]))
        self.col_var_order_date.set(guess(["下单日期", "订单日期", "日期"]))

    def _reset_kpis(self) -> None:
        self.kpi_total_sales.config(text="总销售额：-")
        self.kpi_total_received.config(text="总已收款：-")
        self.kpi_total_unreceived.config(text="总未收款：-")
        self.kpi_recovery_rate.config(text="回款率：-")

    def process_ledger(self) -> None:
        if self.df_raw is None:
            messagebox.showwarning("提示", "请先选择销售台账文件。")
            return

        col_customer = self.col_var_customer.get()
        col_sales = self.col_var_sales.get()
        col_received = self.col_var_received.get()

        missing = [name for name, col in [("客户", col_customer), ("销售额", col_sales), ("已收款", col_received)] if not col]
        if missing:
            messagebox.showwarning("提示", f"以下字段尚未映射：{', '.join(missing)}")
            return

        df = self.df_raw.copy()

        # 创建标准列
        for orig, std in [
            (col_customer, "客户"),
            (col_sales, "销售额"),
            (col_received, "已收款"),
        ]:
            if orig not in df.columns:
                messagebox.showerror("错误", f"原始列不存在：{orig}")
                return
            df[std] = df[orig]

        # 文本列
        df["客户"] = df["客户"].astype(str).fillna("").str.strip().replace({"nan": "", "None": ""})
        df.loc[df["客户"] == "", "客户"] = "未知客户"

        # 数值列
        for col in ["销售额", "已收款"]:
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0.0)

        # 计算未收款
        df["未收款"] = df["销售额"] - df["已收款"]

        self.df_mapped = df

        # 计算指标并更新 UI
        self._update_kpis(df)

        # 预览映射后的表
        self._refresh_table(df)

        messagebox.showinfo("完成", "管理型台账核心指标已计算完成。")

    def _update_kpis(self, df: pd.DataFrame) -> None:
        total_sales = float(df["销售额"].sum())
        total_received = float(df["已收款"].sum())
        total_unreceived = float(df["未收款"].sum())
        recovery_rate = (total_received / total_sales) if total_sales else 0.0

        self.kpi_total_sales.config(text=f"总销售额：{total_sales:,.0f}")
        self.kpi_total_received.config(text=f"总已收款：{total_received:,.0f}")
        self.kpi_total_unreceived.config(text=f"总未收款：{total_unreceived:,.0f}")
        self.kpi_recovery_rate.config(text=f"回款率：{recovery_rate:.2%}")

    def show_monthly_sales_chart(self) -> None:
        """基于选中的日期列和销售额，弹出每月销售额柱状图。"""
        if self.df_raw is None or self.df_mapped is None:
            messagebox.showwarning("提示", "请先生成管理台账。")
            return

        date_col = self.col_var_order_date.get()
        if not date_col:
            messagebox.showwarning("提示", "请在“下单/日期列”中选择一列。")
            return
        if date_col not in self.df_raw.columns:
            messagebox.showerror("错误", f"原始数据中不存在日期列：{date_col}")
            return

        try:
            dates = pd.to_datetime(self.df_raw[date_col], errors="coerce")
        except Exception as exc:
            messagebox.showerror("错误", f"无法解析日期列：{exc}")
            return

        df = pd.DataFrame(
            {
                "日期": dates,
                "销售额": self.df_mapped["销售额"],
            }
        )
        df = df.dropna(subset=["日期"])
        if df.empty:
            messagebox.showinfo("提示", "日期列中没有有效日期，无法生成柱状图。")
            return

        df["月份"] = df["日期"].dt.to_period("M").astype(str)
        monthly = df.groupby("月份")["销售额"].sum().reset_index().sort_values("月份")
        if monthly.empty:
            messagebox.showinfo("提示", "无法统计每月销售额。")
            return

        plt.figure(figsize=(8, 4))
        plt.bar(monthly["月份"], monthly["销售额"], color="#60a5fa")
        plt.xlabel("月份")
        plt.ylabel("销售额")
        plt.title("每月销售额")
        plt.xticks(rotation=45, ha="right")
        plt.tight_layout()
        plt.show()

    # ---------------- 表格预览 ----------------
    def _refresh_table(self, df: pd.DataFrame) -> None:
        self.tree.delete(*self.tree.get_children())

        # 重新设置列
        cols = list(df.columns)
        self.tree["columns"] = cols
        for c in cols:
            self.tree.heading(c, text=str(c))
            self.tree.column(c, width=120, anchor="w")

        # 插入前 200 行
        preview = df.head(200)
        for _, row in preview.iterrows():
            values = [str(row.get(c, "")) for c in cols]
            self.tree.insert("", tk.END, values=values)


def main() -> None:
    app = LedgerDesktopApp()
    app.mainloop()


if __name__ == "__main__":
    main()

